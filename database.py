import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent / "food_waste.db"

class Database:
    def __init__(self, path=DB_PATH):
        self.conn=sqlite3.connect(path)
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.row_factory=sqlite3.Row
        self.create_tables()
        self.expire_old_donations()

    def create_tables(self):
        self.conn.executescript("""
        CREATE TABLE IF NOT EXISTS donations(
            id INTEGER PRIMARY KEY AUTOINCREMENT, donor_name TEXT NOT NULL,
            food_name TEXT NOT NULL, category TEXT NOT NULL, quantity REAL NOT NULL,
            unit TEXT NOT NULL, city TEXT NOT NULL, latitude REAL, longitude REAL,
            deadline TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Available',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS recipients(
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            contact_person TEXT, phone TEXT, category TEXT NOT NULL,
            required_quantity REAL NOT NULL, city TEXT NOT NULL,
            latitude REAL, longitude REAL, active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS matches(
            id INTEGER PRIMARY KEY AUTOINCREMENT, donation_id INTEGER NOT NULL,
            recipient_id INTEGER NOT NULL, distance_km REAL, reason TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(donation_id) REFERENCES donations(id),
            FOREIGN KEY(recipient_id) REFERENCES recipients(id)
        );
        """)
        self.conn.commit()

    def expire_old_donations(self):
        """Mark past-deadline donations as Expired; keep them in DB for history."""
        rows = self.conn.execute(
            "SELECT id, deadline FROM donations WHERE status NOT IN ('Expired','Collected')"
        ).fetchall()
        now = datetime.now()
        expired_ids = []
        formats = ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S",
                   "%Y-%m-%dT%H:%M", "%Y-%m-%dT%H:%M:%S")
        for row in rows:
            deadline = None
            for fmt in formats:
                try:
                    deadline = datetime.strptime(str(row["deadline"]).strip(), fmt)
                    break
                except (ValueError, TypeError):
                    continue
            if deadline is not None and deadline <= now:
                expired_ids.append((row["id"],))
        if expired_ids:
            self.conn.executemany("UPDATE donations SET status='Expired' WHERE id=?", expired_ids)
            self.conn.commit()
        return len(expired_ids)

    def add_donation(self,d,q,lat,lon):
        self.conn.execute("""INSERT INTO donations
        (donor_name,food_name,category,quantity,unit,city,latitude,longitude,deadline)
        VALUES(?,?,?,?,?,?,?,?,?)""",
        (d["donor"],d["food"],d["category"],q,d["unit"],d["city"],lat,lon,d["deadline"]))
        self.conn.commit()

    def add_recipient(self,d,q,lat,lon):
        self.conn.execute("""INSERT INTO recipients
        (name,contact_person,phone,category,required_quantity,city,latitude,longitude)
        VALUES(?,?,?,?,?,?,?,?)""",
        (d["name"],d.get("contact",""),d.get("phone",""),d["category"],q,d["city"],lat,lon))
        self.conn.commit()

    def list_donations(self):
        self.expire_old_donations()
        rows=self.conn.execute("SELECT * FROM donations WHERE status != 'Expired' ORDER BY id DESC").fetchall()
        return [(r["id"],r["food_name"],r["category"],r["quantity"],r["unit"],r["city"],r["deadline"],r["status"]) for r in rows]

    def list_recipients(self):
        rows=self.conn.execute("SELECT * FROM recipients ORDER BY id DESC").fetchall()
        return [(r["id"],r["name"],r["contact_person"],r["phone"],r["category"],r["required_quantity"],r["city"]) for r in rows]

    def stats(self):
        self.expire_old_donations()
        c=self.conn
        return {
            "donations":c.execute("SELECT COUNT(*) FROM donations").fetchone()[0],
            "available":c.execute("SELECT COUNT(*) FROM donations WHERE status='Available'").fetchone()[0],
            "recipients":c.execute("SELECT COUNT(*) FROM recipients WHERE active=1").fetchone()[0],
            "collected":c.execute("SELECT COUNT(*) FROM donations WHERE status='Collected'").fetchone()[0],
            "matched":c.execute("SELECT COUNT(*) FROM donations WHERE status='Matched'").fetchone()[0],
            "expired":c.execute("SELECT COUNT(*) FROM donations WHERE status='Expired'").fetchone()[0],
        }

    def update_donation_status(self, donation_id, status):
        self.expire_old_donations()
        allowed = {"Available", "Matched", "Accepted", "Collected"}
        current = self.conn.execute("SELECT status FROM donations WHERE id=?", (donation_id,)).fetchone()
        if current is None:
            raise ValueError("Donation record was not found.")
        if current["status"] == "Expired":
            raise ValueError("This donation has expired and cannot be made available again.")
        if status not in allowed:
            raise ValueError("Invalid donation status")
        self.conn.execute("UPDATE donations SET status=? WHERE id=?", (status, donation_id))
        self.conn.commit()

    def get_match_donations(self):
        self.expire_old_donations()
        rows=self.conn.execute("SELECT * FROM donations WHERE status IN ('Available','Matched')").fetchall()
        return [dict(r) for r in rows]

    def get_match_recipients(self):
        return [dict(r) for r in self.conn.execute("SELECT * FROM recipients WHERE active=1").fetchall()]

    def replace_matches(self,results):
        self.expire_old_donations()
        # Keep prior matches in history; reset only the current matched status before writing new results.
        self.conn.execute("DELETE FROM matches")
        self.conn.execute("UPDATE donations SET status='Available' WHERE status='Matched'")
        donation_ids=set()
        for m in results:
            self.conn.execute("INSERT INTO matches(donation_id,recipient_id,distance_km,reason) VALUES(?,?,?,?)",
                (m["donation_id"],m["recipient_id"],m["distance_km"],m["reason"]))
            donation_ids.add(m["donation_id"])
        for did in donation_ids:
            self.conn.execute("UPDATE donations SET status='Matched' WHERE id=? AND status='Available'",(did,))
        self.conn.commit()

    def close(self):
        self.conn.close()

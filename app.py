import multiprocessing
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from pathlib import Path
from database import Database
from matching import run_sequential, run_parallel, diagnose_no_matches
from performance import save_benchmark, load_benchmarks, create_benchmark_chart

APP_TITLE = "Smart Food Waste Management System"

class FoodWasteApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1240x790")
        self.root.minsize(1050, 680)
        self.db = Database()
        self.current_view = "dashboard"
        self.setup_style()
        self.build_shell()
        self.show_dashboard()
        self.root.after(60000, self._expiry_tick)

    def _expiry_tick(self):
        """Refresh active donation views when a deadline passes (every minute)."""
        try:
            changed = self.db.expire_old_donations()
            if changed and self.current_view in ("dashboard", "donations", "matching"):
                {"dashboard": self.show_dashboard, "donations": self.show_donations,
                 "matching": self.show_matching}[self.current_view]()
        finally:
            self.root.after(60000, self._expiry_tick)

    def setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=27, font=("Arial", 10))
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"))
        style.configure("Title.TLabel", font=("Arial", 21, "bold"), foreground="#173b32")
        style.configure("Sub.TLabel", font=("Arial", 10), foreground="#60736c")
        style.configure("TButton", padding=7)
        style.configure("Accent.TButton", font=("Arial", 10, "bold"))

    def build_shell(self):
        self.root.configure(bg="#f3f7f4")
        header = tk.Frame(self.root, bg="#173b32", height=76)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="♻  SMART FOOD WASTE MANAGEMENT",
                 bg="#173b32", fg="white", font=("Arial", 18, "bold")).pack(side="left", padx=24, pady=18)
        tk.Label(header, text="Donate • Match • Measure",
                 bg="#173b32", fg="#cce7d9", font=("Arial", 10)).pack(side="right", padx=24)

        body = tk.Frame(self.root, bg="#f3f7f4")
        body.pack(fill="both", expand=True)
        nav = tk.Frame(body, bg="#214b40", width=205)
        nav.pack(side="left", fill="y")
        nav.pack_propagate(False)
        tk.Label(nav, text="MAIN MENU", bg="#214b40", fg="#b8d5c9",
                 font=("Arial", 9, "bold")).pack(anchor="w", padx=20, pady=(25, 12))
        menu = [
            ("Dashboard", self.show_dashboard),
            ("Food Donations", self.show_donations),
            ("Recipients / NGOs", self.show_recipients),
            ("Donation Matching", self.show_matching),
            ("Performance Analysis", self.show_performance),
        ]
        for label, command in menu:
            ttk.Button(nav, text=label, command=command).pack(fill="x", padx=12, pady=5)
        tk.Label(nav, text="PDC Semester Project\nSequential vs Parallel",
                 bg="#214b40", fg="#d5e7df", justify="left",
                 font=("Arial", 9)).pack(side="bottom", anchor="w", padx=18, pady=20)
        self.content = tk.Frame(body, bg="#f3f7f4")
        self.content.pack(side="left", fill="both", expand=True, padx=22, pady=20)

    def clear(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def heading(self, title, subtitle=""):
        tk.Label(self.content, text=title, bg="#f3f7f4", fg="#173b32",
                 font=("Arial", 21, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(self.content, text=subtitle, bg="#f3f7f4", fg="#60736c",
                     font=("Arial", 10)).pack(anchor="w", pady=(4, 15))

    def card(self, parent, label, value, color="#173b32"):
        frame = tk.Frame(parent, bg="white", highlightbackground="#dce8e0", highlightthickness=1)
        frame.pack(side="left", fill="both", expand=True, padx=6, pady=6)
        tk.Label(frame, text=label, bg="white", fg="#60736c", font=("Arial", 10)).pack(anchor="w", padx=15, pady=(13, 3))
        tk.Label(frame, text=str(value), bg="white", fg=color, font=("Arial", 23, "bold")).pack(anchor="w", padx=15, pady=(0, 13))
        return frame

    def make_tree(self, parent, columns, headings, height=12):
        wrap = tk.Frame(parent, bg="white")
        wrap.pack(fill="both", expand=True, pady=8)
        tree = ttk.Treeview(wrap, columns=columns, show="headings", height=height)
        for col, title in zip(columns, headings):
            tree.heading(col, text=title)
            tree.column(col, width=120, anchor="center")
        sy = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        sx = ttk.Scrollbar(wrap, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        tree.grid(row=0, column=0, sticky="nsew")
        sy.grid(row=0, column=1, sticky="ns")
        sx.grid(row=1, column=0, sticky="ew")
        wrap.rowconfigure(0, weight=1); wrap.columnconfigure(0, weight=1)
        return tree

    def show_dashboard(self):
        self.current_view = "dashboard"
        self.clear()
        self.heading("Dashboard", "Overview of surplus food, recipients and donation activity.")
        stats = self.db.stats()
        row = tk.Frame(self.content, bg="#f3f7f4")
        row.pack(fill="x", pady=8)
        self.card(row, "Total donations", stats["donations"])
        self.card(row, "Available donations", stats["available"], "#237a52")
        self.card(row, "Registered recipients", stats["recipients"])
        self.card(row, "Collected donations", stats["collected"], "#2466a3")
        self.card(row, "Matched donations", stats["matched"], "#a66a18")
        self.card(row, "Expired (hidden)", stats["expired"], "#8a5555")
        tk.Label(self.content, text="Recent donations", bg="#f3f7f4", fg="#173b32",
                 font=("Arial", 14, "bold")).pack(anchor="w", pady=(20, 5))
        tree = self.make_tree(self.content, ("id","food","category","qty","unit","city","deadline","status"),
                              ("ID","Food","Category","Quantity","Unit","City","Deadline","Status"), 11)
        for item in self.db.list_donations()[:30]:
            tree.insert("", "end", values=item)

    def show_donations(self):
        self.current_view = "donations"
        self.clear()
        self.heading("Food Donations", "Add surplus food from restaurants, bakeries, grocery stores or households.")
        form = tk.LabelFrame(self.content, text="Add a donation", bg="#f3f7f4", padx=12, pady=10)
        form.pack(fill="x", pady=5)
        fields = [
            ("Donor name", "donor"), ("Food name", "food"), ("Category", "category"),
            ("Quantity", "quantity"), ("Unit (kg/servings)", "unit"), ("City / area", "city"),
            ("Latitude (optional)", "lat"), ("Longitude (optional)", "lon"),
            ("Collection deadline (YYYY-MM-DD HH:MM)", "deadline")
        ]
        entries = {}
        for i, (label, key) in enumerate(fields):
            r, c = divmod(i, 3)
            tk.Label(form, text=label, bg="#f3f7f4").grid(row=r*2, column=c, sticky="w", padx=6, pady=(3,0))
            ent = ttk.Entry(form, width=27)
            ent.grid(row=r*2+1, column=c, sticky="ew", padx=6, pady=(0,7))
            entries[key] = ent
        entries["category"].insert(0, "Prepared Meals")
        entries["unit"].insert(0, "kg")
        entries["deadline"].insert(0, datetime.now().strftime("%Y-%m-%d 23:59"))
        for c in range(3): form.columnconfigure(c, weight=1)

        def add():
            try:
                data = {k: e.get().strip() for k,e in entries.items()}
                if not all(data[k] for k in ("donor","food","category","quantity","unit","city","deadline")):
                    raise ValueError("Please fill all required fields. Coordinates are optional.")
                qty = float(data["quantity"])
                if qty <= 0: raise ValueError("Quantity must be greater than zero.")
                datetime.strptime(data["deadline"], "%Y-%m-%d %H:%M")
                lat = float(data["lat"]) if data["lat"] else None
                lon = float(data["lon"]) if data["lon"] else None
                self.db.add_donation(data, qty, lat, lon)
                messagebox.showinfo("Saved", "Donation added successfully.")
                self.show_donations()
            except Exception as exc:
                messagebox.showerror("Invalid donation", str(exc))
        ttk.Button(form, text="Add Donation", command=add, style="Accent.TButton").grid(row=6, column=2, sticky="e", padx=6, pady=5)

        tk.Label(self.content, text="Donation records", bg="#f3f7f4", fg="#173b32",
                 font=("Arial", 14, "bold")).pack(anchor="w", pady=(15, 4))
        tree = self.make_tree(self.content, ("id","food","category","qty","unit","city","deadline","status"),
                              ("ID","Food","Category","Quantity","Unit","City","Deadline","Status"), 10)
        for item in self.db.list_donations():
            tree.insert("", "end", values=item)
        tk.Label(self.content, text="Expired donations are automatically hidden from this list; their history is retained in the database.", bg="#f3f7f4", fg="#60736c", font=("Arial", 9)).pack(anchor="w", pady=(0, 4))
        actions = tk.Frame(self.content, bg="#f3f7f4")
        actions.pack(fill="x", pady=(0, 5))
        def change_status(status):
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Select a donation", "Select a donation row first.")
                return
            donation_id = int(tree.item(selected[0], "values")[0])
            self.db.update_donation_status(donation_id, status)
            self.show_donations()
        ttk.Button(actions, text="Mark Accepted", command=lambda: change_status("Accepted")).pack(side="left", padx=4)
        ttk.Button(actions, text="Mark Collected", command=lambda: change_status("Collected")).pack(side="left", padx=4)
        ttk.Button(actions, text="Mark Available", command=lambda: change_status("Available")).pack(side="left", padx=4)

    def show_recipients(self):
        self.current_view = "recipients"
        self.clear()
        self.heading("Recipients / NGOs", "Register welfare organizations and the food categories and quantities they need.")
        form = tk.LabelFrame(self.content, text="Register recipient", bg="#f3f7f4", padx=12, pady=10)
        form.pack(fill="x", pady=5)
        fields = [("Organization name","name"),("Contact person","contact"),("Phone / email","phone"),
                  ("Required category","category"),("Required quantity","quantity"),("City / area","city"),
                  ("Latitude (optional)","lat"),("Longitude (optional)","lon")]
        entries = {}
        for i,(label,key) in enumerate(fields):
            r,c = divmod(i,4)
            tk.Label(form,text=label,bg="#f3f7f4").grid(row=r*2,column=c,sticky="w",padx=6,pady=(3,0))
            ent=ttk.Entry(form,width=22); ent.grid(row=r*2+1,column=c,sticky="ew",padx=6,pady=(0,7)); entries[key]=ent
        entries["category"].insert(0,"Prepared Meals")
        for c in range(4): form.columnconfigure(c,weight=1)
        def add():
            try:
                d={k:e.get().strip() for k,e in entries.items()}
                if not all(d[k] for k in ("name","category","quantity","city")):
                    raise ValueError("Name, category, quantity and city are required.")
                q=float(d["quantity"])
                if q<=0: raise ValueError("Required quantity must be greater than zero.")
                lat=float(d["lat"]) if d["lat"] else None
                lon=float(d["lon"]) if d["lon"] else None
                self.db.add_recipient(d,q,lat,lon)
                messagebox.showinfo("Saved","Recipient registered successfully.")
                self.show_recipients()
            except Exception as exc: messagebox.showerror("Invalid recipient",str(exc))
        ttk.Button(form,text="Register Recipient",command=add).grid(row=4,column=3,sticky="e",padx=6,pady=5)
        tree=self.make_tree(self.content,("id","name","contact","phone","category","qty","city"),("ID","Organization","Contact","Phone / Email","Category","Required Qty","City"),12)
        for item in self.db.list_recipients(): tree.insert("","end",values=item)

    def show_matching(self):
        self.current_view = "matching"
        self.clear()
        self.heading("Donation Matching", "Run the same matching rules sequentially or across multiple CPU worker processes.")
        bar=tk.Frame(self.content,bg="#f3f7f4"); bar.pack(fill="x",pady=8)
        tk.Label(bar,text="Parallel workers:",bg="#f3f7f4").pack(side="left")
        workers=ttk.Combobox(bar,values=["2","4",str(max(2,multiprocessing.cpu_count()))],width=7,state="readonly")
        workers.set("2"); workers.pack(side="left",padx=8)
        result_box=tk.Frame(self.content,bg="#f3f7f4"); result_box.pack(fill="both",expand=True)
        status=tk.Label(self.content,text="Choose a processing method to start matching.",bg="#f3f7f4",fg="#60736c")
        status.pack(anchor="w",pady=5)
        def execute(mode):
            donations=self.db.get_match_donations()
            recipients=self.db.get_match_recipients()
            if not donations or not recipients:
                messagebox.showwarning("Not enough data","Add at least one available donation and one recipient first.")
                return
            try:
                if mode=="sequential":
                    results,elapsed=run_sequential(donations,recipients)
                    workers_used=1
                else:
                    workers_used=max(2,int(workers.get()))
                    results,elapsed=run_parallel(donations,recipients,workers_used)
                self.db.replace_matches(results)
                for w in result_box.winfo_children(): w.destroy()
                tree=self.make_tree(result_box,("donation","food","recipient","category","qty","distance","reason"),
                                    ("Donation ID","Food","Recommended Recipient","Category","Qty","Distance","Match details"),12)
                for match in results:
                    tree.insert("","end",values=(match["donation_id"],match["food_name"],match["recipient_name"],
                                  match["category"],match["quantity"],match["distance_text"],match["reason"]))
                save_benchmark(mode,len(donations),len(recipients),workers_used,elapsed)
                status.config(text=f"{mode.title()} matching complete • {len(results)} suitable matches • {elapsed:.6f} seconds • {workers_used} worker(s)")
                if results:
                    messagebox.showinfo("Matching complete",f"Found {len(results)} suitable match(es).\\nExecution time: {elapsed:.6f} seconds")
                else:
                    messagebox.showwarning(
                        "No suitable matches",
                        "No donation-recipient pairs met all matching rules.\\n\\n"
                        + "\\n".join(
                            f"• {reason}: {count} pair(s)"
                            for reason, count in diagnose_no_matches(donations, recipients).items()
                        )
                        + "\\n\\nCheck category, quantity, future deadline and location. "
                          "If coordinates are missing, city names must match; otherwise distance must be within 50 km."
                    )
            except Exception as exc: messagebox.showerror("Matching error",str(exc))
        ttk.Button(bar,text="Run Sequential",command=lambda:execute("sequential")).pack(side="left",padx=8)
        ttk.Button(bar,text="Run Parallel",command=lambda:execute("parallel")).pack(side="left",padx=4)
        ttk.Button(bar,text="Refresh records",command=self.show_matching).pack(side="right")
        self.last_matching_area=result_box

    def show_performance(self):
        self.current_view = "performance"
        self.clear()
        self.heading("Performance Analysis", "Compare execution time, speedup and parallel efficiency from real matching runs.")
        rows=load_benchmarks()
        if not rows:
            tk.Label(self.content,text="No benchmark data yet. Run Sequential and Parallel matching first.",
                     bg="#f3f7f4",fg="#60736c",font=("Arial",12)).pack(anchor="w",pady=20)
            return
        seq=[r for r in rows if r["mode"]=="sequential"]
        par=[r for r in rows if r["mode"]=="parallel"]
        latest_seq=seq[-1]["elapsed_seconds"] if seq else None
        latest_par=par[-1]["elapsed_seconds"] if par else None
        if latest_seq is not None and latest_par is not None and latest_par>0:
            speed=latest_seq/latest_par
            efficiency=speed/max(1,par[-1]["workers"])
            row=tk.Frame(self.content,bg="#f3f7f4"); row.pack(fill="x")
            self.card(row,"Latest sequential time",f"{latest_seq:.6f} s")
            self.card(row,"Latest parallel time",f"{latest_par:.6f} s")
            self.card(row,"Speedup",f"{speed:.3f}x")
            self.card(row,"Parallel efficiency",f"{efficiency*100:.1f}%")
        else:
            tk.Label(self.content,text="Run both modes at least once to calculate speedup and efficiency.",
                     bg="#f3f7f4",fg="#60736c").pack(anchor="w",pady=8)
        try:
            chart=create_benchmark_chart(rows, Path(__file__).resolve().parent / "performance_chart.png")
            if chart:
                self._show_chart(chart)
        except Exception as exc:
            tk.Label(self.content,text=f"Chart unavailable: {exc}",bg="#f3f7f4").pack(anchor="w")
        tree=self.make_tree(self.content,("time","mode","donations","recipients","workers","seconds"),
                            ("Run Time","Mode","Donations","Recipients","Workers","Seconds"),8)
        for r in reversed(rows[-50:]):
            tree.insert("","end",values=(r["created_at"],r["mode"],r["donations"],r["recipients"],r["workers"],f'{r["elapsed_seconds"]:.6f}'))

    def _show_chart(self, path):
        try:
            from PIL import Image, ImageTk
            img=Image.open(path); img.thumbnail((760,300))
            self._chart_img=ImageTk.PhotoImage(img)
            tk.Label(self.content,image=self._chart_img,bg="#f3f7f4").pack(anchor="w",pady=5)
        except ImportError:
            tk.Label(self.content,text=f"Chart saved to {path.resolve()}",bg="#f3f7f4").pack(anchor="w")

    def close(self):
        self.db.close()
        self.root.destroy()

if __name__ == "__main__":
    multiprocessing.freeze_support()
    root=tk.Tk()
    app=FoodWasteApp(root)
    root.protocol("WM_DELETE_WINDOW",app.close)
    root.mainloop()

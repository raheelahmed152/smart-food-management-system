# Smart Food Waste Management System
### Parallel & Distributed Computing Semester Project

A desktop application built with Python, Tkinter, SQLite, multiprocessing, Pandas and Matplotlib. It records surplus food, registers recipient organizations, recommends matches and compares sequential with parallel execution.

## Features
- Dashboard with donation and recipient totals.
- Food donation registration (donor, food, category, quantity, city, deadline and optional coordinates).
- NGO/recipient registration (organization, contact, category, required quantity, city and optional coordinates).
- Smart matching using category, quantity, deadline and location.
- Sequential matching using one process.
- Parallel matching using Python `ProcessPoolExecutor` and multiple CPU worker processes.
- Donation status workflow: Available → Matched → Accepted → Collected (status can be updated from the donations list).
- Benchmark history, execution-time chart, speedup and parallel efficiency.
- Local SQLite database; data stays on this computer.

## Requirements
- Python 3.10 or newer (Python 3.11/3.12 recommended).
- VS Code with Python extension.
- Internet is not required after Python packages are installed.

## Run on Windows (PowerShell)
Open this folder in VS Code, then run:

```powershell
py -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

If PowerShell blocks activation, use:
```powershell
.venv\\Scripts\\python.exe -m pip install -r requirements.txt
.venv\\Scripts\\python.exe app.py
```

## Run on macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Tkinter is included with most standard Python installers. On Linux, if Tkinter is missing, install the OS package `python3-tk`.

## Quick demo data
1. Open **Food Donations** and add:
   - Donor: Sunrise Bakery
   - Food: Bread packs
   - Category: Bakery
   - Quantity: 25
   - Unit: kg
   - City: Karachi
   - Deadline: a future date/time, e.g. `2027-01-15 20:00`
2. Open **Recipients / NGOs** and add:
   - Organization: Edhi Food Support
   - Category: Bakery
   - Required quantity: 10
   - City: Karachi
3. Open **Donation Matching** and click **Run Sequential**, then **Run Parallel**.
4. Open **Performance Analysis** to inspect timings, speedup, efficiency and chart.

Use exactly the same category text for the donation and recipient. If coordinates are not supplied, city names must match. If all four coordinates are supplied, the recipient must be within 50 km. A donation is not matched after its collection deadline.

## Matching rules
A donation-recipient pair is recommended when:
1. The food categories match (case-insensitive).
2. Donation quantity is at least the recipient's required quantity.
3. The deadline has not passed.
4. Locations match: same city when coordinates are missing; otherwise within 50 km using the Haversine distance formula.

The application produces recommendations; it does not contact NGOs or arrange physical collection automatically.

## PDC concepts demonstrated
- **Data parallelism:** donation records are split into chunks.
- **Task distribution:** each chunk is assigned to a worker process.
- **Multicore processing:** workers execute matching concurrently using CPU processes.
- **Synchronization:** the parent process waits for all worker results and combines them.
- **Performance evaluation:** `perf_counter()` measures elapsed time.
- **Speedup:** sequential time / parallel time.
- **Parallel efficiency:** speedup / number of workers.

## Important performance note
Parallel processing is not guaranteed to be faster for small datasets. Creating worker processes has overhead. Use larger test datasets and repeat runs for a meaningful comparison. A speedup below 1 means the parallel run was slower for that test.

## Project files
- `app.py` — Tkinter desktop GUI.
- `database.py` — SQLite schema and database operations.
- `matching.py` — sequential and multiprocessing matching algorithms.
- `performance.py` — benchmark CSV and chart generation.
- `food_waste.db` — created automatically on first run.
- `benchmarks.csv` — created after benchmark runs.
- `performance_chart.png` — generated performance chart.
- `ANTIGRAVITY_PROMPT.md` — prompt to use with Google Antigravity for future enhancements.

## Reset demo data
Close the app, then delete `food_waste.db` and `benchmarks.csv`. They will be recreated on next launch.


## Automatic expired-donation handling (updated)
- When a donation deadline passes, its status is automatically changed to `Expired`.
- Expired donations are hidden from the active Food Donations list and are excluded from matching.
- The desktop app checks for newly expired donations every 60 seconds and refreshes the active dashboard/donation/matching screen.
- Expired records are retained in SQLite for history and audit; they are not permanently deleted. The dashboard shows an `Expired (hidden)` count.
- Expired donations cannot be marked Available again. Add a new donation with a future deadline instead.

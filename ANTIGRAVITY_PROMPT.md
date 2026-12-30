# Prompt for Google Antigravity

Open this entire project and understand its existing architecture before changing anything.

Project: Smart Food Waste Management System — a Python Tkinter desktop application for a Parallel & Distributed Computing semester project.

Keep the existing core requirements:
- Python, Tkinter GUI, SQLite database, Pandas, multiprocessing and Matplotlib.
- Food donors can add surplus food details.
- NGOs/recipients can register required food category, quantity and location.
- Matching uses category, available quantity, deadline and location.
- Implement and preserve both sequential and multiprocessing matching.
- Show measured execution time, speedup = sequential_time / parallel_time, and efficiency = speedup / workers.
- Keep all database writes safe and avoid blocking the UI during long computations.
- Maintain compatibility with Windows and macOS, and Python 3.10+.

First inspect app.py, database.py, matching.py and performance.py. Then:
1. Identify bugs and explain them before modifying.
2. Add automated unit tests for matching rules and performance formulas.
3. Improve GUI usability without removing any working feature.
4. Add CSV export for donations, recipients, matches and benchmark history.
5. Add a seeded demo-data option, but never insert duplicate demo records automatically.
6. Keep multiprocessing worker functions at module level so Windows/macOS spawn works.
7. Do not claim parallel speedup if the measured result is slower.
8. Update README with exact tested run instructions.
Run tests and report the exact commands and outcomes. Do not replace the project with a web app.

# How the project works

1. The Tkinter interface collects donation and recipient data.
2. `database.py` stores records in a local SQLite database.
3. The matching screen loads available donations and active recipients.
4. `matching.py` applies identical eligibility rules in both modes:
   category, quantity, deadline and location.
5. Sequential mode checks donations one by one in the main process.
6. Parallel mode divides donations into chunks and sends each chunk to a separate CPU process.
7. The main process waits for workers, combines their results and stores recommendations.
8. `performance.py` records actual wall-clock times in `benchmarks.csv`.
9. Performance Analysis calculates speedup and efficiency and plots the latest sequential/parallel comparison.

## Formulas
- Speedup = Sequential execution time / Parallel execution time
- Parallel efficiency = Speedup / Number of workers

If parallel time is greater than sequential time, speedup is below 1. That is a valid experimental result because process startup and communication have overhead.

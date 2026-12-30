import csv
from datetime import datetime
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT=Path(__file__).resolve().parent
CSV_PATH=ROOT/"benchmarks.csv"

def save_benchmark(mode,donations,recipients,workers,elapsed):
    new_file=not CSV_PATH.exists()
    with CSV_PATH.open("a",newline="",encoding="utf-8") as f:
        writer=csv.writer(f)
        if new_file: writer.writerow(["created_at","mode","donations","recipients","workers","elapsed_seconds"])
        writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"),mode,donations,recipients,workers,f"{elapsed:.9f}"])

def load_benchmarks():
    if not CSV_PATH.exists(): return []
    # Pandas is used to load and normalize benchmark records for analysis.
    try:
        frame = pd.read_csv(CSV_PATH)
    except (pd.errors.EmptyDataError, pd.errors.ParserError):
        return []
    if frame.empty: return []
    for column in ("donations", "recipients", "workers"):
        frame[column] = frame[column].astype(int)
    frame["elapsed_seconds"] = frame["elapsed_seconds"].astype(float)
    return frame.to_dict(orient="records")

def create_benchmark_chart(rows,path):
    if not rows: return None
    latest={}
    for r in rows: latest[r["mode"]]=r
    modes=[m for m in ("sequential","parallel") if m in latest]
    if not modes: return None
    values=[latest[m]["elapsed_seconds"] for m in modes]
    fig,ax=plt.subplots(figsize=(8,3.2))
    bars=ax.bar([m.title() for m in modes],values)
    ax.set_title("Sequential vs Parallel Execution Time")
    ax.set_ylabel("Time (seconds)")
    ax.grid(axis="y",alpha=.25)
    for bar,val in zip(bars,values):
        ax.text(bar.get_x()+bar.get_width()/2,bar.get_height(),f"{val:.5f}s",ha="center",va="bottom",fontsize=9)
    fig.tight_layout()
    fig.savefig(path,dpi=130)
    plt.close(fig)
    return Path(path)

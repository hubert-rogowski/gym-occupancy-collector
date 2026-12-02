import pandas as pd
import os
import glob
import matplotlib.pyplot as plt

script_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(script_dir)
reports_dir = os.path.join(parent_dir, "reports")

file_match="report*.csv"
scanned_files=glob.glob(os.path.join(reports_dir, file_match))

if not scanned_files:
    print(f"scanned_files var is empty for reports_dir: \"{reports_dir}\" with match: \"{file_match}\"")
else:
    df = pd.concat(
        (pd.read_csv(f, usecols=["week_day", "hour", "Members"]) for f in scanned_files),
        ignore_index=True,
    )

    pivot = df.pivot_table(index="week_day", columns="hour", values="Members", aggfunc="mean")
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

    fig, ax = plt.subplots()
    ax.set_yticks(range(7))
    ax.set_yticklabels(days) 
    ax.set_xticks(range(0, 24, 2))
    ax.set_xlabel("Hour")
    ax.set_ylabel("Weekday")
    ax.set_title("Average gym occupancy by weekday & hour (Jun–Dec 2026, 4,100+ hourly readings)")


    im = ax.imshow(pivot, cmap="viridis", aspect="auto")
    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label("Avg. members present")

    docs_dir=os.path.join(parent_dir, "docs")
    os.makedirs(docs_dir, exist_ok=True)
    plt.savefig(os.path.join(docs_dir, "heatmap_weekday_hour.png"), dpi=150,bbox_inches="tight")

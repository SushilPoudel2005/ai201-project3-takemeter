#!/usr/bin/env python3
"""
check_dataset.py — validate your labeled CSV before uploading to the Colab notebook.

Checks:
  - required columns present (text, label)
  - only allowed labels used (analysis | hot_take | reaction), no blanks/typos
  - no duplicate texts
  - label balance (warns if any label >70% or <20%, per the assignment rules)
  - basic length stats

Usage:
    python scripts/check_dataset.py data/nba_takes_labeled.csv
"""
import sys
from collections import Counter

import pandas as pd

ALLOWED = {"analysis", "hot_take", "reaction"}


def main(path):
    df = pd.read_csv(path)
    problems = []

    for col in ("text", "label"):
        if col not in df.columns:
            problems.append(f"MISSING required column: {col}")
    if problems:
        print("\n".join(problems))
        sys.exit(1)

    n = len(df)
    labels = df["label"].astype(str).str.strip()

    bad = sorted(set(labels) - ALLOWED)
    if bad:
        problems.append(f"Unexpected/blank labels found: {bad} — fix these to one of {sorted(ALLOWED)}")

    blanks = int((labels == "").sum() + labels.isin(["nan", "None"]).sum())
    if blanks:
        problems.append(f"{blanks} rows have a blank/NaN label")

    dupes = int(df["text"].duplicated().sum())
    if dupes:
        problems.append(f"{dupes} duplicate texts — remove them (risk of train/test leakage)")

    counts = Counter(labels[labels.isin(ALLOWED)])
    print(f"\n=== {path} ===")
    print(f"Total rows: {n}")
    print("Label distribution:")
    for lab in sorted(ALLOWED):
        c = counts.get(lab, 0)
        pct = 100 * c / n if n else 0
        flag = ""
        if pct > 70:
            flag = "  <-- TOO HIGH (>70%): collect more of the others"
        elif pct < 20:
            flag = "  <-- TOO LOW (<20%): collect more of this label"
        print(f"  {lab:10s} {c:4d}  ({pct:5.1f}%){flag}")

    lengths = df["text"].astype(str).str.len()
    print(f"Text length: min={lengths.min()}  median={int(lengths.median())}  max={lengths.max()}")

    if n < 200:
        problems.append(f"Only {n} rows — need at least 200 labeled examples")

    print()
    if problems:
        print("ISSUES TO FIX:")
        for p in problems:
            print("  - " + p)
        sys.exit(1)
    print("All checks passed. Ready to upload to the Colab notebook.")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/nba_takes_labeled.csv")

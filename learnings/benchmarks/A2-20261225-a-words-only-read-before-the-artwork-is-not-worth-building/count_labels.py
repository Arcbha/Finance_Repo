"""precision and matched findings from trial-labels.csv, by mode"""
import collections
import csv
import pathlib

rows = list(csv.DictReader(open(pathlib.Path(__file__).with_name("trial-labels.csv"))))
print("labels:", dict(collections.Counter(r["label"] for r in rows)))
for name, keep in (("quick", "False"), ("thinking", "True"), ("all", None)):
    mine = [r for r in rows if keep in (None, r["think"])]
    print(name, len(mine), "points,", f"{sum(r['label'] == '2' for r in mine) / len(mine):.0%} right")

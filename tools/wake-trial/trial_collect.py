#!/usr/bin/env python3
"""trial_collect.py <folder> [--repo OWNER/NAME]: download the trial's log rows with gh (read-only calls). Run it again any time; it skips what it has."""
import argparse, io, json, subprocess, zipfile
from pathlib import Path

ap = argparse.ArgumentParser(); ap.add_argument("folder"); ap.add_argument("--repo", default="Arcbha/Finance_Repo"); a = ap.parse_args()
out = Path(a.folder); out.mkdir(parents=True, exist_ok=True)
api = lambda path: subprocess.run(["gh", "api", f"repos/{a.repo}/actions/{path}"], capture_output=True, check=True).stdout
page, old = 1, 0
while found := json.loads(api(f"artifacts?per_page=100&page={page}"))["artifacts"]:
    for x in found:
        to = out / f"{x['name']}.json"
        if not x["name"].startswith("wake-row-") or to.exists(): continue
        if x["expired"]: old += 1; continue
        to.write_bytes(zipfile.ZipFile(io.BytesIO(api(f"artifacts/{x['id']}/zip"))).read("row.json"))
    page += 1
print(f"{len(list(out.glob('*.json')))} rows in {out}, {old} expired before they were collected")

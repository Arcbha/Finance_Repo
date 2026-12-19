from pathlib import Path

D = Path(__file__).resolve().parents[1]
n = (D / "notes.md").read_text().replace("LOCK-IN (number):", "LOCK-IN (contrast):")
(D / "notes.md").write_text(n)
j = (D / "tools/write_json.py").read_text().replace("Kotak Mutual Fund sees the repo rate near 6.25% per year.", "Kotak Mutual Fund sees 6.25% per year.")
(D / "tools/write_json.py").write_text(j)
print("ok")

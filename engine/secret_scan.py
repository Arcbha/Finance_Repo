"""Finance_Repo is public (Archit 2026-12-25: kept public for free GitHub Actions). This check stops a live key or token from
entering a tracked file: `python3 engine/secret_scan.py` lists file:line and the kind, never the value, and exits 1 on any hit.
engine/test_secret_scan.py runs it on every pull request. Third-party text (licences, font notices) is not a key and passes."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KINDS = {
    "Anthropic or OpenAI key": r"(?<![\w/.-])sk-(?:ant-|proj-)?[A-Za-z0-9_-]{32,}",
    "GitHub token": r"\b(?:ghp|gho|ghs|ghu|ghr)_[A-Za-z0-9]{36}\b|\bgithub_pat_[A-Za-z0-9_]{60,}",
    "AWS key": r"\bAKIA[0-9A-Z]{16}\b",
    "private key": r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----",
    "Slack token": r"\bxox[abprs]-[A-Za-z0-9-]{20,}",
    "Google key": r"\bAIza[0-9A-Za-z_-]{35}\b",
    "ElevenLabs key": r"(?<![\w-])sk_[a-f0-9]{48}\b",
    "key in an assignment": r"(?i)\b[A-Z_]*(?:API_KEY|SECRET|TOKEN|PASSWORD)\s*[:=]\s*[\"']?(?!\$|<|\{|your|xxx|changeme)[A-Za-z0-9_\-]{24,}",
}
SKIP = re.compile(r"\.(png|jpe?g|webp|gif|mp4|mov|mp3|wav|ttf|otf|woff2?|pdf|zip|ico|lottie)$|(^|/)(node_modules|fixtures/replay)/", re.I)


def scan(files=None):
    """[(path, line, kind)] for every tracked text file (or the given ones)"""
    files = files or subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    out = []
    for f in files:
        p = ROOT / f
        if SKIP.search(f) or not p.is_file() or p.stat().st_size > 3_000_000:
            continue
        text = p.read_text(errors="ignore")
        for kind, rx in KINDS.items():
            for m in re.finditer(rx, text):
                out.append((f, text.count("\n", 0, m.start()) + 1, kind))
    return out


def main():
    hits = scan(sys.argv[1:] or None)
    for f, line, kind in hits:
        print(f"✗ {f}:{line}: looks like a {kind} (value not shown). Remove it and rotate the key; this repository is public.")
    print("PASS · no key or token in tracked files" if not hits else f"FAIL · {len(hits)} possible secret(s)")
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()

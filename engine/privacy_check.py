#!/usr/bin/env python3
"""engine/privacy_check.py — keep the public repo free of secrets and personal details (editor 2026-12-08:
"ensure there is no cybersecurity threat or privacy … no tokens saved or keys saved in the code … it should not show
my email id as well or any instagram pages links as well").

Scans every tracked text file for:
  · secrets   API keys / tokens / private keys in known formats (Anthropic, OpenAI, OpenRouter, GitHub, AWS, Google,
              Slack, Hugging Face, Replicate, JWTs, cookie sessions, OAuth refresh/access tokens)
  · emails    personal mailboxes (gmail, outlook, yahoo, hotmail, icloud, proton); bot/noreply and font-licence
              addresses in third-party files are allowed (ALLOW_EMAIL)
  · instagram links to Instagram posts, reels or pages (instagram.com/<anything>, instagr.am) — a link is never
              committed; references keep only their id (scripts/inbox.py and engine/ingest.py redact it)

    python3 engine/privacy_check.py           list every hit, exit 1 if any
    python3 engine/privacy_check.py --quiet   one summary line (rules_check)

Credentials live only in GitHub → Settings → Secrets (Actions) and in a local, ignored .env.
"""
import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SECRET = re.compile(
    r"(?<![A-Za-z0-9_-])sk-(?:ant-|or-v1-|proj-)?[A-Za-z0-9_-]{30,}|\bgh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}"
    r"|\bAKIA[0-9A-Z]{16}\b|\bAIza[0-9A-Za-z_-]{35}|\bxox[abprs]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY"
    r"|\beyJ[A-Za-z0-9_-]{20,}\.eyJ[A-Za-z0-9_-]{10,}|\bhf_[A-Za-z0-9]{30,}|\br8_[A-Za-z0-9]{30,}|glpat-[A-Za-z0-9_-]{20,}"
    r"|sessionid[=\t ]+[0-9]{5}|ds_user_id[=\t ]+[0-9]{5}"
    r"|\"(?:refresh|access|id)_token\"\s*:\s*\"[^\"]{16,}\""
    r"|\b(?:ELEVENLABS|OPENROUTER|DEEPSEEK|ANTHROPIC|SEEDANCE|OPENAI|CLAUDE)[A-Z_]*(?:KEY|TOKEN|SECRET)S?\s*=\s*[\"']?[A-Za-z0-9_\-]{16,}")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@(?:gmail|googlemail|outlook|hotmail|live|yahoo|icloud|me|proton|protonmail)\.[a-z.]{2,}", re.I)
INSTAGRAM = re.compile(r"(?:instagram\.com|instagr\.am)/[A-Za-z0-9_.]+", re.I)

# third-party font / style-library credits ship their authors' own published addresses
ALLOW_EMAIL = re.compile(r"lemomo\.studio@|amkryukov@|soytutype@|jonpinhorn\.typedesign@|impallari@|gbrenda1987@|[+]@gmail", re.I)
ALLOW_IG = re.compile(r"instagram\.com/(?:accounts/login|explore)\b", re.I)
SKIP = re.compile(r"(^|/)(node_modules|package-lock\.json)|\.min\.js$")


def tracked():
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True).stdout.decode().split("\0")
    return [p for p in out if p and not SKIP.search(p)]


def scan():
    hits = []
    for rel in tracked():
        p = ROOT / rel
        try:
            if p.stat().st_size > 2_000_000:
                continue
            data = p.read_bytes()
        except OSError:
            continue
        if b"\0" in data[:4096]:
            continue
        text = data.decode("utf-8", "replace")
        for n, line in enumerate(text.splitlines(), 1):
            for kind, rx, allow in (("secret", SECRET, None), ("email", EMAIL, ALLOW_EMAIL), ("instagram", INSTAGRAM, ALLOW_IG)):
                for m in rx.finditer(line):
                    if allow and allow.search(m.group(0)):
                        continue
                    shown = m.group(0) if kind != "secret" else m.group(0)[:8] + "…"
                    hits.append((kind, rel, n, shown))
    return hits


def main():
    hits = scan()
    if "--quiet" in sys.argv:
        kinds = sorted({h[0] for h in hits})
        print("clean" if not hits else f"{len(hits)} hit(s): {', '.join(kinds)} — run python3 engine/privacy_check.py")
    else:
        for kind, rel, n, shown in hits:
            print(f"✗ {kind:9} {rel}:{n}  {shown}")
        print("PASS — no secrets, personal emails or Instagram links" if not hits else f"FAIL — {len(hits)} hit(s)")
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()

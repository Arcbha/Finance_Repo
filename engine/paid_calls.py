#!/usr/bin/env python3
"""engine/paid_calls.py — the paid half of a post's checkpoints (2026-12-23): what was asked, whether it was answered, the answer.

The stage checkpoints (engine/produce.py .produce-<stage>.json) say a stage finished; steps.jsonl says what it cost. Neither knew
that a model had already answered when the process died before the stage saved its files, so the next run asked, and paid, again.
Every structured model request now goes through ask():

  sent      written before the request leaves. Found again in the same run → Unresolved (never a blind second request); found by a
            later run → asked once more, because the first run is dead and a text call has no id to look up.
  answered  the reply is saved before anyone reads it. The same request again → the saved reply, no call.
  rejected  the engine's checks refused the reply (settle(ok=False)): the same request may be asked again.

The key is the request itself (prompt, attached pictures, model), so changed facts, copy or sheets are a new request. A stage the
request names in controller_redo passes RM_PAID_FRESH=1: replies saved by an earlier build request are not reused, while a crash
inside this same request still is. Pictures and clips keep their own receipts beside the file (engine/seedream.py, seedance.py).

  studio/carousels/<slug>/.paid-calls.json      committed with the post · python3 engine/paid_calls.py <slug> prints it
"""
import contextlib
import fcntl
import json
import os
import sys
import tempfile
import time
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEAD_AFTER_S = 3 * 3600        # no build-now run lives this long (its limit is 150 min)


class Unresolved(RuntimeError):
    """the same request already left in this run and its outcome is unknown"""


def request_id():
    return os.environ.get("REQ", "")


def attempt():
    """this runner's identity: two GitHub builds never run at once (concurrency group), so another id means a dead run"""
    rid = os.environ.get("GITHUB_RUN_ID", "")
    return f"{rid}.{os.environ.get('GITHUB_RUN_ATTEMPT', '1')}" if rid else ""


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def dead(row):
    """an unfinished row whose run is gone. The time is read from the row: a fresh checkout resets every file's mtime."""
    if attempt() and row.get("attempt"):
        return row["attempt"] != attempt()
    return age_s(row) >= DEAD_AFTER_S


def age_s(row):
    try:
        return time.time() - datetime.fromisoformat(row["at"]).timestamp()
    except (KeyError, ValueError, TypeError):
        return 0


def stamp():
    return {"at": now(), "req": request_id(), "attempt": attempt()}


def write_json(path, data):
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(f.name, path)


def ledger(d):
    return Path(d) / ".paid-calls.json"


def load(d):
    try:
        return json.loads(ledger(d).read_text())
    except (OSError, ValueError):
        return {}


@contextlib.contextmanager
def changing(d):
    """one process at a time reads and rewrites a post's ledger: two that asked at once both found no row, and both paid"""
    at = Path(tempfile.gettempdir()) / f"paid-calls-{sha256(str(Path(d).resolve()).encode()).hexdigest()[:16]}.lock"
    with at.open("w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def put(d, key, row):
    with changing(d):
        write_json(ledger(d), {**load(d), key: row})


def key_of(step, provider, request, files=()):
    pictures = [sha256(Path(f).read_bytes()).hexdigest() for f in files if Path(f).is_file()]
    return f"{step}-" + sha256(json.dumps([provider, request, pictures], ensure_ascii=False).encode()).hexdigest()[:20]


def ask(d, step, provider, request, send, files=()):
    """→ (reply, key, reused). send() makes the call and returns a JSON-able reply. d: the post's folder."""
    d = Path(d)
    key = key_of(step, provider, request, files)
    if not d.is_dir():
        return send(), key, False
    with changing(d):
        rows = load(d)
        row = rows.get(key) or {}
        fresh = os.environ.get("RM_PAID_FRESH") == "1" and row.get("req") != request_id()
        if row.get("status") == "answered" and not fresh:
            print(f"{step}: the {provider} reply saved at {row.get('at')} is reused, no call", file=sys.stderr)
            return row["reply"], key, True
        if row.get("status") == "sent" and not dead(row):
            raise Unresolved(f"{step}: this {provider} request already left at {row.get('at')} and its outcome is unknown; "
                             "not sent again in this run")
        sent = {"step": step, "provider": provider, "status": "sent", **stamp(),
                **({"resent_after": row["at"]} if row.get("status") == "sent" else {})}
        write_json(ledger(d), {**rows, key: sent})
    try:
        reply = send()
    except RuntimeError as exc:             # the provider said no (limit, error reply): nothing was delivered
        put(d, key, {**sent, "status": "failed", "error": type(exc).__name__})
        raise
    except Exception as exc:
        # an HTTP status is an answer too; a gateway timeout, a timeout or a dropped connection is not
        if getattr(exc, "code", None) not in (None, 502, 504):
            put(d, key, {**sent, "status": "failed", "error": f"HTTP {exc.code}"})
        raise
    put(d, key, {**sent, "status": "answered", "reply": reply})
    if d.parent == ROOT / "studio/carousels":
        import run_save
        run_save.push(d.name)               # the machine may go before the run's last step saves it
    return reply, key, False


def settle(d, keys, ok):
    """the step is over and the engine judged its replies (the first answer and its repairs together): refused ones are never
    replayed, accepted ones stay until a newer set of the same step is accepted"""
    d = Path(d)
    with changing(d):
        rows = load(d)
        keys = [k for k in keys if k in rows]
        if not keys:
            return
        steps = {rows[k]["step"] for k in keys}
        for k, r in rows.items():
            if r.get("status") != "answered" or r["step"] not in steps or (ok and k in keys):
                continue
            if ok or k in keys:
                r.update(status="superseded" if ok else "rejected")
                said = r.pop("reply", None)
                if not ok and r.get("provider") in ("deepseek", "sol", "claude-opus"):   # under another name: never replayed as an answer, but carousel_replay.py
                    r["refused_reply"] = said                       # can learn from it (the refused words of tests 33 and 34 were lost, E-223;
                    # test 45's refused plan too, E-264)
                elif r["step"] in ("review", "recheck") and said is not None:
                    r["earlier_reply"] = said       # a look a later one replaced: what the desk had asked for could not be told (E-416)
        write_json(ledger(d), rows)


def restore(d, key):
    """a refused answer that today's checks accept is an answer again → its key"""
    with changing(d):
        rows = load(d)
        if "refused_reply" in rows.get(key, {}):
            rows[key]["reply"] = rows[key].pop("refused_reply")
            rows[key]["status"] = "answered"
            write_json(ledger(d), rows)
    return key


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    for k, r in load(ROOT / "studio/carousels" / sys.argv[1]).items():
        print(f"{r.get('at', ''):<26} {r.get('step', ''):<9} {r.get('provider', ''):<14} {r.get('status', '')}"
              + (f" (resent after {r['resent_after']})" if r.get("resent_after") else ""))

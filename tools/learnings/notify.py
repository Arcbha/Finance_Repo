#!/usr/bin/env python3
"""tools/learnings/notify.py: tells Account 1's thread about findings it has not been told about (learnings-check.yml).

    notify.py <check.json> <seen.txt> [<time of the last comment>] > comment.md      empty output = nothing to say

One comment per new version of a finding, ever: each comment carries `id@key` marks and a version already marked is left out.
Each comment wakes a paid conversation, so new findings are gathered for three hours after the last one; a P0 or a safety problem
goes at once. The comment holds ids, keys and fixed words only. It never quotes a finding, because the reader of the comment is a model."""
import datetime as dt, hashlib, json, sys
from pathlib import Path

MOST, GATHER = 20, dt.timedelta(hours=2, minutes=50)     # a little under three hours, so a three-hourly run is never just too early


def comment(check, seen, last=None, now=None):
    look = [(f"{x['id']}@{x['key']}@{x['why'].replace(' ', '-')}@{x['since']}", f"- `{x['id']}` · {x['why']} · key `{x['key']}`") for x in check["look"]]
    bad = check["problems"]
    if bad:                         # paths come from the other account, so only their number is given
        mark = "problems@" + hashlib.sha256(json.dumps(bad, sort_keys=True).encode()).hexdigest()[:16]
        look.insert(0, (mark, f"- {len(bad)} safety or format problem(s) on the branch: run `python3 tools/learnings/learnings.py check`"))
    fresh = [x for x in look if x[0] not in seen][:MOST]
    known = {m.rsplit("@", 2)[0] for m in seen}
    urgent = bad and look[0] in fresh or any(x.get("priority") == "P0" and f"{x['id']}@{x['key']}" not in known for x in check["look"])
    if not fresh or (last and not urgent and (now or dt.datetime.now(dt.timezone.utc)) - last < GATHER):
        return ""
    return "\n".join(["**Learnings check: needs a look**", "", *(line for _, line in fresh), "",
                      "<!-- learnings-marks", *(m for m, _ in fresh), "-->"]) + "\n"


if __name__ == "__main__":
    when = dt.datetime.fromisoformat(sys.argv[3].replace("Z", "+00:00")) if len(sys.argv) > 3 and sys.argv[3] else None
    sys.stdout.write(comment(json.loads(Path(sys.argv[1]).read_text()), set(Path(sys.argv[2]).read_text().split()), when))

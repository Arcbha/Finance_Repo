#!/usr/bin/env python3
"""tools/learnings/notify.py: tells Account 1's thread about findings it has not been told about (learnings-check.yml).

    notify.py <check.json> <seen.txt> > comment.md      empty output = nothing to say

One comment per new version of a finding, ever: each comment carries `id@key` marks and a version already marked is left out.
The comment holds ids, keys and fixed words only. It never quotes a finding, because the reader of the comment is a model."""
import hashlib, json, sys
from pathlib import Path

MOST = 20


def comment(check, seen):
    look = [(f"{x['id']}@{x['key']}@{x['why'].replace(' ', '-')}@{x['since']}", f"- `{x['id']}` · {x['why']} · key `{x['key']}`") for x in check["look"]]
    bad = check["problems"]
    if bad:                         # paths come from the other account, so only their number is given
        mark = "problems@" + hashlib.sha256(json.dumps(bad, sort_keys=True).encode()).hexdigest()[:16]
        look.insert(0, (mark, f"- {len(bad)} safety or format problem(s) on the branch: run `python3 tools/learnings/learnings.py check`"))
    fresh = [x for x in look if x[0] not in seen][:MOST]
    if not fresh:
        return ""
    return "\n".join(["**Learnings check: needs a look**", "", *(line for _, line in fresh), "",
                      "<!-- learnings-marks", *(m for m, _ in fresh), "-->"]) + "\n"


if __name__ == "__main__":
    sys.stdout.write(comment(json.loads(Path(sys.argv[1]).read_text()), set(Path(sys.argv[2]).read_text().split())))

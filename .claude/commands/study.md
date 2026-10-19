---
description: Studio — study new reference videos once (cards for anything in references/inbox not yet studied)
argument-hint: "[max cards, default 5]"
---
1. Catch up on mechanical cards: `python3 engine/ingest.py` (it measures any `references/inbox/*.mp4` without a card and skips the rest). If the videos are LFS pointers, run `git lfs pull -I "references/inbox/*.mp4"` first.
2. Count entries in `references/index.json` with `"studied": false`. If there are none, say "Nothing new to study." and stop.
3. Run the **studier** agent: "study up to N unstudied cards", where N = $1 if given, else 5.
4. Show the studier's report lines and any new entries in `studio/requests.md`, plus one line with the tokens the run used. Then `npm run save -- "study: <ids>"`.

"""Deterministic pre-market intake before any planner or relay request."""
import json
import sys
from datetime import datetime, timedelta

import morning


def prepare(slug, now):
    day = now.date()
    if slug != f"premarket-{day}":
        raise ValueError("Pre-market request date differs from today's session")
    folder = morning.OUT / str(day)
    path = folder / "candidates.json"
    data = {}
    if path.is_file() and (folder / "candidates.md").is_file():
        try:
            saved = json.loads(path.read_text())
            age = now - datetime.fromisoformat(saved["gathered"])
            if saved["date"] == str(day) and timedelta() <= age < timedelta(minutes=15):
                data = saved
        except (KeyError, ValueError, TypeError):
            pass
    if not data:
        morning.gather(day, 15)
        data = json.loads(path.read_text())
    count = len(json.loads(morning.CFG.read_text())["feeds"]) - len(data["feed_errors"])
    if count < 3 or not data["candidates"]:
        raise ValueError(f"{count} feeds answered, {len(data['candidates'])} candidates. Need 3 feeds and usable news.")
    return (f"Pre-market feed gathering already completed at {data['gathered']}. "
            f"Use news/morning/{day}/candidates.md and candidates.json directly. Do not delegate or repeat gathering, "
            "feed discovery or source listing. These are leads only. Verify material claims independently. "
            "Check existing facts and shortlist before commissioning work. Run simple engine commands directly, "
            "never in a separate model stage. Wait for foreground results; never use shell polling.")


if __name__ == "__main__":
    try:
        note = prepare(sys.argv[1], datetime.now(morning.IST))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"Pre-market intake unavailable: {exc}", file=sys.stderr)
        sys.exit(1)
    from pathlib import Path
    Path(sys.argv[2]).write_text(note)

"""Runs start about an hour early, make the video, then wait here so it goes out on time.
GitHub's schedule is in UTC, so each posting time has a winter and a summer start; only the right one runs."""
import os, sys, time
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

HERE = ZoneInfo("America/Los_Angeles")
POSTS = ("09:15", "14:15", "19:15")
EARLY = timedelta(minutes=55)


def target(cron, now):
    """The posting time this scheduled start is for, or None if it is the other season's start."""
    minute, hour = (int(x) for x in cron.split()[:2])
    start = now.astimezone(timezone.utc).replace(hour=hour, minute=minute, second=0, microsecond=0)
    if start > now + timedelta(minutes=5):          # GitHub began it after midnight UTC
        start -= timedelta(days=1)
    post = (start + EARLY).astimezone(HERE)
    return post if post.strftime("%H:%M") in POSTS else None


if __name__ == "__main__":
    now, cron = datetime.now(timezone.utc), os.environ.get("CRON", "")
    if sys.argv[1] == "check":
        post = target(cron, now) if cron else None
        go = "yes" if post or not cron else "no"
        print(f"go={go}\nat={int(post.timestamp()) if post else 0}")
    else:
        left = int(sys.argv[2]) - time.time()
        print(f"Holding the video for {max(0, left) / 60:.0f} minutes")
        time.sleep(max(0, min(left, 5400)))

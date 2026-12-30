"""Decides whether a scheduled start should make a video, then holds the video until its posting time.

GitHub's timer can run late or skip, so it knocks every 20 minutes around each posting time. The first
knock that gets through makes the video. Later ones find the slot taken and stop within seconds.
Everything is worked out in Los Angeles time, so clock changes need no attention."""
import json, os, sys, time, urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

HERE = ZoneInfo("America/Los_Angeles")
POSTS = ("09:15", "14:15", "19:15")
EARLY, LATE = timedelta(minutes=75), timedelta(minutes=100)
SLOTS = "state/slots.json"


def slot(now):
    """The posting time we are close enough to, or None."""
    now = now.astimezone(HERE)
    for t in POSTS:
        h, m = map(int, t.split(":"))
        post = now.replace(hour=h, minute=m, second=0, microsecond=0)
        if post - EARLY <= now <= post + LATE:
            return post
    return None


def name(post):
    return post.strftime("%Y-%m-%d %H:%M")


def taken(post):
    with open(SLOTS) as f:
        return name(post) in json.load(f)


def mark(slot_name):
    with open(SLOTS) as f:
        done = json.load(f)
    if slot_name and slot_name not in done:
        with open(SLOTS, "w") as f:
            json.dump((done + [slot_name])[-30:], f, indent=1)


def someone_is_on_it():
    """True if another run is already making a video. If GitHub can't say, carry on: a later check catches doubles."""
    try:
        base, me = f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/actions", os.environ["GITHUB_RUN_ID"]

        def get(url):
            req = urllib.request.Request(url, headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        for run in get(f"{base}/workflows/daily.yml/runs?per_page=15")["workflow_runs"]:
            if str(run["id"]) != me and run["status"] != "completed":
                for job in get(f"{base}/runs/{run['id']}/jobs")["jobs"]:
                    if job["name"] == "story" and job["status"] != "completed":
                        return True
    except Exception as e:
        print("Could not look for other runs:", repr(e)[:150], file=sys.stderr)
    return False


def main(what):
    if what == "check":
        go, post = "yes", None
        if os.environ.get("EVENT") == "schedule":
            post = slot(datetime.now(timezone.utc))
            go = "yes" if post and not taken(post) and not someone_is_on_it() else "no"
        print(f"go={go}\nslot={name(post) if post and go == 'yes' else ''}")
        return
    want = os.environ.get("SLOT", "")
    if what == "still":
        with open(SLOTS) as f:
            print(f"go={'no' if want and want in json.load(f) else 'yes'}")
    elif what == "wait" and want:
        left = (datetime.strptime(want, "%Y-%m-%d %H:%M").replace(tzinfo=HERE) - datetime.now(timezone.utc)).total_seconds()
        print(f"Holding the video for {max(0, left) / 60:.0f} minutes", flush=True)
        time.sleep(max(0, min(left, 5400)))


if __name__ == "__main__":
    main(sys.argv[1])

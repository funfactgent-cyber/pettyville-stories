"""Uploads straight to YouTube with your own free Google project (Buffer's free plan can't auto-publish there)."""
import json, os, re, urllib.error, urllib.parse, urllib.request

TOKEN = "https://oauth2.googleapis.com/token"
UPLOAD = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"
KEYS = ["YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"]


class YouTubeError(Exception):
    pass


def ready():
    return all(os.environ.get(k) for k in KEYS)


def _send(req, what):
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return r.headers, r.read()
    except urllib.error.HTTPError as e:
        raise YouTubeError(f"{what}: HTTP {e.code} {e.read()[:300].decode(errors='replace')}")
    except OSError as e:
        raise YouTubeError(f"{what}: {e!r}")


def tidy(refresh):
    """Drops anything copied along with the token, such as quotes or the text after it."""
    m = re.search(r"1//[0-9A-Za-z_-]+", refresh)
    return m.group() if m else refresh


def token():
    cid, secret, refresh = (os.environ[k].strip() for k in KEYS)
    refresh = tidy(refresh)
    body = urllib.parse.urlencode({"client_id": cid, "client_secret": secret, "refresh_token": refresh,
                                   "grant_type": "refresh_token"}).encode()
    return json.loads(_send(urllib.request.Request(TOKEN, body), "YouTube sign-in")[1])["access_token"]


def upload(video):
    auth = {"Authorization": "Bearer " + token()}
    with open(video["file"], "rb") as f:
        data = f.read()
    info = {"snippet": {"title": video["title"][:95], "description": video["caption"] + "\n\n" + " ".join(video["tags"]["youtube"]), "categoryId": "24",
                        "tags": [h.lstrip("#") for h in video["tags"]["youtube"]]},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}
    start = urllib.request.Request(UPLOAD, json.dumps(info).encode(), {
        **auth, "Content-Type": "application/json; charset=UTF-8",
        "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(data))})
    where = _send(start, "YouTube upload start")[0]["Location"]
    put = urllib.request.Request(where, data, {**auth, "Content-Type": "video/mp4"}, method="PUT")
    out = json.loads(_send(put, "YouTube upload")[1])
    return out["id"], out.get("status", {}).get("privacyStatus")


def check():
    """Says whether the sign-in works, without ever printing any part of a key."""
    t = os.environ["YT_REFRESH_TOKEN"].strip()
    kind = ("a refresh token, the right kind" if t.startswith("1//") else
            "an authorization code (4/...), the wrong box" if t.startswith("4/") else
            "an access token (ya29...), the wrong box" if t.startswith("ya29") else
            "a client secret, the wrong code" if t.startswith("GOCSPX") else
            "a client ID, the wrong code" if t.endswith("googleusercontent.com") else "not a code this bot recognises")
    try:
        token()
        return "connected"
    except (YouTubeError, KeyError, ValueError) as e:
        return f"NOT CONNECTED. YT_REFRESH_TOKEN looks like {kind}; {len(t)} characters, {len(tidy(t))} after tidying. {' '.join(str(e).split())}"

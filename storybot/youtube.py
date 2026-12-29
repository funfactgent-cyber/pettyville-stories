"""Uploads straight to YouTube with your own free Google project (Buffer's free plan can't auto-publish there)."""
import json, os, urllib.error, urllib.parse, urllib.request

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


def token():
    cid, secret, refresh = (os.environ[k].strip() for k in KEYS)
    body = urllib.parse.urlencode({"client_id": cid, "client_secret": secret, "refresh_token": refresh,
                                   "grant_type": "refresh_token"}).encode()
    return json.loads(_send(urllib.request.Request(TOKEN, body), "YouTube sign-in")[1])["access_token"]


def upload(video, hashtags):
    auth = {"Authorization": "Bearer " + token()}
    with open(video["file"], "rb") as f:
        data = f.read()
    info = {"snippet": {"title": video["title"][:95], "description": video["caption"], "categoryId": "24",
                        "tags": [h.lstrip("#") for h in hashtags]},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}
    start = urllib.request.Request(UPLOAD, json.dumps(info).encode(), {
        **auth, "Content-Type": "application/json; charset=UTF-8",
        "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(data))})
    where = _send(start, "YouTube upload start")[0]["Location"]
    put = urllib.request.Request(where, data, {**auth, "Content-Type": "video/mp4"}, method="PUT")
    out = json.loads(_send(put, "YouTube upload")[1])
    return out["id"], out.get("status", {}).get("privacyStatus")

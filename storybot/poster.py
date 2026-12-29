"""Posts through Buffer, whose free plan covers three channels."""
import json, os, time, urllib.error, urllib.request

API = "https://api.buffer.com"


class PostError(Exception):
    pass


def call(query, variables=None):
    key = os.environ.get("BUFFER_API_KEY")
    if not key:
        raise PostError("BUFFER_API_KEY is missing. Add it as a repository secret (see README).")
    req = urllib.request.Request(API, json.dumps({"query": query, "variables": variables or {}}).encode(),
                                 {"Content-Type": "application/json", "Authorization": f"Bearer {key}",
                                  "User-Agent": "story-bot/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            data = json.load(r)
    except urllib.error.HTTPError as e:
        raise PostError(f"Buffer answered HTTP {e.code}: {e.read()[:300].decode(errors='replace')}")
    except (OSError, ValueError) as e:
        raise PostError(f"Buffer could not be reached: {e!r}")
    if data.get("errors"):
        raise PostError("Buffer said: " + "; ".join(x.get("message", "") for x in data["errors"]))
    return data["data"]


def channels():
    out = []
    for org in call("query { account { organizations { id } } }")["account"]["organizations"]:
        out += call("query($i: ChannelsInput!) { channels(input: $i) { id name service } }",
                    {"i": {"organizationId": org["id"]}})["channels"]
    return out


CREATE = """mutation($input: CreatePostInput!) { createPost(input: $input) {
  __typename ... on PostActionSuccess { post { id } } ... on MutationError { message } } }"""


def request(service, channel_id, video, url):
    title = video["title"][:95]
    meta = {"tiktok": {"tiktok": {"isAiGenerated": True}},
            "instagram": {"instagram": {"type": "reel", "shouldShareToFeed": True, "isAiGenerated": True}},
            "youtube": {"youtube": {"title": title, "type": "short", "categoryId": "24", "privacy": "public",
                                    "madeForKids": False, "isAiGenerated": True}}}[service]
    text = video["caption"] if service == "youtube" else f"{title}\n\n{video['caption']}"
    return {"channelId": channel_id, "text": text, "schedulingType": "automatic", "mode": "shareNow",
            "assets": [{"video": {"url": url}}], "metadata": meta}


def wait_until_live(url, tries=30):
    for _ in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=20) as r:
                if r.status == 200:
                    return
        except OSError:
            pass
        time.sleep(10)
    raise PostError(f"The video never became reachable at {url}")


def post_all(cfg, video, url, posted):
    """posted remembers what went out, so a re-run never posts the same video twice."""
    wait_until_live(url)
    found = {}
    for ch in channels():
        found.setdefault(ch["service"].lower(), ch)
    done, failed = posted.setdefault(video["id"], {}), []
    for service in cfg["platforms"]:
        if service in done:
            continue
        if service not in found:
            failed.append(f"{service}: not connected in Buffer")
            continue
        try:
            r = call(CREATE, {"input": request(service, found[service]["id"], video, url)})["createPost"]
            if r["__typename"] != "PostActionSuccess":
                raise PostError(r.get("message", r["__typename"]))
            done[service] = r["post"]["id"]
            print(f"Sent to {service}")
        except PostError as e:
            failed.append(f"{service}: {e}")
    return failed

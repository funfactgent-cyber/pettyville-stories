"""Five hashtags per post: the app's biggest one, #storytime, a popular one that rotates, and two about the story.
Five is the most TikTok and Instagram allow."""
import random, re

FIRST = {"tiktok": "#fyp", "instagram": "#reels", "youtube": "#shorts"}
ALWAYS = "#storytime"
ROTATE = ["#funny", "#comedy", "#viral", "#relatable", "#drama", "#animation"]
TOPICS = {"boss": ("#badboss", r"boss|manager"), "work": ("#work", r"office|job|meeting|shift"),
          "coworker": ("#coworkers", r"coworker|colleague|breakroom"), "roommate": ("#roommates", r"roommate|flatmate"),
          "neighbor": ("#neighbors", r"neighbou?r|driveway|fence|lawn"), "hoa": ("#hoa", r"hoa|condo"),
          "landlord": ("#landlord", r"landlord|rent|lease|tenant"), "family": ("#family", r"family|cousin|aunt|uncle|parents?"),
          "siblings": ("#siblings", r"sister|brother|sibling"), "in_laws": ("#inlaws", r"mother-in-law|in-laws?"),
          "wedding": ("#wedding", r"wedding|bride|groom"), "friends": ("#friends", r"best friend|friends?|group chat"),
          "relationships": ("#relationships", r"boyfriend|girlfriend|husband|wife|date"), "food": ("#food", r"cook\w*|pastr\w*|bak(e|ing|er)\w*|dinner|lunch|snack"),
          "restaurant": ("#restaurant", r"restaurant|waiter|waitress|chef|menu"), "gym": ("#gym", r"gym|treadmill|workout"),
          "school": ("#school", r"school|teacher|class|college"), "customer_service": ("#customerservice", r"customer|refund|store"),
          "parking": ("#parking", r"park(ed|ing|s)|car|suv"), "travel": ("#travel", r"flight|airport|hotel|vacation")}
SPARE = ["#karma", "#pettyrevenge"]


def topics(story, wanted=()):
    """The writer's own picks first, then whatever the story mentions most."""
    picks = [t for t in wanted if t in TOPICS]
    text = " ".join([story["title"], story["title"], story["premise"]] + [b["text"] for b in story["beats"]]).lower()
    count = {t: len(re.findall(rf"\b(?:{rx})\b", text)) for t, (_, rx) in TOPICS.items()}
    picks += [t for t in sorted(count, key=count.get, reverse=True) if count[t] > 1]
    return list(dict.fromkeys(picks))[:2]


def tags(story, app, seed):
    if story.get("chapter") is not None:                 # the town's secret is a mystery, not a comedy
        return [FIRST[app], ALWAYS, "#mystery", "#scarystories", "#animation"]
    own = [TOPICS[t][0] for t in story.get("topics", [])]
    middle = random.Random(f"{seed}{app}").choice(ROTATE)
    return list(dict.fromkeys([FIRST[app], ALWAYS, middle] + own + SPARE))[:5]

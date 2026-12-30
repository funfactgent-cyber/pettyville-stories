"""The 50 people of Pettyville. Each keeps the same look, voice and personality in every story.
name | voice | pitch | hair | hair colour | skin | outfit | outfit colour | extra | build | height | age | personality"""
import random

ROSTER = """
Dana|af_heart|1.00|bun|auburn|3|sweater|teal|glasses|average|1.00|adult|calm, organised, never forgets a detail
Victor|am_fenrir|0.97|balding|grey|1|suit|navy|mustache|average|1.02|older|pompous, cheap, takes credit for everything
Kyle|am_puck|1.03|spiky|blonde|2|hoodie|orange|none|slim|0.98|adult|cheerful, clueless, means well
Priya|af_bella|1.02|long|black|4|shirt|pink|earrings|average|0.97|adult|quick, competitive, keeps spreadsheets about everything
Marcus|am_michael|0.95|flat_top|black|6|sweater|yellow|none|broad|1.05|adult|warm, patient, terrifying when he finally snaps
Gloria|bf_isabella|0.95|curly|grey|4|dress|purple|pearls|broad|0.94|older|sweet voice, ruthless at board games and gossip
Leo|am_liam|1.02|wavy|brown|2|shirt|green|glasses|slim|1.03|adult|cheapskate with elaborate excuses
Tasha|af_nova|0.98|afro|black|6|hoodie|red|earrings|average|1.00|adult|sarcastic, sees through everyone
Hank|am_onyx|0.94|bald|brown|1|apron|red|beard|broad|1.04|older|grill obsessed, believes he owns the street
Mei|af_sky|1.04|bob|black|2|sweater|pink|none|slim|0.93|adult|quiet, polite, plans three moves ahead
Omar|bm_daniel|1.00|short|black|4|suit|grey|beard|average|1.02|adult|charming, late to everything
Brenda|af_kore|0.96|bob|blonde|1|shirt|orange|sunglasses|average|0.97|adult|asks for the manager, reads every rule out loud
Diego|am_eric|1.02|slick|black|3|shirt|blue|goatee|average|1.00|adult|smooth talker who borrows things and forgets
Fatima|af_river|1.00|headscarf|teal|3|dress|navy|none|average|0.96|adult|brilliant, dry humour, zero patience for nonsense
Walter|bm_george|0.94|balding|white|2|sweater|green|glasses|slim|0.96|older|retired, bored, watches everything from his window
Zoe|af_jessica|1.05|pigtails|pink|1|hoodie|purple|freckles|slim|0.95|adult|chaotic, fearless, surprisingly good with tools
Andre|am_echo|0.97|locs|black|5|shirt|yellow|none|average|1.03|adult|laid back until someone touches his food
Linda|bf_emma|0.97|short|auburn|2|shirt|teal|pearls|broad|0.95|older|passive aggressive, writes notes
Raj|bm_fable|1.02|curly|black|4|hoodie|green|headphones|slim|0.99|adult|tech genius, solves problems far too thoroughly
Carmen|af_aoede|0.98|long|darkbrown|3|dress|red|earrings|average|1.00|adult|dramatic, generous, holds grudges for decades
Gus|am_adam|0.93|short|grey|1|apron|blue|mustache|broad|0.97|older|grumpy handyman, secretly soft
Nia|af_alloy|1.03|braids|black|5|sweater|orange|none|average|0.96|adult|rule follower who loves a loophole
Trent|am_eric|0.95|slick|brown|2|shirt|navy|sunglasses|broad|1.05|adult|brags about his car, his watch and his gym
Yuki|af_sky|0.98|ponytail|black|2|shirt|grey|none|slim|0.95|adult|perfectionist, colour codes the fridge
Earl|am_onyx|1.02|bald|grey|6|sweater|navy|glasses|average|0.99|older|wise, slow talking, always wins in the end
Chloe|af_jessica|0.98|wavy|blonde|1|dress|pink|headphones|slim|1.00|adult|films everything, wants to be famous
Mateo|am_puck|0.96|curly|darkbrown|3|hoodie|teal|none|average|0.98|adult|optimist who says yes to too much
Beatrice|bf_alice|0.93|bun|white|1|dress|grey|pearls|slim|0.93|older|elegant, posh, extremely petty
Jamal|am_michael|1.04|mohawk|black|5|hoodie|purple|earrings|slim|1.02|adult|creative, funny, unstoppable once inspired
Ingrid|bf_lily|0.99|braids|blonde|1|sweater|blue|none|broad|1.04|adult|blunt, strong, very literal
Sanjay|bm_lewis|0.98|short|grey|4|shirt|orange|mustache|average|0.96|older|proud dad jokes, competitive gardener
Ruby|af_bella|1.06|spiky|red|1|apron|teal|freckles|average|0.94|adult|fiery baker, zero filter
Kofi|bm_daniel|0.95|flat_top|black|6|suit|teal|bowtie|slim|1.04|adult|formal, polite, devastating comebacks
Helen|af_sarah|0.95|short|white|2|sweater|red|hearing_aid|average|0.94|older|pretends not to hear, hears everything
Dmitri|am_fenrir|0.92|bald|black|2|hoodie|grey|beard|broad|1.06|adult|looks scary, adores his tiny dog
Aaliyah|af_nova|1.04|headscarf|pink|5|shirt|purple|glasses|slim|0.97|adult|law student, reads the fine print for fun
Todd|am_liam|0.95|short|blonde|1|shirt|teal|none|average|1.00|adult|replies all, schedules meetings about meetings
Rosa|af_aoede|0.93|bun|grey|4|apron|yellow|earrings|broad|0.92|older|feeds everyone, forgives no one
Felix|am_echo|1.05|mohawk|teal|2|shirt|red|headphones|slim|0.97|adult|loud musician with thin walls
Simone|af_kore|1.02|afro|darkbrown|5|suit|pink|none|average|1.03|adult|boss energy, always composed
Barry|am_adam|1.00|balding|brown|2|shirt|yellow|glasses|broad|0.98|adult|obsessed with coupons and technicalities
Lily|bf_lily|1.06|pigtails|black|3|dress|green|freckles|slim|0.95|adult|sweet, polite, criminal mastermind
Hector|am_onyx|0.97|slick|grey|3|suit|red|mustache|average|0.99|older|landlord, never fixes anything
Olive|af_river|1.05|bob|teal|2|hoodie|yellow|glasses|average|0.95|adult|shy, observant, keeps receipts
Clarence|bm_george|1.02|short|white|5|suit|purple|bowtie|slim|1.01|older|old fashioned gentleman, expert prankster
Vanessa|af_sarah|1.03|long|red|2|suit|orange|sunglasses|slim|1.02|adult|influencer attitude, returns worn clothes
Tariq|bm_fable|0.96|curly|black|4|sweater|grey|goatee|average|1.01|adult|teacher, has heard every excuse
Peggy|bf_isabella|1.03|curly|pink|1|dress|teal|sunglasses|average|0.93|older|wild retiree, rides a scooter indoors
Bruno|am_michael|0.90|locs|darkbrown|4|apron|green|beanie|broad|1.03|adult|gentle cook, sacred about leftovers
Wendy|af_alloy|0.95|ponytail|brown|3|shirt|blue|hearing_aid|average|1.00|adult|fair, friendly, never loses an argument
""".strip()
KEYS = ["name", "voice", "pitch", "hair", "hair_color", "skin", "outfit", "outfit_color", "accessory",
        "build", "height", "age", "trait"]
PEOPLE = {}
for _row in ROSTER.splitlines():
    _p = dict(zip(KEYS, _row.split("|")))
    _p["pitch"], _p["height"] = float(_p["pitch"]), float(_p["height"])
    PEOPLE[_p["name"]] = _p


def draw_names(history, n=6, rng=None, star=None):
    """Random people with different voices, leaving out whoever was in the latest stories."""
    rng = rng or random.SystemRandom()
    recent = [x for h in history[-8:] for x in h.get("cast", [])]
    names = [x for x in PEOPLE if x not in recent]
    rng.shuffle(names)
    if star:
        names = [star] + [x for x in names if x != star]
    out, voices, colours = [], set(), set()
    for x in names:
        if PEOPLE[x]["voice"] not in voices and PEOPLE[x]["outfit_color"] not in colours:
            out.append(x)
            voices.add(PEOPLE[x]["voice"])
            colours.add(PEOPLE[x]["outfit_color"])       # nobody turns up in the same outfit
        if len(out) == n:
            break
    return out

"""The fixed menu the writer picks from. Anything outside it is replaced by a safe default."""
SCENES = ["office", "kitchen", "living_room", "restaurant", "wedding", "street",
          "classroom", "store", "bedroom", "backyard", "hallway"]
LORE_SCENES = SCENES + ["archive", "court", "lake", "clocktower"]        # only the town's own episodes use these
TIMES = ["day", "evening", "night"]
EMOTIONS = ["neutral", "happy", "smug", "angry", "shocked", "sad", "nervous", "laughing", "suspicious"]
HAIR = ["short", "long", "bun", "curly", "ponytail", "bob", "spiky", "slick", "balding", "bald",
        "afro", "braids", "mohawk", "pigtails", "wavy", "flat_top", "locs", "headscarf"]
HAIR_COLORS = {"black": "#2A2230", "brown": "#6B3F2A", "auburn": "#A6452B", "blonde": "#EDBE5A",
               "grey": "#A9A7B4", "white": "#EFEBE6", "teal": "#1F9C95", "pink": "#E8719E",
               "red": "#D4502E", "darkbrown": "#432A24"}
SKINS = {"1": "#FFD9BF", "2": "#F2BC94", "3": "#D99A6C", "4": "#B5764A", "5": "#8A5434", "6": "#623A27"}
OUTFITS = ["shirt", "suit", "hoodie", "dress", "apron", "sweater"]
OUTFIT_COLORS = {"red": "#E5484D", "orange": "#F58A3C", "yellow": "#F7C843", "green": "#3FA66B",
                 "teal": "#22A3A6", "blue": "#3E7BDB", "purple": "#8A5BD1", "pink": "#EE7FA8",
                 "navy": "#34426F", "grey": "#7F8596"}
ACCESSORIES = ["none", "glasses", "mustache", "beard", "pearls", "earrings", "cap", "sunglasses", "freckles",
               "headphones", "bowtie", "beanie", "goatee", "hearing_aid", "officer"]
VOICES = {"warm_woman": "af_heart", "bright_woman": "af_bella", "calm_woman": "af_sarah",
          "british_woman": "bf_emma", "young_man": "am_puck", "steady_man": "am_michael",
          "gruff_man": "am_fenrir", "older_man": "bm_george", "british_man": "bm_lewis"}
VOICES.update({v: v for v in """af_heart af_bella af_sarah af_alloy af_aoede af_jessica af_kore af_nova af_river
af_sky bf_emma bf_alice bf_isabella bf_lily am_michael am_fenrir am_puck am_adam am_echo am_eric am_liam am_onyx
bm_daniel bm_fable bm_george bm_lewis""".split()})
INSERTS = ["phone", "note"]
MOODS = ["sneaky", "bouncy", "tense"]

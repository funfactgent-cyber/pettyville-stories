"""The 20 voices of Pettyville. Every video draws its own random set. A plus sign means a blend of two free Kokoro voices."""
import random
import numpy as np
from .cast import PEOPLE

# nickname: (voice or blend, m or f, how high it is in Hz)
POOL = {
    'Milo': ('zm_yunxia+am_echo', 'm', 209),
    'Frank': ('am_santa', 'm', 147),
    'Vic': ('hm_psi', 'm', 132),
    'Theo': ('zm_yunxi+hm_omega', 'm', 155),
    'Jax': ('zm_yunjian+am_liam', 'm', 127),
    'Leon': ('em_alex', 'm', 133),
    'Winston': ('zm_yunyang+bm_lewis', 'm', 116),
    'Bruno': ('jm_kumo+hm_omega', 'm', 110),
    'Duke': ('im_nicola+am_michael', 'm', 94),
    'Omar': ('hm_psi+am_eric', 'm', 144),
    'Luna': ('zf_xiaoyi', 'f', 293),
    'Ivy': ('jf_nezumi', 'f', 240),
    'Coco': ('zf_xiaoxiao+hf_alpha', 'f', 226),
    'Stella': ('hf_beta', 'f', 180),
    'Maya': ('pf_dora+if_sara', 'f', 197),
    'Roxy': ('zf_xiaobei', 'f', 235),
    'Pearl': ('zf_xiaoni+af_river', 'f', 202),
    'Zoe': ('af_nicole+hf_alpha', 'f', 167),
    'Nina': ('jf_alpha+af_heart', 'f', 235),
    'Willa': ('ff_siwis+af_river', 'f', 186),
}


def draw(cast, seed, tired=()):
    """Gives each neighbour a random voice for this video. Dottie, the judge and Pip's story keep their own."""
    rng, taken = random.Random(f"voices{seed}"), set()
    for c in cast:
        who = PEOPLE.get(c["name"])
        if not who:
            continue
        g = who["voice"][1]
        fits = [n for n, (_, s, hz) in POOL.items() if s == g and n not in taken
                and not (who["age"] == "older" and hz > (160 if g == "m" else 238))]        # no teenage voice on a grandparent
        fresh = [n for n in fits if n not in tired] or fits                                  # not one from the last two videos
        c["voice"], c["pitch"] = rng.choice(fresh), 1.0
        taken.add(c["voice"])
    return cast


def style(kokoro, name):
    """The voice itself, ready for Kokoro."""
    a, _, b = POOL[name][0].partition("+")
    return (.55 * kokoro.get_voice_style(a) + .45 * kokoro.get_voice_style(b)).astype(np.float32) if b else kokoro.get_voice_style(a)

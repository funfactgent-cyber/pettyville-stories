"""Narration (Kokoro, runs offline), original generated music and sound effects."""
import os, re, urllib.request, wave
import numpy as np
from . import voices
from .options import VOICES

SR = 24000
MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
FILES = ["kokoro-v1.0.int8.onnx", "voices-v1.0.bin"]


def load_voice(folder="models"):
    os.makedirs(folder, exist_ok=True)
    for f in FILES:
        path = os.path.join(folder, f)
        if not os.path.exists(path):
            print(f"Downloading voice file {f} (first run only)")
            urllib.request.urlretrieve(MODEL_URL + f, path + ".part")
            os.replace(path + ".part", path)
    from kokoro_onnx import Kokoro
    return Kokoro(*[os.path.join(folder, f) for f in FILES])


def trim(a, floor=.012):
    loud = np.where(np.abs(a) > floor)[0]
    return a[max(0, loud[0] - 400):loud[-1] + 1200] if len(loud) else a


def word_times(text, start, dur):
    """Spread words over the clip by length, with room for punctuation pauses."""
    words = text.split()
    w = [len(re.sub(r"\W", "", x)) + 2.2 for x in words]
    gap = [6 if re.search(r"[.!?]\W*$", x) else 3 if re.search(r"[,;:]$", x) else 0 for x in words]
    gap[-1] = 0
    unit, t, out = dur / (sum(w) + sum(gap)), start, []
    for x, a, g in zip(words, w, gap):
        out.append((x, t, t + a * unit))
        t += (a + g) * unit
    return out


def narrate(story, cfg):
    """Returns the speech track and the beats with start, end and word timings added."""
    kokoro = load_voice()
    voice = {c["id"]: voices.style(kokoro, c["voice"]) if c["voice"] in voices.POOL else VOICES[c["voice"]] for c in story["cast"]}
    voice["narrator"] = voice["me"]
    pitch = {c["id"]: c.get("pitch", 1.0) for c in story["cast"]}
    pitch["narrator"] = pitch["me"]
    parts, t, beats = [], 0.0, []
    for i, b in enumerate(story["beats"]):
        v, p = voice[b["speaker"]], pitch[b["speaker"]]
        a, sr = kokoro.create(b["text"], voice=v, speed=cfg["voice_speed"] / p,
                              lang="en-gb" if isinstance(v, str) and v[0] == "b" else "en-us")
        assert sr == SR
        a = trim(np.asarray(a, np.float32))
        if p != 1:                                                         # people who share a voice still sound different
            a = np.interp(np.arange(0, len(a) - 1, p), np.arange(len(a)), a).astype(np.float32)
        a *= .12 / (np.sqrt(np.mean(a[np.abs(a) > .01] ** 2)) + 1e-6)     # same loudness for everyone
        nxt = story["beats"][i + 1] if i + 1 < len(story["beats"]) else None
        pause = b["hold"] if b.get("hold") else .6 if nxt and nxt.get("court") else 2.4 if b.get("outro") else 1.9 if nxt is None or nxt.get("outro") else .34 if nxt["scene"] != b["scene"] or nxt["impact"] else .17
        if b["insert"]:
            pause += .35                                                   # time to read it
        dur = len(a) / SR
        beats.append({**b, "start": t, "speech_end": t + dur, "end": t + dur + pause,
                      "words": word_times(b["text"], t, dur)})
        parts += [a, np.zeros(int(pause * SR), np.float32)]
        t += (len(a) + int(pause * SR)) / SR
    return np.concatenate(parts), beats


def _pluck(freq, dur, bright=.5):
    t = np.arange(int(dur * SR)) / SR
    y = sum(np.sin(2 * np.pi * freq * k * t) * bright ** (k - 1) * np.exp(-t * (4 + 2.5 * k)) for k in range(1, 5))
    return (y * np.minimum(1, t * 300)).astype(np.float32)


def _add(track, at, clip, vol=1.0):
    i = int(at * SR)
    n = min(len(clip), len(track) - i)
    if i >= 0 and n > 0:
        track[i:i + n] += clip[:n] * vol


MOOD = {"sneaky": (104, [[45, 48, 52], [43, 47, 50], [41, 45, 48], [40, 44, 47]]),
        "bouncy": (118, [[48, 52, 55], [45, 48, 52], [41, 45, 48], [43, 47, 50]]),
        "tense": (92, [[45, 48, 52], [45, 48, 53], [44, 47, 52], [45, 48, 52]])}


def music(samples, mood, seed):
    bpm, chords = MOOD[mood]
    rng, step = np.random.default_rng(seed), 30 / bpm
    shift = int(rng.integers(-3, 4))
    hz = lambda n: 440 * 2 ** ((n + shift - 69) / 12)
    pattern = rng.permutation([0, 1, 2, 1, 0, 2, 1, 2])
    seconds = samples / SR
    track = np.zeros(samples, np.float32)          # exactly as long as the voice, to the sample
    noise = rng.standard_normal(1400).astype(np.float32) * np.exp(-np.arange(1400) / 180)
    for k in range(int(seconds / step)):
        c, s = chords[(k // 8) % 4], k % 8
        if s in (0, 5) or (mood == "bouncy" and s == 3):
            _add(track, k * step, _pluck(hz(c[0] - 12), .6, .35), .9)
        if not (s == 7 and k % 16 > 8):
            _add(track, k * step, _pluck(hz(c[pattern[s]] + 12), .35), .42)
        if s in (2, 6):
            _add(track, k * step, noise.astype(np.float32), .10)
    return track / (np.abs(track).max() + 1e-6)


def _whoosh():
    n = int(.28 * SR)
    x = np.random.default_rng(1).standard_normal(n)
    x = np.convolve(x, np.ones(9) / 9, "same")
    return (x * np.sin(np.linspace(0, np.pi, n)) ** 2).astype(np.float32)


def _hit():
    t = np.arange(int(.9 * SR)) / SR
    return (np.sin(2 * np.pi * (48 * t + 14 * (1 - np.exp(-t * 18)))) * np.exp(-t * 5)).astype(np.float32)


def _ding():
    return _pluck(1318, .5, .3) + np.pad(_pluck(1760, .4, .3), (int(.1 * SR), 0))[:int(.5 * SR)]


def _gavel():
    t = np.arange(int(.22 * SR)) / SR
    k = (np.sin(2 * np.pi * 310 * t) + .6 * np.sin(2 * np.pi * 790 * t)) * np.exp(-t * 38) + np.random.default_rng(3).standard_normal(len(t)) * np.exp(-t * 160) * .5
    out = np.zeros(int(.7 * SR)); out[:len(k)] += k; out[int(.24 * SR):int(.24 * SR) + len(k)] += k
    return out.astype(np.float32)


def _dread(sec, tick=False):
    """A low, slow hum for the monsters, with the clock ticking under it."""
    t = np.arange(int(sec * SR)) / SR
    y = (np.sin(2 * np.pi * 55 * t) + np.sin(2 * np.pi * 58.3 * t) + .5 * np.sin(2 * np.pi * 82.4 * t)) * .33 * np.minimum(1, np.minimum(t / .5, (sec - t) / .4))
    n = int(.03 * SR); click = np.random.default_rng(5).standard_normal(n) * np.exp(-np.arange(n) / 90)
    for k in range(int(sec * 2)) if tick else ():
        i = int(k * .5 * SR); y[i:i + n] += click[:len(y[i:i + n])] * .5
    return y.astype(np.float32)


def mix(speech, beats, mood, volume, seed, path):
    n = len(speech)
    bed = music(n, mood, seed)
    ramp = int(1.2 * SR)
    bed[-ramp:] *= np.linspace(1, 0, ramp)
    fx, last = np.zeros(n, np.float32), None
    for b in beats:
        if last and b["scene"] != last:
            _add(fx, b["start"] - .1, _whoosh(), .22)
        if b.get("court"):
            _add(fx, b["start"] - .5, _gavel(), .4)
        if b.get("monster"):
            _add(fx, b["start"], _dread(b["end"] - b["start"], b["monster"] in ("tock", "all")), .26)
        if b["impact"]:
            _add(fx, b["start"], _hit(), .5)
        if b["insert"] and b["insert"]["kind"] == "phone":
            for k in range(len(b["insert"]["lines"])):
                _add(fx, b["start"] + .15 + .45 * k, _ding(), .13)
        last = b["scene"]
    out = np.clip(speech + bed * volume * .5 + fx, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())


def loudness(speech, fps, frames):
    """0..1 per video frame, used to open mouths."""
    hop = SR // fps
    x = np.pad(speech, (0, max(0, frames * hop - len(speech))))[:frames * hop].reshape(frames, hop)
    return np.clip(np.sqrt((x ** 2).mean(1)) / .16, 0, 1)

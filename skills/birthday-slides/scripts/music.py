"""The music, made from nothing but maths: short arrangements of public-domain tunes, a sing-along with exact word times, and small sound effects.
No samples and no recordings, so there is nothing to license. Tunes are written in C major or A minor as note:beats. Needs numpy and ffmpeg."""
import json, re, subprocess, sys
try: import numpy as np
except ImportError: np = None
SR = 44100; NOTE = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11); FX = ["title", "award", "shutter", "womp", "blow"]
CH = {"C": (0, 4, 7), "F": (5, 9, 12), "G": (7, 11, 14), "G7": (7, 11, 17), "Am": (9, 12, 16), "Dm": (2, 5, 9), "Em": (4, 7, 11), "E": (4, 8, 11), "D7": (2, 6, 12)}
def midi(n): a = re.match(r"([A-G])(#?)(\d)", n); return NOTE[a[1]] + (a[2] == "#") + 12 * (int(a[3]) + 1)
def notes(txt, t=0):
    for x in txt.split():
        n, d = x.split(":"); d = float(d)
        if n != "-": yield t, midi(n), d
        t += d


class Mix:
    def __init__(s, L): s.x = np.zeros((int((L + 3) * SR), 2), np.float32); s.L = L
    def put(s, t, w, v, pan=0):
        i = int(max(0, t) * SR); w = w[: len(s.x) - i]; s.x[i:i + len(w), 0] += w * v * (1 - max(0, pan)); s.x[i:i + len(w), 1] += w * v * (1 + min(0, pan))
    def play(s, voice, t, m, d, v, pan=0): s.put(t, VOICE[voice](440 * 2 ** ((m - 69) / 12), d), v, pan)
    def save(s, f, peak=.8, rate="112k"):
        """A little room, an even level, a fade at the end."""
        n = int(1.1 * SR); ir = np.random.default_rng(5).standard_normal((n, 2)) * np.exp(-np.arange(n) / SR * 5)[:, None]; ir = (ir + np.roll(ir, 1, 0) + np.roll(ir, 2, 0)); ir /= np.sqrt((ir ** 2).sum(0)); N = len(s.x) + n; N = 1 << (N - 1).bit_length()
        wet = np.fft.irfft(np.fft.rfft(s.x, N, 0) * np.fft.rfft(ir, N, 0), N, 0)[:len(s.x)]; x = (s.x + .3 * wet)[: int((s.L + 1.5) * SR)]; x = np.tanh(x / max(1e-9, np.percentile(np.abs(x), 98)) * .55); x *= peak / np.abs(x).max(); k = min(len(x), SR); x[-k:] *= np.linspace(1, 0, k)[:, None]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-b:a", rate, str(f)], input=x.astype("<f4").tobytes(), check=True); assert np.sqrt((x ** 2).mean()) > .01, f"{f} came out silent"


def tone(f, d, parts, fall, attack=.004, release=.08):
    n = int((d + release) * SR); t = np.arange(n) / SR; w = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * fall * (1 + .5 * (k - 1))) for k, a in parts if f * k < 15000); e = np.minimum(1, t / attack); r = int(release * SR); e[-r:] *= np.linspace(1, 0, r); return (w * e).astype(np.float32)
VOICE = dict(
    bell=lambda f, d: tone(f, max(d, 1), ((1, 1), (2, .5), (3, .12), (5.4, .1)), 2.6, release=.3), pluck=lambda f, d: tone(f, d, ((1, 1), (2, .5), (3, .3), (4, .16), (5, .1)), 4.5),
    piano=lambda f, d: tone(f, d, ((1, 1), (2, .42), (3, .22), (4, .1), (6, .04)), 2.4, release=.15), pad=lambda f, d: tone(f, d, ((1, 1), (1.004, .7), (2, .3), (3, .1)), .15, .16, .25), flute=lambda f, d: tone(f, d, ((1, 1), (2, .18), (3, .06)), .3, .04, .09), bass=lambda f, d: tone(f, d, ((1, 1), (2, .45), (3, .12)), 2, .008))
def noise(d, fall, soft=1): x = np.random.default_rng(3).standard_normal(int(d * SR)); x = x - np.roll(x, 1) if soft == 1 else np.convolve(x, np.ones(soft) / soft, "same"); return (x * np.exp(-np.arange(len(x)) / SR * fall)).astype(np.float32)
def kick(): t = np.arange(int(.25 * SR)) / SR; return (np.sin(2 * np.pi * (52 * t + 5 * (1 - np.exp(-t * 32)))) * np.exp(-t * 14)).astype(np.float32)


def chord(m, style, t, ch, b, n, tr):
    r = [x + 48 + tr for x in CH[ch]]; low = r[0] - 12 if r[0] > 50 else r[0]; bar = n * b
    if style in ("soft", "waltz"): [m.play("pad", t, x + 12, bar * .93, .07) for x in r]
    if style == "soft":
        for k, i in enumerate([0, 2, 1, 2] * n):
            if k < 2 * n: m.play("piano", t + k * b / 2, r[i] + 12 * (i > 0), min(.9, bar - k * b / 2), .17, (k - n) * .08)
        m.play("bass", t, low, bar * .9, .24)
    if style == "waltz":
        m.play("bass", t, low, b * 1.4, .4)
        for q in range(1, n): [m.play("pluck", t + q * b, x + 12, b * .5, .13, .3 * (-1) ** q) for x in r]; m.put(t + q * b, noise(.05, 90), .035)
    if style == "band":
        for q in range(n):
            u = t + q * b; m.play("bass", u, low + (7 if q % 2 else 0), b * .8, .4); m.put(u, kick() if q % 2 == 0 else noise(.13, 34, 3), .4 if q % 2 == 0 else .2); m.put(u + b / 2, noise(.05, 90), .05); [m.play("pluck", u + b / 2, x + 12, b * .3, .14, -.3) for x in r]


JB = "E5:1 E5:1 E5:2 E5:1 E5:1 E5:2 E5:1 G5:1 C5:1.5 D5:.5 E5:4 F5:1 F5:1 F5:1.5 F5:.5 F5:1 E5:1 E5:1 E5:.5 E5:.5 "; ODE = "E5:1 E5:1 F5:1 G5:1 G5:1 F5:1 E5:1 D5:1 C5:1 C5:1 D5:1 E5:1 "; D1 = "G5:1.5 F5:.5 E5:1 D5:1 C5:1 D5:1 E5:1 C5:1 "; SN = "G4:1.5 A4:.5 G4:1 E4:3 "; SM = "A4:2 A4:1 C5:1.5 B4:.5 A4:1 "; TW = "G5:1 G5:1 F5:1 F5:1 E5:1 E5:1 D5:2 "; T0 = "C5:1 C5:1 G5:1 G5:1 A5:1 A5:1 G5:2 F5:1 F5:1 E5:1 E5:1 D5:1 D5:1 C5:2 "
# name: mood, style, seconds a beat, beats a bar, transpose, beats before bar 1, lead voices, chords (one a bar), tune
TUNES = {
    "jingle": ("jolly", "band", .42, 4, 0, 0, "bell pluck", "C C C C F C D7 G C C C C F C G C", JB + "E5:1 D5:1 D5:1 E5:1 D5:2 G5:2 " + JB + "G5:1 G5:1 F5:1 D5:1 C5:4"),
    "deck": ("jolly", "band", .4, 2, 0, 0, "flute bell", "C C C C G7 C G C C C C C G7 C G C G7 G7 C G C D7 D7 G C C C C F C G C", D1 + "D5:.5 E5:.5 F5:.5 D5:.5 E5:1.5 D5:.5 C5:1 B4:1 C5:2 " + D1 + "D5:.5 E5:.5 F5:.5 D5:.5 E5:1.5 D5:.5 C5:1 B4:1 C5:2 D5:1.5 E5:.5 F5:1 D5:1 E5:1.5 F5:.5 G5:1 D5:1 E5:.5 F#5:.5 G5:1 A5:.5 B5:.5 C6:1 B5:1 A5:1 G5:2 " + D1 + "A5:.5 A5:.5 A5:.5 A5:.5 G5:1.5 F5:.5 E5:1 D5:1 C5:2"),
    "wish": ("jolly", "waltz", .45, 3, 0, 1, "bell pluck", "C F D7 G E Am G7 C", "G4:1 C5:1 C5:.5 D5:.5 C5:.5 B4:.5 A4:1 A4:1 A4:1 D5:1 D5:.5 E5:.5 D5:.5 C5:.5 B4:1 G4:1 G4:1 E5:1 E5:.5 F5:.5 E5:.5 D5:.5 C5:1 A4:1 G4:.5 G4:.5 A4:1 D5:1 B4:1 C5:2"),
    "silent": ("soft", "soft", .5, 3, 0, 0, "bell", "C C C C G G C C F F C C F F C C G G C C C G C C", SN + SN + "D5:2 D5:1 B4:3 C5:2 C5:1 G4:3 " + SM + SN + SM + SN + "D5:2 D5:1 F5:1.5 D5:.5 B4:1 C5:3 E5:3 C5:1 G4:1 E4:1 G4:1.5 F4:.5 D4:1 C4:6"),
    "manger": ("soft", "soft", .54, 3, 0, 1, "piano bell", "C C F C G G C C C C F C G C G7 C", "G5:1 G5:1.5 F5:.5 E5:1 E5:1.5 D5:.5 C5:1 C5:1 B4:1 A4:1 G4:2 G4:1 G4:1.5 A4:.5 G4:1 G4:1 D5:1 B4:1 A4:1 G4:1 C5:1 E5:2 G5:1 G5:1.5 F5:.5 E5:1 E5:1.5 D5:.5 C5:1 C5:1 B4:1 A4:1 G4:2 G4:1 F5:1.5 E5:.5 D5:1 E5:1 D5:1 C5:1 D5:1 A4:1 B4:1 C5:3"),
    "fellow": ("jolly", "waltz", .3, 3, 5, 1, "flute pluck", "C C F C G G C C C C F F G G C C", "E5:1 E5:2 E5:1 E5:1 D5:1 E5:1 F5:3 E5:2 E5:1 D5:2 D5:1 D5:1 C5:1 D5:1 E5:3 C5:2 E5:1 E5:2 E5:1 E5:1 D5:1 E5:1 F5:3 A5:2 A5:1 G5:1 G5:1 G5:1 F5:2 D5:1 C5:6"),
    "saints": ("jolly", "band", .38, 4, 5, 3, "pluck flute", "C C C C C C G G C C F F C G C C", "C4:1 E4:1 F4:1 G4:5 C4:1 E4:1 F4:1 G4:5 C4:1 E4:1 F4:1 G4:2 E4:2 C4:2 E4:2 D4:5 E4:1 E4:1 D4:1 C4:3 C4:1 E4:2 G4:1 G4:1 F4:6 E4:1 F4:1 G4:2 E4:2 C4:2 D4:2 C4:5"),
    "ode": ("jolly", "band", .42, 4, 2, 0, "bell flute", "C G C G C G C C", ODE + "E5:1.5 D5:.5 D5:2 " + ODE + "D5:1.5 C5:.5 C5:2"),
    "twinkle": ("jolly", "waltz", .4, 2, 0, 0, "bell", "C C F C F C G C C F C G C F C G C C F C F C G C", T0 + TW + TW + T0),
    "lullaby": ("soft", "soft", .56, 3, 0, 1, "bell piano", "C C C C G G G C", "E4:.5 E4:.5 G4:2 E4:.5 E4:.5 G4:2 E4:.5 G4:.5 C5:1 B4:1.5 A4:.5 A4:1 G4:1 D4:.5 E4:.5 F4:1 D4:1 D4:.5 E4:.5 F4:2 D4:.5 F4:.5 B4:.5 A4:.5 G4:1 B4:1 C5:2"),
    "sleeves": ("soft", "waltz", .4, 3, 0, 1, "pluck flute", "Am C G Em Am F E E Am C G Em F E Am Am", "A4:1 C5:2 D5:1 E5:1.5 F5:.5 E5:1 D5:2 B4:1 G4:1.5 A4:.5 B4:1 C5:2 A4:1 A4:1.5 G#4:.5 A4:1 B4:2 G#4:1 E4:2 A4:1 C5:2 D5:1 E5:1.5 F5:.5 E5:1 D5:2 B4:1 G4:1.5 A4:.5 B4:1 C5:1.5 B4:.5 A4:1 G#4:1.5 F#4:.5 G#4:1 A4:6"),
}
SONG = [[("G4", .75, "Hap"), ("G4", .25, "py "), ("A4", 1, "birth"), ("G4", 1, "day "), ("C5", 1, "to "), ("B4", 2, "you,")], [("G4", .75, "Hap"), ("G4", .25, "py "), ("A4", 1, "birth"), ("G4", 1, "day "), ("D5", 1, "to "), ("C5", 2, "you,")], [("G4", .75, "Hap"), ("G4", .25, "py "), ("G5", 1, "birth"), ("E5", 1, "day "), ("C5", 1, "dear "), ("B4", 1, "{}!"), ("A4", 1, "")], [("F5", .75, "Hap"), ("F5", .25, "py "), ("E5", 1, "birth"), ("C5", 1, "day "), ("D5", 1, "to "), ("C5", 3, "you!")]]
BEAT, LEAD = .66, 3.4  # seconds a beat; when the first word is sung


def words(name):
    """[[(time, word), ...] for each line], and when the song is over. The slide and the recording both use these numbers, so they cannot drift."""
    t, out = LEAD, []
    for L in SONG:
        out.append([])
        for _, d, w in L:
            if w: out[-1].append((t, w.format(name)))
            t += d * BEAT
    return out, round(t + .3, 2)


def ready():
    if np is None: sys.exit("Music needs numpy: pip install numpy (or build with --no-music)")
def song(A):
    ready(); m = Mix(words("")[1]); t = LEAD; bar = 3 * BEAT
    for i, c in enumerate("C C G G C C F C C".split()): chord(m, "waltz", LEAD + BEAT + (i - 1) * bar, c, BEAT, 3, 0)
    for i in range(3): m.play("bell", LEAD - (3 - i) * BEAT, 67 + 12, .5, .2)
    for L in SONG:
        for n, d, _ in L: m.play("piano", t, midi(n), d * BEAT * .95, .5); m.play("bell", t, midi(n) + 12, d * BEAT * .9, .22, .2); t += d * BEAT
    m.save(A / "song.mp3", rate="160k")


def render(names, A):
    ready(); info = {}
    for k in names:
        mood, style, b, n, tr, pick, lead, chords, tune = TUNES[k]; C = chords.split(); one = (n * len(C)) * b; reps = 2 if one < 17 else 1; L = pick * b + one * reps; info[k] = [round(L, 2), mood]; f = A / f"m_{k}.mp3"
        if f.exists(): continue
        m = Mix(L); total = sum(float(x.split(":")[1]) for x in tune.split()); assert total <= pick + n * len(C) + .01, (k, total, pick + n * len(C))
        for r in range(reps):
            t0 = pick * b + r * one; [chord(m, style, t0 + i * n * b, c, b, n, tr) for i, c in enumerate(C)]
            up = 12 if max(x for _, x, _ in notes(tune)) + tr <= 77 else 0
            for t, x, d in notes(tune): [m.play(v, t0 + (t - pick) * b, x + tr + (up if i or r else 0), d * b * .94, .5 / (1 + i), .15 * (-1) ** i) for i, v in enumerate(lead.split())]
        m.save(f, .6 if mood == "soft" else .72)
    return info


def own(files, A):
    """Music files the person has the right to use. Trimmed to 45 s each, so the show keeps changing tune."""
    info = {}
    for i, (f, mood) in enumerate(files):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-t", "46.5", "-vn", "-map_metadata", "-1", "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "44100", "-b:a", "128k", str(A / f"m_own{i}.mp3")], check=True, stdin=subprocess.DEVNULL)
        d = float(json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_format", "-of", "json", str(A / f"m_own{i}.mp3")], capture_output=True, text=True, check=True).stdout)["format"]["duration"]); info[f"own{i}"] = [round(d - 1.5, 2), mood]
    return info


def effects(A):
    ready()
    def fx(n, L, go):
        if not (A / f"fx_{n}.mp3").exists(): m = Mix(L); go(m); m.save(A / f"fx_{n}.mp3")
    fx("title", 1.6, lambda m: [m.play("bell", i * .09, x, 1.2, .3, (-1) ** i * .4) for i, x in enumerate((72, 76, 79, 84, 88))]); fx("award", 1.6, lambda m: [m.play("pluck", t, x + 12 * o, d, .3) for t, d in ((0, .14), (.16, .14), (.32, .9)) for x in ((60, 64, 67) if t < .3 else (65, 69, 72)) for o in (0, 1)])
    fx("shutter", .3, lambda m: [m.put(t, noise(.05, 80), .6) for t in (0, .11)]); fx("womp", 1.6, lambda m: [m.play("pad", i * .3, x, .3 if i < 3 else .9, .5) for i, x in enumerate((58, 57, 56, 55))]); fx("blow", .9, lambda m: m.put(0, noise(.8, 5, 9), .9))

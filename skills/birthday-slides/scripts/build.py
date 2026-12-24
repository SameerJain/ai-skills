"""Turns show.json and a folder of photos into a finished website.

  python build.py show.json --out site            build it
  python build.py show.json --out site --theme X  same show in another theme
  python build.py --demo --theme X --out demo     a sample show with drawn pictures, no photos needed

Needs Python 3.10+ and Pillow. Music and video also need numpy and ffmpeg. Photos lose their location data on the way in."""
import argparse, hashlib, html, json, os, random, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageOps
import art, music
try: import pillow_heif; pillow_heif.register_heif_opener()
except ImportError: pass
HERE = Path(__file__).resolve().parent.parent
PHOTO, VIDEO = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}, {".mp4", ".mov", ".m4v", ".webm"}


def ffmpeg(*a):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", *map(str, a)], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if r.returncode: sys.exit("ffmpeg failed:\n" + r.stderr[-600:])
    return r.stderr


def load(theme):
    f = HERE / "themes" / (theme + ".json")
    if not f.exists(): sys.exit(f"No theme called {theme!r}. There is: " + ", ".join(sorted(p.stem for p in f.parent.glob("*.json"))))
    return json.loads(f.read_text(encoding="utf8"))


class Slide:
    """One slide. Positions are px on a 1920x1080 stage, times are seconds from the start of the slide."""
    def __init__(s, show, name, bg, trans, td, bed="jolly", dark=False, **k):
        s.show, s.at = show, td * .7
        s.rec = dict(name=name.replace("\n", " "), bg=bg, trans=trans, td=td, els=[], fx=[], bed=bed, dark=dark, hold=False, auto=False, **k)

    def add(s, **e): s.rec["els"].append(e); return len(s.rec["els"]) - 1
    def fx(s, e, kind, at, d, **k): s.rec["fx"].append(dict(e=e, fx=kind, at=round(at, 2), d=d, **k)); return e
    def pop(s, e, at, d=.75): return s.fx(e, "pop", at, d)
    def fade(s, e, at, d=.9): return s.fx(e, "fade", at, d)
    def sfx(s, n, at): s.rec["fx"].append(dict(fx="sfx", at=at, n=n))
    def confetti(s, at, n=14): s.rec["fx"].append(dict(fx="emit", k="confetti", at=at, n=n))

    def art(s, n, x, y, w, h, r=0): return s.add(k="img", src=n + ".svg", x=x, y=y, w=w, h=h, r=r, f=0, alt="")
    def text(s, t, x, y, w, z, c, font="big", **k): return s.add(k="text", t=t, x=x, y=y, w=w, h=z * 1.35 * (t.count("\n") + 1), z=z, c=c, font=font, al=2, r=0, sh=s.rec["dark"], sp=.95, **k)
    def label(s, t, x, y, w, h, z, c=None, fill=None, font="big", r=0):
        T = s.show.c; return s.add(k="label", t=t, x=x, y=y, w=w, h=h, z=z, c=c or T["main"], fill=fill or T["light"], font=font, al=2, r=r, sp=.95, rad=.14 * min(w, h))

    def photo(s, p, x, y, w, h, r=0, tape=True, f=16):
        p = dict(src=p) if isinstance(p, str) else p; fx, fy = p.get("focus", (.5, .4))
        i = s.add(k="img", src=s.show.picture(p["src"]), x=x, y=y, w=w, h=h, r=r, f=f, c=s.show.c["light"], alt=p.get("alt") or p.get("caption") or s.rec["name"], pos=f"{fx*100:.0f}% {fy*100:.0f}%")
        return s.add(k="group", of=[i, s.art("tape", x + w / 2 - 85, y - 32, 170, 50, r - 4)]) if tape else i

    def video(s, v, x, y, w, h, at):
        c = s.show.clip(v); i = s.add(k="video", src=c["src"], poster=c["poster"], full=c["full"], x=x, y=y, w=w, h=h, r=0, f=18, c=s.show.c["light"], vol=v.get("volume", 0))
        s.pop(i, at); s.rec["fx"].append(dict(e=i, fx="play", at=at + .2)); return c["len"]

    def title(s, t):
        """The label along the top of a light slide."""
        w = min(1500, 260 + 46 * max(len(l) for l in t.split("\n"))); flip = s.show.count % 2
        s.pop(s.label(t, 960 - w / 2, 50, w, 140, 84, *((s.show.c["light"], s.show.c["main"]) if flip else ())), s.at)

    def done(s, linger=2.6):
        """Things that arrive close together are one piece: one click brings them all in."""
        P, last = [], -9
        for f in sorted((f for f in s.rec["fx"] if f["fx"] in ("fade", "pop", "rise", "drop", "play")), key=lambda f: f["at"]):
            if not P or f["at"] - last > .8 and f["at"] >= P[-1][1]: P.append([f["at"], 0])
            last = f["at"]; P[-1][1] = max(P[-1][1], f["at"] + f.get("d", 0) * 1.35 + .1)
        P[0] = [0, max(P[0][1], s.rec["td"] + .1)]
        P = s.rec.setdefault("pieces", [[round(a, 2), round(b, 2)] for a, b in P])
        s.rec.setdefault("dur", round(P[-1][1] + linger, 2)); s.rec["fx"].sort(key=lambda f: f["at"]); s.show.slides.append(s.rec)


class Show:
    def __init__(s, cfg, base, out, theme):
        s.cfg, s.base, s.out, s.theme, s.c = cfg, base, out, theme, theme["colors"]
        s.slides, s.pics, s.clips, s.count, s.gap = [], {}, {}, 0, 2.5 * cfg.get("pace", 1); s.seen_bg = 0
        for d in ("assets/m", "g"): (out / d).mkdir(parents=True, exist_ok=True)

    def find(s, n):
        for f in (s.base / n, s.base / s.cfg.get("photos", "photos") / n):
            if f.is_file(): return f
        sys.exit(f"show.json names a file that is not there: {n}")

    def picture(s, n):
        if n not in s.pics:
            f = s.find(n); o = f"p{hashlib.sha256((str(f)+str(f.stat().st_mtime)).encode()).hexdigest()[:10]}.webp"; s.pics[n] = o
            if not (s.out / "assets/m" / o).exists(): im = ImageOps.exif_transpose(Image.open(f)).convert("RGB"); im.thumbnail((1400, 1400)); im.save(s.out / "assets" / o, quality=80); im.thumbnail((930, 930)); im.save(s.out / "assets/m" / o, quality=80)  # m: for phones, less than half the memory
        return s.pics[n]

    def clip(s, v):
        """A short clip for the slide (starts instantly on a phone) and the whole video, at an even volume, for the gallery."""
        f = s.find(v["src"]); key = f"v{hashlib.sha256((json.dumps(v, sort_keys=True)+str(f.stat().st_mtime)).encode()).hexdigest()[:8]}"
        if key in s.clips: return s.clips[key]
        A, G = s.out / "assets", s.out / "g"; a, n = v.get("start", 0), v.get("length", 8); fmt = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "25", "-movflags", "+faststart", "-map_metadata", "-1"]
        size = "scale='if(gt(iw,ih),min(1280,iw),-2)':'if(gt(iw,ih),-2,min(1280,ih))',scale=trunc(iw/2)*2:trunc(ih/2)*2"
        if not (G / f"{key}.mp4").exists():
            ffmpeg("-ss", a, "-t", n, "-i", f, "-vf", size, *fmt, *(["-c:a", "aac", "-b:a", "96k", "-af", "loudnorm=I=-18:TP=-1.5"] if v.get("volume") else ["-an"]), A / f"{key}.mp4")
            ffmpeg("-ss", v.get("cover", a), "-i", f, "-frames:v", 1, "-vf", size, "-q:v", 4, A / f"{key}.jpg")
            ffmpeg("-i", A / f"{key}.jpg", "-vf", "scale=-2:360", "-q:v", 4, G / f"{key}t.jpg")
            ffmpeg("-i", f, "-vf", size, *fmt, "-c:a", "aac", "-b:a", "96k", "-ar", 48000, "-af", "loudnorm=I=-18:TP=-1.5:LRA=11", G / f"{key}.mp4")
        w, h = Image.open(G / f"{key}t.jpg").size
        s.clips[key] = dict(src=key + ".mp4", poster=key + ".jpg", full=key, len=n, s=key, w=w, h=h, t=v.get("caption", "Video")); return s.clips[key]

    def new(s, name, kind="light", **k):
        """Next slide: takes the theme's next background and its next way of arriving."""
        s.count += 1; T = s.theme; first = not s.slides
        if kind == "light": bg = "light%d" % (s.seen_bg % len(T["light"])); s.seen_bg += 1
        else: bg = kind
        trans = k.pop("trans", None) or ("fade" if first or kind != "light" else T["trans"][s.count % len(T["trans"])])
        sl = Slide(s, name, bg, trans, .7 if first else 1.4 if trans in ("doors", "curtains") else 1.2, bed=k.pop("bed", "jolly"), dark=kind != "light", **k)
        if kind == "light" and trans == "doors": sl.rec["door"] = s.count
        return sl

    # ---- layouts. each takes its entry from show.json
    def title(s, d):
        S = s.new(d["title"], "dark"); s.lights(S); S.pop(S.text(d["title"], 210, 280, 1500, 200, s.c["accent"]), 1.2, .9)
        if d.get("sub"): S.fade(S.text(d["sub"], 210, 600, 1500, 96, s.c["light"]), 1.2 + s.gap * 1.3, 1.2)
        S.done()

    def hello(s, d):
        S = s.new(" ".join(d["lines"]), trans="doors" if "doors" in s.theme["trans"] else None, big=True)
        if S.rec["trans"] == "doors": S.rec["door"] = s.cfg.get("door", "")
        S.sfx("title", 1.4); S.confetti(1.6, 22); L = d["lines"]; w = 1040 if d.get("photo") else 1500; x = 110 if d.get("photo") else 210; H = 720 / len(L)
        for i, t in enumerate(L): S.pop(S.text(t, x, 170 + i * H, w, min(240, H * .85), s.c["main"]), 1.5 + i * .6)
        if d.get("photo"): S.pop(S.photo(d["photo"], 1200, 150, 600, 780, 4, f=20), 1.5 + len(L) * .6 + s.gap * .8, .9)
        S.done()

    def photo(s, d):
        S = s.new(d["title"]); im = Image.open(s.find(d["photo"] if isinstance(d["photo"], str) else d["photo"]["src"])); im = ImageOps.exif_transpose(im); r = im.width / im.height
        w, h = (900, min(800, 900 / r)) if r >= 1 else (780 * max(r, .7), 780); S.pop(S.photo(d["photo"], 110, 540 - h / 2, w, h, -3, f=20), 1.2, .9)
        S.pop(S.label(d["title"], 170 + w, 380, 1700 - w, 320, 96, s.c["light"], s.c["main"]), 1.2 + s.gap); S.done()

    def row(s, d):
        """One to four photos side by side, each with a caption."""
        P = d["photos"]; n = len(P); assert 1 <= n <= 4, "row takes 1 to 4 photos"
        S = s.new(d["title"]); S.title(d["title"]); w = {1: 760, 2: 640, 3: 480, 4: 390}[n]; h = 600 if n < 4 else 540; space = (1920 - n * w) / (n + 1)
        for i, p in enumerate(P):
            x = space + i * (w + space); r = (-3, 2, -2, 3)[i]; at = S.at + s.gap * (i + 1); S.pop(S.photo(p, x, 280, w, h, r), at)
            if isinstance(p, dict) and p.get("caption"): S.fade(S.label(p["caption"], x + 20, 880, w - 40, 88, 44, s.c["ink"], font="hand", r=r), at + .4, .6)
        if d.get("confetti"): S.confetti(at + .2)
        S.done()

    def collage(s, d):
        """Three to five photos that pile up. A sentence can close it."""
        P = d["photos"]; assert 3 <= len(P) <= 5, "collage takes 3 to 5 photos"; S = s.new(d["title"], "light" if not d.get("soft") else "warm", bed="soft" if d.get("soft") else "jolly")
        if d.get("soft"): s.lights(S)
        else: S.title(d["title"])
        spots = {3: ((90, 250, 560, 660, -3), (680, 300, 560, 620, 2), (1270, 250, 560, 660, -2)), 4: ((70, 230, 560, 400, -3), (690, 230, 540, 400, 2), (1290, 230, 560, 400, -2), (560, 620, 800, 410, 1)), 5: ((70, 220, 540, 390, -3), (690, 215, 540, 390, 1), (1310, 220, 540, 390, 3), (350, 640, 560, 390, 2), (1010, 640, 560, 390, -2))}[len(P)]
        for i, (p, (x, y, w, h, r)) in enumerate(zip(P, spots)):
            at = S.at + s.gap * (i if d.get("soft") else i + 1); (S.fade if d.get("soft") else S.pop)(S.photo(p, x, y, w, h, r, tape=False, f=18), at)
            if isinstance(p, dict) and p.get("caption"): S.fade(S.label(p["caption"], x + 20, y + h - 45, min(w - 40, 90 + 24 * len(p["caption"])), 70, 38, font="hand", r=r), at + .4, .5)
        S.done()

    def flash(s, d):
        """A joke in two beats: a photo and a line, then a camera flash, a close-up and the punchline."""
        S = s.new(d["title"]); S.pop(S.photo(d["photo"], 150, 150, 600, 800, -2), 1.1); S.pop(S.label(d["title"], 850, 90, 860, 150, 84), 1.5)
        at = 1.5 + s.gap; f = S.add(k="cover", c="FFFFFF", a=1, x=0, y=0, w=1920, h=1080); S.fade(f, at, .12); S.fx(f, "out", at + .15, .7); S.sfx("shutter", at); S.sfx("womp", at + .8)
        p = d["closeup"]; p = dict(src=p) if isinstance(p, str) else p; i = S.photo(p, 970, 290, 580, 580, tape=False, f=22); S.rec["els"][i]["s"] = "oval"; S.pop(i, at + .4)
        S.pop(S.label(d["punchline"], 830, 905, 860, 130, 70, s.c["light"], s.c["main"]), at + 1); S.done()

    def curtain(s, d):
        S = s.new(d["title"], "stage", trans="curtains"); S.rec["td"] = 1.6; S.sfx("award", .6); S.confetti(1.7); S.pop(S.text(d["title"], 260, 280, 1400, 200, s.c["accent"]), 1.7, .9)
        if d.get("sub"): S.fade(S.text(d["sub"], 360, 830, 1200, 60, s.c["light"], "hand"), 2.4)
        S.done()

    def award(s, d):
        P = d["photos"]; n = len(P); assert 1 <= n <= 3, "award takes 1 to 3 photos"
        S = s.new(d["title"], "stage"); S.sfx("award", .3); S.fade(S.label(d["title"], 260, 70, 1400, 140, 76, s.c["main"], s.c["accent"]), .9, .6); w = {1: 640, 2: 520, 3: 440}[n]; x0 = 860 - (n * w + (n - 1) * 60) / 2
        for i, p in enumerate(P):
            x = x0 + i * (w + 60); r = (-3, 2, 3)[i]; at = .9 + s.gap * (i + .9); S.pop(S.photo(p, x, 290, w, 580, r), at)
            if isinstance(p, dict) and p.get("caption"): S.fade(S.label(p["caption"], x + 20, 905, w - 40, 88, 42, s.c["ink"], font="hand", r=r), at + .4, .5)
        S.pop(S.art("rosette", 1620, 520, 240, 340, 8), at + .6); S.confetti(at + .6, 10); S.done()

    def video(s, d):
        """A clip with timed captions ([text, from, to] in seconds of the clip)."""
        S = s.new(d["title"]); S.title(d["title"]); v = d["video"]; tall = v.get("tall"); w, h = (480, 760) if tall else (1160, 652); x = (380 if tall else 90) if d.get("photo") else 960 - w / 2; at = S.at + 1.6
        n = S.video(v, x, 240, w, h, at); Z = [(t, at + a, at + b) for t, a, b in d.get("lines", [])]
        for t, a, b in Z: i = S.fade(S.label(t, max(40, x + w / 2 - 500), 950, 1000, 100, 52, s.c["ink"], font="hand"), a, .25); b < at + n and S.fx(i, "out", b, .2)
        end = at + n
        if d.get("photo"): S.pop(S.photo(d["photo"], 1060 if tall else 1330, 240, 520 if tall else 500, 700, 3), end + .3); end += 1.5
        S.rec["pieces"] = [[0, round(end, 2)]] if not d.get("photo") else [[0, round(at + n, 2)], [round(at + n + .3, 2), round(end, 2)]]; S.done()

    def message(s, d):
        """The quiet one: a photo and one or two sentences that matter."""
        S = s.new(d.get("title", d["lines"][0]), "warm", bed="soft"); s.lights(S); P = d.get("photo"); x, w = (960, 880) if P else (260, 1400)
        if P: S.fade(S.photo(P, 120, 170, 760, 740, -2, f=20), 1, 1.4)
        n = len(d["lines"])
        for i, t in enumerate(d["lines"]): S.fade(S.text(t, x, 540 - n * 140 + i * 290, w, 84, s.c["accent"] if i == n - 1 else s.c["light"]), 1 + s.gap * 1.2 * (i + (1 if P else 0)), 1.3)
        S.done(3.4)

    def sing(s, d):
        """Everyone sings: words light up in time, then the candles go out."""
        S = s.new("Everybody sing", "table", bed="soft"); W, end = music.words(s.cfg["name"]); S.rec["song"] = [0, end]; S.art("cake", 600, 230, 720, 640); F = []
        for i in range(5):
            x = 833 + i * 52; f = S.art("flame", x, 232, 56, 90); F.append(f); S.fade(f, .6 + i * .12, .2); S.fx(f, "scale", 1.5 + i * .07, .25, p=1.12, rep=0, rev=True)
        S.fx(S.pop(S.text("Everybody sing!", 460, 40, 1000, 96, s.c["accent"]), .7), "out", end - .6, .3); S.rec["sing"] = []; starts = [L[0][0] for L in W]
        for li, L in enumerate(W):
            on = starts[li] - .5; off = starts[li + 1] - .55 if li + 1 < len(W) else end - .3; S.sfx("cap:" + "".join(w[1] for w in L), max(0, on)); x = 500
            for t, word in L:
                w = 60 * len(word); both = [S.add(k="text", t=word.strip(), x=x, y=900, w=w + 40, h=130, z=96, c=c, font="big", al=1, r=0, sh=False, sp=.95, li=li, sp2=int(word.endswith(" "))) for c in (s.c["soft"], s.c["main"])]
                S.fade(both[0], on, .15); S.fade(both[1], t, .08); [S.fx(b, "out", off, .12) for b in both]; S.rec["sing"].append([round(t, 2), x, 900]); x += w
        S.fade(S.text(d.get("wish", "Make a wish, " + s.cfg["name"]), 260, 905, 1400, 104, s.c["main"]), end + .1, .8); b = end + 4.2; S.sfx("blow", b - .1)
        for i, f in enumerate(F): S.fx(f, "out", b + abs(i - 2) * .1, .25)
        S.rec["fx"].append(dict(fx="emit", k="puff", at=b)); S.fade(S.add(k="cover", c=s.c["dark"], a=.88, x=0, y=0, w=1920, h=1080), b + 1.4, 1.2)
        S.rec.update(pieces=[[0, round(end + 1.2, 2)], [round(b - .15, 2), round(b + 2.8, 2)]], dur=round(b + 3, 2), auto=True); S.done()

    def finale(s, d):
        S = s.new(" ".join(d["lines"]), "dark", trans="flash"); S.rec["hold"] = True; P = [p["src"] if isinstance(p, dict) else p for p in d.get("wall", [])] or list(s.pics); n = 0
        for j in range(24 if len(P) >= 6 else 0): S.pop(S.photo(P[j % len(P)], 18 + j % 6 * 316, 14 + j // 6 * 266, 304, 254, tape=False, f=0), .5 + (j * 7 % 24) * .15, .5); n = 5
        if n: S.fade(S.add(k="cover", c=s.c["dark"], a=.74, x=0, y=0, w=1920, h=1080), n + .6, .9)
        s.lights(S, n + .8); S.sfx("title", n + 1); S.confetti(n + 1, 22); L = d["lines"]
        for i, t in enumerate(L): S.pop(S.text(t, 210, 170 + i * 190, 1500, 170 if i < len(L) - 1 else 230, s.c["accent"] if i == len(L) - 1 else s.c["light"]), n + 1 + i * .6)
        y = 230 + len(L) * 190; at = n + 2.2 + len(L) * .6 + 1.4
        if d.get("joke"): S.fade(S.text(d["joke"], 210, y + 40, 1500, 60, s.c["light"], "hand"), at); at += 1
        if d.get("from"): S.fade(S.text(d["from"], 210, y + 140, 1500, 66, s.c["soft"]), at)
        if s.gallery_on: S.rec["button"] = at + 1.6
        S.done(3)

    def lights(s, S, at=.6):
        if s.theme.get("lights"): S.rec["lights"] = dict(at=at, y=0)

    # ---- the gallery at the end
    gallery_on = True
    def gallery(s):
        g = s.cfg.get("gallery", True)
        if not g: s.gallery_on = False; return []
        d = s.base / s.cfg.get("photos", "photos"); skip = set(s.cfg.get("skip", [])); L = [f for f in sorted(d.rglob("*")) if f.suffix.lower() in PHOTO and f.name not in skip] if d.is_dir() else []
        def one(f):
            im = Image.open(f); x = im.getexif(); when = str(x.get_ifd(0x8769).get(36867) or x.get(306) or ""); im = ImageOps.exif_transpose(im).convert("RGB"); sid = "g" + hashlib.sha256(str(f).encode() + str(f.stat().st_mtime).encode()).hexdigest()[:9]
            sig = im.convert("L").resize((24, 24)).tobytes(); o = s.out / "g" / (sid + ".webp"); c = "#%02x%02x%02x" % im.resize((1, 1)).getpixel((0, 0)); b = im.copy(); b.thumbnail((1280, 1280))
            if not o.exists(): b.save(o, quality=66); im.thumbnail((760, 360)); im.save(s.out / "g" / (sid + "t.webp"), quality=62)
            return dict(s=sid, w=b.width, h=b.height, c=c, d=when[:7].replace(":", "-") if re.match(r"(19|20)\d\d:\d\d", when) else "", k=when, sig=sig, n=f.name)
        with ThreadPoolExecutor(4) as ex: R = list(ex.map(one, L))
        keep = []
        for r in R:
            if any(abs(q["w"] / q["h"] - r["w"] / r["h"]) < .02 and sum(abs(a - b) for a, b in zip(q["sig"], r["sig"])) / 576 < 1.2 for q in keep): print("same picture twice, left out:", r["n"])
            else: keep.append(r)
        keep.sort(key=lambda r: (not r["d"], r["k"])); return [{k: r[k] for k in "swhdc"} for r in keep]


def demo(base):
    """A sample show with drawn pictures."""
    (base / "photos").mkdir(parents=True, exist_ok=True); R = random.Random(4); P = []
    for i in range(12):
        f = base / "photos" / f"{i:02}.jpg"; P.append(f.name); art.placeholder(i, R).save(f, quality=88)
    c = lambda i, t: dict(src=P[i], caption=t)
    return dict(name="Robin", title="Happy Birthday, Robin!", door="14", slides=[
        dict(layout="title", title="June 14th.", sub="Clear your schedule."), dict(layout="hello", lines=["Happy", "Birthday", "Robin!"], photo=P[0]),
        dict(layout="row", title="Never met a hill they didn’t climb", photos=[c(1, "a small one"), c(2, "a taller one"), c(3, "this one, twice")]),
        dict(layout="collage", title="The year in pictures", photos=[c(4, "March"), c(5, "May"), c(6, "June"), c(7, "August"), c(8, "October")]), dict(layout="photo", title="Still blames\nthe wind", photo=P[1]), dict(layout="flash", title="Very composed", photo=P[2], closeup=P[3], punchline="Seconds later"), dict(layout="curtain", title="The Robin\nAwards", sub="Nominees: Robin"),
        dict(layout="award", title="Most Photos of the Same Sunset", photos=[c(9, "exhibit A"), c(10, "exhibit B")]), dict(layout="message", photo=P[11], lines=["All these years.\nAll these sunsets.", "You’re the best\npart of them."]),
        dict(layout="sing"), dict(layout="finale", lines=["Happy Birthday,", "Robin!"], joke="Same time next year?", **{"from": "Love, all of us"})])


def build(cfg, base, out, theme, with_music=True):
    T = load(theme); s = Show(cfg, base, out, T); C = {k: v.lstrip("#") for k, v in T["colors"].items()}; s.c = C; G = s.gallery()
    for d in cfg["slides"]:
        fn = d["layout"]
        if fn not in LAYOUTS: sys.exit(f"No layout called {fn!r}. There is: " + ", ".join(LAYOUTS))
        try: getattr(s, fn)(d)
        except KeyError as e: sys.exit(f"The {fn} slide {d.get('title', '')!r} needs {e}")
    for v in cfg.get("videos", []): s.clip(v)
    A = out / "assets"
    for n, x in art.everything(T, C).items(): (A / (n + ".svg")).write_text(x, encoding="utf8")
    tunes = {}
    if cfg.get("music") == "none" or not with_music: pass
    elif isinstance(cfg.get("music"), list): tunes = music.own([(s.find(m["file"]), m.get("mood", "jolly")) for m in cfg["music"]], A)
    else: tunes = music.render(T["tunes"], A)
    if with_music: music.effects(A); music.song(A)
    total = sum(x["dur"] for x in s.slides); j = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":")); door = str(cfg.get("door", "")); start = cfg.get("start") or (f"Open door {door}" if door and "doors" in T["trans"] else "Ready when you are")
    theme_js = dict(colors=T["confetti"], fall=T["fall"], fallColors=T["fallColors"], fonts=T["fonts"], start=start); show = "const THEME=%s,SHOW=%s,PHOTOS=%s,VIDEOS=%s,TUNES=%s;\n" % (j(theme_js), j(s.slides), j(G), j([{k: v[k] for k in "swht"} for v in s.clips.values()]), j(tunes))
    t = HERE / "template"; big, hand = T["fonts"]; root = f":root{{--stage-bg:#{C['dark']};--slide-bg:#{C['dark']};--dark:#{C['dark']};--lift:#{C['lift']};--accent:#{C['accent']};--light:#{C['light']};--door:#{C['main']};--pine:#{C['second']};--big:\"{big}\",Georgia,serif;--hand:\"{hand}\",cursive}}\n"
    css = root + (t / "viewport-base.css").read_text(encoding="utf8") + (t / "site.css").read_text(encoding="utf8"); js = (t / "site.js").read_text(encoding="utf8"); v = hashlib.sha256((show + css + js).encode()).hexdigest()[:10]
    url = cfg.get("url", "").rstrip("/"); prev = f'<meta property="og:url" content="{html.escape(url)}/"><meta property="og:image" content="{html.escape(url)}/preview.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">' if url else ""
    page = (t / "site.html").read_text(encoding="utf8")
    for k, x in dict(V=v, TITLE=html.escape(cfg["title"]), BLURB=html.escape(cfg.get("blurb", "Turn the sound on.")), PREVIEW=prev, DARK="#" + C["dark"], FONTS="&".join("family=" + f.replace(" ", "+") for f in T["fonts"]), START=html.escape(start), DOOR=html.escape(door or "★"), MIN=str(max(1, round(total / 60)))).items(): page = page.replace("{{" + k + "}}", x)
    for n, x in (("show.js", show), ("site.css", css), ("site.js", js), ("index.html", page), ("robots.txt", "User-agent: *\nDisallow: /assets/\nDisallow: /g/\n")): (out / n).write_text(x, encoding="utf8", newline="\n")
    shutil.copy(t / "vercel.json", out / "vercel.json"); (out / ".vercelignore").write_text(".env*\n")
    icon = Image.new("RGB", (256, 256), "#" + C["main"])
    if cfg.get("icon"): i = cfg["icon"]; i = dict(src=i) if isinstance(i, str) else i; im = ImageOps.exif_transpose(Image.open(s.find(i["src"]))).convert("RGB"); icon = ImageOps.fit(im, (256, 256), centering=i.get("focus", (.5, .35)))
    icon.save(out / "icon.png")
    # nothing the show no longer uses stays behind: a photo taken out of the show must not stay reachable by its address
    keep = {"assets/" + e[k] for x in s.slides for e in x["els"] for k in ("src", "poster") if e.get(k)} | {f"assets/{n}.svg" for n in art.everything(T, C)} | {f"assets/{n}.mp3" for n in ["m_" + k for k in tunes] + ["song"] + ["fx_" + n for n in music.FX]} | {f"g/{p['s']}{x}.webp" for p in G for x in ("", "t")} | {f"g/{k}{x}" for k in s.clips for x in (".mp4", "t.jpg")} | {f"assets/{k}{x}" for k in s.clips for x in (".mp4", ".jpg")}
    keep |= {"assets/m/" + p for p in s.pics.values()}
    for d in ("assets", "assets/m", "g"):
        for f in (out / d).iterdir():
            if f.is_file() and f"{d}/{f.name}" not in keep: f.unlink()
    said = html.unescape((show + page).lower()); bad = [w for w in cfg.get("never_say", []) if w.lower() in said]
    if bad: sys.exit("The show says something on the never_say list: " + ", ".join(bad))
    mb = sum(f.stat().st_size for f in out.rglob("*") if f.is_file()) / 1e6; print(f"{out}: {len(s.slides)} slides, {total/60:.1f} min on autoplay, {len(G)} photos, {len(s.clips)} videos, {mb:.1f} MB, theme {theme}")
    if mb > 95: print("Over 95 MB: free hosting may refuse it. Leave out some photos (skip) or videos.")


LAYOUTS = "title hello photo row collage flash curtain award video message sing finale".split()
if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("show", nargs="?"); a.add_argument("--out", default="site"); a.add_argument("--theme"); a.add_argument("--demo", action="store_true"); a.add_argument("--no-music", action="store_true"); a = a.parse_args(); out = Path(a.out)
    if a.demo: base = out.parent / (out.name + "-photos"); cfg = demo(base)
    elif a.show: cfg = json.loads(Path(a.show).read_text(encoding="utf8")); base = Path(a.show).resolve().parent
    else: sys.exit(__doc__)
    build(cfg, base, out, a.theme or cfg.get("theme", "candy-door"), not a.no_music)

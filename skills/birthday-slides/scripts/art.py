"""Every picture that is not a photo: backgrounds, cake, tape, rosette. All drawn as SVG from the theme's colours."""
import math, random
from PIL import Image, ImageDraw

W, H = 1920, 1080
def svg(b, w=W, h=H): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{b}</svg>'
def rect(x, y, w, h, f, e=""): return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{f}" {e}/>'
def dot(x, y, r, f, e=""): return f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{f}" {e}/>'
def star(x, y, r, f, n=5, inner=.45, e=""):
    p = " ".join(f"{x+math.sin(i*math.pi/n)*(r if i%2==0 else r*inner):.0f},{y-math.cos(i*math.pi/n)*(r if i%2==0 else r*inner):.0f}" for i in range(2 * n)); return f'<polygon points="{p}" fill="{f}" {e}/>'


def motif(k, x, y, r, f):
    ring = lambda n, d, rx, ry: "".join(f'<ellipse cx="0" cy="{-d*r:.1f}" rx="{rx*r:.1f}" ry="{ry*r:.1f}" transform="rotate({i*360/n:.0f})"/>' for i in range(n)); g = lambda b, e="": f'<g transform="translate({x:.0f},{y:.0f})" fill="{f}" {e}>{b}</g>'
    if k == "snowflake": return g("".join(f'<path d="M0,0V{-r:.0f}M0,{-r*.55:.0f}l{r*.28:.0f},{-r*.25:.0f}M0,{-r*.55:.0f}l{-r*.28:.0f},{-r*.25:.0f}" transform="rotate({i*60})"/>' for i in range(6)), f'stroke="{f}" stroke-width="{r*.11:.1f}" stroke-linecap="round"')
    if k == "flower": return g(ring(5, .55, .34, .48)) + dot(x, y, r * .24, "#fff", 'opacity=".8"')
    if k == "marigold": return g(ring(12, .72, .2, .3)) + g(ring(9, .42, .2, .3), 'opacity=".75"') + dot(x, y, r * .3, f)
    if k == "leaf": return g(f'<path d="M0,{-r:.0f}C{r*.8:.0f},{-r*.5:.0f} {r*.6:.0f},{r*.6:.0f} 0,{r:.0f}C{-r*.6:.0f},{r*.6:.0f} {-r*.8:.0f},{-r*.5:.0f} 0,{-r:.0f}Z" transform="rotate({(x*7+y)%360:.0f})"/>')
    if k == "heart": return g(f'<path d="M0,{r*.8:.0f}C{-r*1.5:.0f},{-r*.2:.0f} {-r*.7:.0f},{-r*1.2:.0f} 0,{-r*.35:.0f}C{r*.7:.0f},{-r*1.2:.0f} {r*1.5:.0f},{-r*.2:.0f} 0,{r*.8:.0f}Z"/>')
    if k == "pixel": s = r / 2; return g("".join(rect(a * s, b * s, s + .5, s + .5, f) for a, b in ((-.5, -1.5), (-1.5, -.5), (-.5, -.5), (.5, -.5), (-.5, .5))))
    if k == "shell": return g("".join(f'<ellipse cx="0" cy="{-r*.5:.0f}" rx="{r*.17:.0f}" ry="{r*.55:.0f}" transform="rotate({i*26-52})"/>' for i in range(5)))
    if k == "confetti": return f'<rect x="{x-r*.25:.0f}" y="{y-r*.6:.0f}" width="{r*.5:.0f}" height="{r*1.2:.0f}" rx="3" fill="{f}" transform="rotate({(x*13+y*7)%180:.0f} {x:.0f} {y:.0f})"/>'
    return star(x, y, r, f)


def scatter(k, cols, n, seed, r0=16, r1=40, edge=False, op=.6):
    """Motifs at random, or only around the edge, where they stay clear of the photos."""
    R = random.Random(seed); b = ""
    for i in range(n):
        x, y = R.uniform(0, W), R.uniform(0, H)
        if edge: x = R.choice((R.uniform(0, 90), R.uniform(W - 90, W))) if i % 3 else x; y = y if i % 3 else R.choice((R.uniform(0, 40), R.uniform(H - 40, H)))
        b += motif(k, x, y, R.uniform(r0, r1), cols[i % len(cols)])
    return f'<g opacity="{op}">{b}</g>'


def corners(k, cols):
    """A bunch of motifs in the two lower corners."""
    b = ""
    for side in (0, 1):
        for i, (dx, dy, r) in enumerate(((20, 30, 95), (125, 20, 72), (45, 150, 66), (215, 12, 50), (130, 110, 44), (15, 240, 42))): b += motif(k, W - dx if side else dx, H - dy, r, cols[i % len(cols)])
    return b


def light(kind, a, b, k, cols, seed):
    base = rect(0, 0, W, H, a); extra = ""
    if kind == "stripes": base += '<g transform="rotate(-35 960 540)">' + "".join(rect(-600 + i * 160, -900, 80, 2900, b) for i in range(20)) + "</g>"
    elif kind == "dots": base += "".join(dot(x * 96 + (y % 2) * 48, y * 84 + 20, 15, b) for y in range(14) for x in range(21))
    elif kind == "gingham": base += "".join(rect(i * 120, 0, 60, H, b, 'opacity=".5"') for i in range(16)) + "".join(rect(0, i * 120, W, 60, b, 'opacity=".5"') for i in range(9))
    elif kind == "rays": base += "".join(f'<path d="M960,560L{960+1500*math.cos(t):.0f},{560+1500*math.sin(t):.0f}L{960+1500*math.cos(t+.196):.0f},{560+1500*math.sin(t+.196):.0f}Z" fill="{b}"/>' for t in (i * math.pi / 8 for i in range(16)))
    elif kind == "grid": base += "".join(rect(i * 80, 0, 3, H, b) for i in range(24)) + "".join(rect(0, i * 80, W, 3, b) for i in range(14))
    elif kind == "waves": base += "".join(f'<path d="M0,{y}' + "".join(f"q80,{-46 if i%2 else 46} 160,0" for i in range(12)) + f'V{H}H0Z" fill="{b}" opacity=".45"/>' for y in range(560, 1080, 130))
    elif kind == "scatter": extra = scatter(k, [b, *cols], 46, seed, op=.4)
    elif kind == "paper": base += "".join(rect(0, i * 54 + 40, W, 2, b) for i in range(20)) + rect(130, 0, 4, H, cols[0], 'opacity=".4"')
    return svg(base + extra + (corners(k, cols) if kind != "scatter" else ""))


def night(style, C, k, cols, seed, stage=False):
    d, l, a, light_ = ("#" + C[x] for x in ("dark", "lift", "accent", "light")); R = random.Random(seed)
    b = f'<defs><radialGradient id="g" cx=".5" cy=".35" r=".8"><stop offset="0" stop-color="{l}"/><stop offset="1" stop-color="{d}"/></radialGradient></defs>' + rect(0, 0, W, H, "url(#g)")
    if stage:
        fold = "".join(rect(i * 60, 0, 30, H, "#000", 'opacity=".16"') for i in range(33)); m = "#" + C["main"]
        return svg(rect(0, 0, W, H, m) + fold + f'<ellipse cx="960" cy="1010" rx="900" ry="190" fill="{a}" opacity=".25"/>' + rect(0, 960, W, 120, d) + rect(0, 952, W, 10, a) + "".join(dot(60 + i * 200, 1020, 16, a) for i in range(10)) + f'<path d="M0,0H1920V90' + "".join("q-80,90 -160,0" for _ in range(12)) + f'Z" fill="{d}" opacity=".55"/>')
    if style == "grid": b += "".join(f'<path d="M{960+(i-10)*70},600L{960+(i-10)*330},1080" stroke="{a}" stroke-width="3" opacity=".45"/>' for i in range(21)) + "".join(rect(0, 600 + 480 * (i / 8) ** 2, W, 3, a, 'opacity=".45"') for i in range(9))
    if style == "bokeh": b += "".join(dot(R.uniform(0, W), R.uniform(0, H), R.uniform(30, 110), R.choice(cols), f'opacity="{R.uniform(.06,.2):.2f}"') for _ in range(26))
    else: b += "".join(dot(R.uniform(0, W), R.uniform(0, 700), R.uniform(1.5, 4), light_, f'opacity="{R.uniform(.3,.9):.1f}"') for _ in range(90))
    if style == "hills": b += "".join(f'<path d="M0,{y}C480,{y-130} 700,{y+110} 1100,{y+10}S1700,{y-90} 1920,{y+20}V1080H0Z" fill="{f}" opacity="{o}"/>' for y, f, o in ((860, "#" + C["soft"], .75), (960, light_, 1)))
    if style == "sea": b += dot(1500, 850, 170, a) + "".join(rect(0, 860 + i * 40, W, 40, ("#" + C["second"]), f'opacity="{.55+i*.09:.2f}"') for i in range(6))
    if style in ("scatter", "bokeh"): b += scatter(k, cols, 26, seed, edge=True, op=.55)
    return svg(b)


def cake(C):
    m, l, a, s, g = ("#" + C[x] for x in ("main", "light", "accent", "soft", "second")); b = f'<ellipse cx="360" cy="600" rx="340" ry="34" fill="{a}"/>'
    for x, y, w, h, c in ((90, 440, 540, 150, m), (160, 300, 400, 145, s), (225, 175, 270, 130, g)):
        n = round(w / 54); d = w / n; b += rect(x, y, w, h, c, 'rx="14"') + f'<path d="M{x},{y+16}q0,-16 16,-16H{x+w-16}q16,0 16,16v26' + f"q{-d/2:g},44 {-d:g},0" * n + f'Z" fill="{l}"/>' + "".join(dot(x + d * (i + .5), y + h - 30, 9, a) for i in range(n))
    return svg(b + "".join(rect(250 + i * 52, 85, 22, 100, l, 'rx="4"') + rect(250 + i * 52, 105, 22, 14, m) + rect(250 + i * 52, 140, 22, 14, m) for i in range(5)), 720, 640)


def everything(T, C):
    k, cols = T["motif"], T["confetti"]; o = {f"bg_light{i}": light(*x, k, cols, i) for i, x in enumerate(T["light"])}; tape = "#" + C["accent"]
    o.update(bg_dark=night(T["night"], C, k, cols, 1), bg_warm=night("bokeh", C, k, cols, 2), bg_stage=night("", C, k, cols, 3, True))
    o["bg_table"] = night("bokeh", C, k, cols, 4).replace("</svg>", rect(0, 850, W, 230, "#" + C["light"]) + "".join(dot(20 + i * 48, 850, 24, "#" + C["soft"]) for i in range(41)) + "</svg>")
    o["tape"] = svg(rect(0, 4, 170, 42, tape, 'opacity=".82"') + "".join(rect(i * 28 + 6, 4, 10, 42, "#fff", 'opacity=".28"') for i in range(6)), 170, 50); o["cake"] = cake(C)
    o["flame"] = svg('<path d="M28,4C44,34 54,48 48,66C43,84 13,84 8,66C2,48 16,36 28,4Z" fill="#FFB52E"/><path d="M28,38C36,54 40,60 36,70C33,78 23,78 20,70C16,60 22,54 28,38Z" fill="#FFF3C4"/>', 56, 90)
    o["rosette"] = svg(f'<path d="M80,190L50,330L95,300L120,335L145,300L190,330L160,190Z" fill="#{C["second"]}"/>' + star(120, 120, 118, "#" + C["accent"], 16, .84) + dot(120, 120, 78, "#" + C["light"]) + star(120, 118, 52, "#" + C["main"]), 240, 340); return o


def placeholder(i, R):
    """A drawn stand-in for a photo."""
    P = [("#8fc7e8", "#f6d9a8", "#3f7d5a"), ("#f7a57b", "#ffe0a3", "#7a3b5d"), ("#b9a5e2", "#fbd0dc", "#3d4a7d"), ("#7fd0c4", "#fff0c2", "#2f6b72")][i % 4]; w, h = [(900, 1200), (1200, 900), (900, 1200)][i % 3]; im = Image.new("RGB", (w, h), P[0]); d = ImageDraw.Draw(im); x, y, r = R.randint(200, w - 200), R.randint(180, h // 3), R.randint(70, 120); d.ellipse((x - r, y - r, x + r, y + r), fill=P[1])
    for j in range(3):
        c = tuple(int(int(P[2][1 + 2 * q:3 + 2 * q], 16) * (1.35 - j * .22)) for q in range(3)); a, b = R.uniform(.004, .008), R.uniform(0, 6); d.polygon([(0, h)] + [(q, h * (.55 + j * .13) + 70 * math.sin(q * a + b)) for q in range(0, w + 20, 20)] + [(w, h)], fill=c)
    return im

"""Opens a finished site in a real browser and tries it the way a guest would.

  python check.py site                look at it on a computer, a phone and a phone on its side
  python check.py site --serve        just serve it, to look at yourself (http://127.0.0.1:8000)
  python check.py site --preview      also make preview.jpg, the picture shown when the link is texted

Leaves one contact sheet per screen next to the site (site-check-*.jpg). Open them: this script finds broken things, not ugly ones.
Needs playwright (pip install playwright, then: playwright install chromium) and, for the sound check, ffmpeg."""
import argparse, http.server, json, os, re, subprocess, sys, threading, time
from pathlib import Path


def serve(root, port=0):
    heads = json.loads((root / "vercel.json").read_text())["headers"][0]["headers"]
    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(s, *a, **k): super().__init__(*a, directory=str(root), **k)
        def log_message(s, *a): pass
        def end_headers(s): [s.send_header(h["key"], h["value"]) for h in heads]; s.send_header("Accept-Ranges", "bytes"); super().end_headers()
        def do_GET(s):  # browsers ask for videos in ranges
            m = re.match(r"bytes=(\d+)-(\d*)", s.headers.get("Range", "")); f = s.translate_path(s.path)
            if not m or not os.path.isfile(f): return super().do_GET()
            n = os.path.getsize(f); a = int(m[1]); b = min(int(m[2] or n - 1), n - 1); s.send_response(206); s.send_header("Content-Type", s.guess_type(f)); s.send_header("Content-Range", f"bytes {a}-{b}/{n}"); s.send_header("Content-Length", str(b - a + 1)); s.end_headers()
            with open(f, "rb") as h:
                h.seek(a)
                try: s.wfile.write(h.read(b - a + 1))
                except OSError: pass
    x = http.server.ThreadingHTTPServer(("127.0.0.1", port), H); threading.Thread(target=x.serve_forever, daemon=True).start(); return f"http://127.0.0.1:{x.server_port}/"


def browser(p):
    for k in ({}, dict(channel="chrome"), dict(channel="msedge")):
        try: return p.chromium.launch(args=["--mute-audio", "--autoplay-policy=no-user-gesture-required"], **k)
        except Exception: pass
    sys.exit("No browser to test with. Run: playwright install chromium")


def look(b, url, w, h, touch, out):
    from PIL import Image; import io
    bad, g = [], b.new_context(viewport=dict(width=w, height=h), **(dict(has_touch=True, is_mobile=True, device_scale_factor=2) if touch else {})).new_page(); E = g.evaluate
    if touch: g.add_init_script("delete Element.prototype.requestFullscreen")  # an iPhone has none
    g.on("pageerror", lambda e: bad.append("error: " + str(e)[:200])); g.on("console", lambda m: m.type == "error" and bad.append("console: " + m.text[:200])); g.on("response", lambda r: r.status >= 400 and bad.append(f"{r.status} {r.url}"))
    def wait(x, s=25):
        end = time.time() + s
        while not E("!!(" + x + ")"):
            if time.time() > end: raise SystemExit(f"{w}x{h}: gave up waiting for {x}. {bad}")
            time.sleep(.05)
    g.goto(url, wait_until="domcontentloaded"); wait("!document.querySelector('#go').disabled"); shots = [g.screenshot(type="jpeg", quality=70)]; g.click("#go"); wait("cur>=0"); n = E("SHOW.length")
    for i in range(n):
        if E("cur") != i: E(f"load({i}).then(()=>enter({i}))"); wait(f"cur=={i}")
        wait("prev<0"); E("(()=>{const s=SHOW[cur];hush();step=s.pieces.length-1;t=s.song?s.song[1]-1.6:s.pieces.at(-1)[1]-.02;fire();play(false);for(const a of slides[cur].anims)try{if(a.effect.getComputedTiming().iterations!=Infinity)a.finish()}catch{}})()"); time.sleep(.25)
        bad += [f"slide {i+1}: {x}" for x in E("""slides[cur].E.flatMap(({n,e})=>{if(!/text|label/.test(e.k)||e.li!=null)return[];const r=document.createRange();r.selectNodeContents(n);const b=r.getBoundingClientRect(),s=stage.getBoundingClientRect();
          return (b.left<s.left-2||b.right>s.right+2||b.top<s.top-6||b.bottom>s.bottom+6)?['words run off the slide: '+e.t.slice(0,40)]:e.k=='label'&&b.height>n.getBoundingClientRect().height*1.12?['words spill out of their label: '+e.t.slice(0,40)]:[]})""")]
        shots.append(g.screenshot(type="jpeg", quality=70)); E("play(true)")
    E(f"load({min(2,n-1)}).then(()=>enter({min(2,n-1)}))"); time.sleep(1.8); g.keyboard.press("ArrowRight"); time.sleep(.2); g.keyboard.press("ArrowLeft"); time.sleep(.2)
    for a, layer in (("#list", "#toc"), ("#all", "#gal")):
        E("poke(9000)"); time.sleep(.5); g.click(a); time.sleep(.4)
        if E(f"document.querySelector('{layer}').hidden"): bad.append(a + " did not open")
        g.keyboard.press("Escape"); time.sleep(.4)
    E("tuck(true)"); time.sleep(.5)
    if not g.is_visible("#grip"): bad.append("no way to bring the menu back")
    else: g.click("#grip"); time.sleep(.4)
    if touch:
        E("fs()"); time.sleep(.4)
        if not E("document.body.classList.contains('turn')||document.body.classList.contains('nobar')"): bad.append("full screen does nothing on a phone that has no full-screen support")
        E("tuck(false)")
    at = E("cur"); g.set_viewport_size(dict(width=h, height=w)); time.sleep(.5); g.set_viewport_size(dict(width=w, height=h)); time.sleep(.4)
    if E("cur") < at: bad.append("turning the screen lost the place")
    ims = [Image.open(io.BytesIO(x)) for x in shots]; c = 4 if w > h else 8; tw = 480 if w > h else 230; th = round(tw * h / w); S = Image.new("RGB", (c * (tw + 6), -(-len(ims) // c) * (th + 6)), "#888")
    for i, im in enumerate(ims): S.paste(im.convert("RGB").resize((tw, th)), (i % c * (tw + 6), i // c * (th + 6)))
    S.save(out, quality=85); g.context.close(); return bad


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("site"); a.add_argument("--serve", action="store_true"); a.add_argument("--preview", action="store_true"); a.add_argument("--quick", action="store_true", help="computer size only"); a = a.parse_args(); root = Path(a.site).resolve()
    if a.serve: print("Open", serve(root, 8000), "(Ctrl+C stops it)"); threading.Event().wait()
    from playwright.sync_api import sync_playwright
    url = serve(root); bad = []
    for f in sorted((root / "assets").glob("*.mp3")):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True, stdin=subprocess.DEVNULL).stderr; m = re.search(r"max_volume: (-?[\d.]+)", r)
        if not m or float(m[1]) < -20: bad.append(f"{f.name} is silent or nearly")
    with sync_playwright() as p:
        b = browser(p)
        for n, w, h, t in (("computer", 1280, 720, False), ("phone", 390, 800, True), ("phone-sideways", 844, 390, True))[: 1 if a.quick else 3]: o = root.parent / f"{root.name}-check-{n}.jpg"; r = look(b, url, w, h, t, o); bad += [n + ": " + x for x in r]; print(n, "ok" if not r else f"{len(r)} problems", o)
        if a.preview:
            g = b.new_page(viewport=dict(width=1200, height=675)); g.goto(url, wait_until="domcontentloaded"); end = time.time() + 25
            while g.evaluate("document.querySelector('#go').disabled") and time.time() < end: time.sleep(.1)
            g.evaluate("(()=>{const n=Math.max(0,SHOW.findIndex(s=>s.big));started=true;document.querySelector('#start').remove();for(const f of slides[n].E)f.o.style.opacity=1;return load(n).then(()=>slides[n].el.classList.add('active'))})()"); time.sleep(1); g.screenshot(path=str(root / "preview.jpg"), type="jpeg", quality=86, clip=dict(x=0, y=22, width=1200, height=630)); print("made", root / "preview.jpg")
        b.close()
    print("\n".join(bad) or "nothing broken. Now look at the sheets."); sys.exit(bool(bad))


if __name__ == "__main__": main()

"""Numbered contact sheets of a photo folder, so every picture can be looked at before anything is chosen.

  python photos.py photos --out sheets

Prints name, date and size for each one, and flags what needs a second look. Videos get one row of frames each (needs ffmpeg)."""
import argparse, re, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
from build import PHOTO, VIDEO
a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("folder"); a.add_argument("--out", default="sheets"); a = a.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True); C, T, tiles = 5, 380, []
for f in sorted(p for p in Path(a.folder).rglob("*") if p.suffix.lower() in PHOTO | VIDEO):
    try:
        if f.suffix.lower() in VIDEO:
            im = Image.new("RGB", (T * 3, T)); n = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout or 0); note = f"video, {n:.0f} s"
            for i in range(3):
                t = out / "_frame.jpg"; t.unlink(missing_ok=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(n * (.1 + .35 * i)), "-i", str(f), "-frames:v", "1", str(t)], stdin=subprocess.DEVNULL)
                if t.exists(): im.paste(ImageOps.contain(Image.open(t), (T, T)), (i * T, 0)); t.unlink()
            im = ImageOps.contain(im, (T, T))
        else:
            im = Image.open(f); x = im.getexif(); when = str(x.get_ifd(0x8769).get(36867) or x.get(306) or "no date"); im = ImageOps.exif_transpose(im); w, h = im.size
            note = f"{when[:10].replace(':', '-')}, {w}x{h}" + (", LOW RESOLUTION" if max(w, h) < 900 else "") + (", has a location (the builder removes it)" if x.get_ifd(0x8825) else ""); im = ImageOps.contain(im.convert("RGB"), (T, T))
        tiles.append((f.name, im)); print(f"{f.name}: {note}")
    except Exception as e: print(f"{f.name}: CANNOT OPEN ({e}). HEIC needs: pip install pillow-heif")
for p in range(0, len(tiles), C * 4):
    S = Image.new("RGB", (C * T, 4 * (T + 26)), "#222"); d = ImageDraw.Draw(S)
    for i, (n, im) in enumerate(tiles[p:p + C * 4]): x, y = i % C * T, i // C * (T + 26); S.paste(im, (x + (T - im.width) // 2, y + 24 + (T - im.height) // 2)); d.text((x + 6, y + 5), n, "white", font_size=16)
    S.save(out / f"sheet{p // (C * 4) + 1:02}.jpg", quality=80)
print(len(tiles), "files on", -(-len(tiles) // (C * 4)), "sheets in", out)

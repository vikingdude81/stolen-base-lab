"""stamp_sources.py — append a consistent source/credit strip to every figure PNG.
Run: E:/lpf_pipeline/.venv/Scripts/python.exe scripts/stamp_sources.py"""
import os, glob
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT = ('Source: Alex Bone (@cryptus_radarus) - stolen-base-lab, github.com/vikingdude81/stolen-base-lab - '
        'data: Austin CAD 2024, FBI CDE NIBRS 2024, LB PD RIPA 2024, ACS 2023 - CC0, 2026-12-23')

try:
    font = ImageFont.truetype('arial.ttf', 17)
except OSError:
    font = ImageFont.load_default()

for p in sorted(glob.glob(os.path.join(ROOT, 'figures', '*.png'))):
    im = Image.open(p).convert('RGB')
    w, h = im.size
    scale = max(1.0, w / 1200.0)
    strip = int(34 * scale)
    out = Image.new('RGB', (w, h + strip), 'white')
    out.paste(im, (0, 0))
    d = ImageDraw.Draw(out)
    f = font if scale == 1.0 else ImageFont.truetype('arial.ttf', int(17 * scale))
    d.text((10 * scale, h + strip // 2), TEXT, fill=(110, 110, 110), font=f, anchor='lm')
    d.line([(0, h), (w, h)], fill=(200, 200, 200), width=1)
    out.save(p)
    print('stamped', os.path.basename(p))

"""Energy pill in the same style as assets/coin_pill.png: the coin badge is replaced by an
electric-blue badge with a yellow lightning bolt. The white part stays empty: the game
draws the energy bar and timer there.  Usage: py tools/make_energy_pill.py"""
import os
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = Image.open(os.path.join(ROOT, 'assets', 'coin_pill.png')).convert('RGBA')
W, H = src.size
K = 4  # supersampling
NAVY = (21, 31, 90, 255)

badge = Image.new('RGBA', (W * K, H * K), (0, 0, 0, 0))
d = ImageDraw.Draw(badge)
cx, cy, r = 43 * K, 44 * K, 44 * K          # coin centre/radius (with outline) measured from coin_pill.png
d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY)
r1 = r - 5 * K - K // 2
# vertical gradient body: light cyan to electric blue
grad = Image.new('RGBA', badge.size, (0, 0, 0, 0))
gd = ImageDraw.Draw(grad)
for y in range(cy - r1, cy + r1):
    t = (y - (cy - r1)) / (2 * r1)
    c = tuple(int(a + (b - a) * t) for a, b in zip((120, 225, 255), (14, 120, 220))) + (255,)
    gd.line([(0, y), (badge.width, y)], fill=c)
mask = Image.new('L', badge.size, 0)
ImageDraw.Draw(mask).ellipse([cx - r1, cy - r1, cx + r1, cy + r1], fill=255)
badge.paste(grad, (0, 0), mask)
# inner ring like the coin's rim
r2 = r1 - 7 * K
d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], outline=(10, 95, 185, 255), width=3 * K)
# lightning bolt
s = 1.0 * K
pts = [(4, -30), (-17, 4), (-3, 4), (-8, 30), (17, -6), (3, -6), (9, -30)]
bolt = [(cx + x * s * 1.05, cy + y * s * 1.05) for x, y in pts]
d.polygon(bolt, fill=(255, 223, 27, 255), outline=NAVY)
d.line(bolt + [bolt[0]], fill=NAVY, width=int(3.2 * K), joint='curve')
# light shine on the bolt and the badge
d.line([(cx + 1 * K, cy - 24 * K), (cx - 9 * K, cy - 2 * K)], fill=(255, 250, 200, 255), width=3 * K)
d.ellipse([cx - 27 * K, cy - 28 * K, cx - 15 * K, cy - 18 * K], fill=(255, 255, 255, 190))
badge = badge.resize((W, H), Image.LANCZOS)

out = src.copy()
# the new badge covers the whole coin, outline included
out = Image.alpha_composite(out, badge)
out.save(os.path.join(ROOT, 'assets', 'energy_pill.png'), optimize=True)
print('assets/energy_pill.png', out.size)

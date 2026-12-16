"""Energy pill drawn from scratch in the style of assets/coin_pill.png (same size, navy
outline, white inside, round badge on the left), but with a clean, even frame so the bar
the game draws inside never meets a bump in the outline.
The bar area is x 94-256, y 25-63 of 273x89 (see .epill .eb in index.html).
Usage: py tools/make_energy_pill.py"""
import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, K = 273, 89, 4
NAVY = (21, 31, 90, 255)
img = Image.new('RGBA', (W * K, H * K), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
S = lambda *v: [x * K for x in v]

# pill body: soft navy drop shadow, navy outline, white inside
d.rounded_rectangle(S(58, 15, 270, 81), radius=33 * K, fill=(21, 31, 90, 150))
d.rounded_rectangle(S(58, 10, 270, 77), radius=33 * K, fill=NAVY)
# white inside with light shading at the bottom, both clipped to the inside's own shape
inner = Image.new('L', img.size, 0)
ImageDraw.Draw(inner).rounded_rectangle(S(63, 15, 265, 72), radius=28 * K, fill=255)
fill = Image.new('RGBA', img.size, (255, 255, 255, 255))
fd = ImageDraw.Draw(fill)
for y in range(62 * K, 73 * K):
    t = (y - 62 * K) / (10 * K)
    c = tuple(int(255 + (v - 255) * t) for v in (222, 232, 242)) + (255,)
    fd.line([(0, y), (img.width, y)], fill=c)
img.paste(fill, (0, 0), inner)

body = img.copy()

# coin pill: same clean body + the original gold coin (kept in assets/coin_badge.png)
cb = os.path.join(ROOT, 'assets', 'coin_badge.png')
if not os.path.exists(cb):
    old = Image.open(os.path.join(ROOT, 'assets', 'coin_pill.png')).convert('RGBA')
    m0 = Image.new('L', old.size, 0)
    ImageDraw.Draw(m0).ellipse([43 - 44, 44 - 44, 43 + 44, 44 + 44], fill=255)
    coin = Image.new('RGBA', old.size, (0, 0, 0, 0)); coin.paste(old, (0, 0), m0)
    coin.save(cb, optimize=True)
cp = body.resize((W, H), Image.LANCZOS)
cp = Image.alpha_composite(cp, Image.open(cb).convert('RGBA'))
cp.save(os.path.join(ROOT, 'assets', 'coin_pill.png'), optimize=True)

# badge
cx, cy, r = 43 * K, 44 * K, 42 * K
d.ellipse([cx - r, cy - r + 3 * K, cx + r, cy + r + 3 * K], fill=(21, 31, 90, 150))   # shadow
d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY)
r1 = r - 5 * K
grad = Image.new('RGBA', img.size, (0, 0, 0, 0))
gd = ImageDraw.Draw(grad)
for y in range(cy - r1, cy + r1):
    t = (y - (cy - r1)) / (2 * r1)
    gd.line([(0, y), (img.width, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip((120, 225, 255), (14, 120, 220))) + (255,))
m = Image.new('L', img.size, 0)
ImageDraw.Draw(m).ellipse([cx - r1, cy - r1, cx + r1, cy + r1], fill=255)
img.paste(grad, (0, 0), m)
r2 = r1 - 7 * K
d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], outline=(10, 95, 185, 255), width=3 * K)
pts = [(4, -30), (-17, 4), (-3, 4), (-8, 30), (17, -6), (3, -6), (9, -30)]
bolt = [(cx + x * K, cy + y * K) for x, y in pts]
d.polygon(bolt, fill=(255, 223, 27, 255), outline=NAVY)
d.line(bolt + [bolt[0]], fill=NAVY, width=int(3.2 * K), joint='curve')
d.line([(cx + 1 * K, cy - 23 * K), (cx - 9 * K, cy - 2 * K)], fill=(255, 250, 200, 255), width=3 * K)
d.ellipse([cx - 26 * K, cy - 27 * K, cx - 14 * K, cy - 17 * K], fill=(255, 255, 255, 190))

out = img.resize((W, H), Image.LANCZOS)
out.save(os.path.join(ROOT, 'assets', 'energy_pill.png'), optimize=True)
print('assets/energy_pill.png + coin_pill.png', out.size)

"""Energy pill in the same style as assets/coin_pill.png.
- The coin badge becomes an electric-blue badge with a yellow lightning bolt.
- The white inside of the pill becomes the empty bar track, so no white strip is left.
- assets/energy_mask.png is the exact shape of that inside: the game clips the yellow
  fill to it, so the fill reaches the frame on every side.
Usage: py tools/make_energy_pill.py"""
import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = Image.open(os.path.join(ROOT, 'assets', 'coin_pill.png')).convert('RGBA')
W, H = src.size
K = 4  # supersampling
NAVY = (21, 31, 90, 255)

# ---- inside of the pill -> track colour + mask
out = src.copy()
mask = Image.new('L', (W, H), 0)
px, mp = out.load(), mask.load()
TOP, BOT = (184, 199, 216), (214, 226, 238)   # track: darker at the top (inset look)
for y in range(H):
    for x in range(88, W):
        r, g, b, a = px[x, y]
        if a < 10: continue
        w = max(0.0, min(1.0, (min(r, g, b) - 30) / 225))   # 0 = navy outline, 1 = white inside
        if w <= 0: continue
        t = min(1.0, max(0.0, (y - 15) / 22))               # inner shadow fades in the top 22 px
        tr = tuple(int(TOP[i] + (BOT[i] - TOP[i]) * t) for i in range(3))
        px[x, y] = tuple(int(NAVY[i] * (1 - w) + tr[i] * w) for i in range(3)) + (a,)
        mp[x, y] = int(255 * w * a / 255)

# ---- badge
badge = Image.new('RGBA', (W * K, H * K), (0, 0, 0, 0))
d = ImageDraw.Draw(badge)
cx, cy, r = 43 * K, 44 * K, 44 * K          # coin centre/radius (with outline) measured from coin_pill.png
d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY)
r1 = r - 5 * K - K // 2
grad = Image.new('RGBA', badge.size, (0, 0, 0, 0))
gd = ImageDraw.Draw(grad)
for y in range(cy - r1, cy + r1):
    t = (y - (cy - r1)) / (2 * r1)
    c = tuple(int(a + (b - a) * t) for a, b in zip((120, 225, 255), (14, 120, 220))) + (255,)
    gd.line([(0, y), (badge.width, y)], fill=c)
m2 = Image.new('L', badge.size, 0)
ImageDraw.Draw(m2).ellipse([cx - r1, cy - r1, cx + r1, cy + r1], fill=255)
badge.paste(grad, (0, 0), m2)
r2 = r1 - 7 * K
d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], outline=(10, 95, 185, 255), width=3 * K)
pts = [(4, -30), (-17, 4), (-3, 4), (-8, 30), (17, -6), (3, -6), (9, -30)]
bolt = [(cx + x * K * 1.05, cy + y * K * 1.05) for x, y in pts]
d.polygon(bolt, fill=(255, 223, 27, 255), outline=NAVY)
d.line(bolt + [bolt[0]], fill=NAVY, width=int(3.2 * K), joint='curve')
d.line([(cx + 1 * K, cy - 24 * K), (cx - 9 * K, cy - 2 * K)], fill=(255, 250, 200, 255), width=3 * K)
d.ellipse([cx - 27 * K, cy - 28 * K, cx - 15 * K, cy - 18 * K], fill=(255, 255, 255, 190))
badge = badge.resize((W, H), Image.LANCZOS)

out = Image.alpha_composite(out, badge)
# the badge covers the left end of the inside: keep the mask off it
mask.paste(0, (0, 0, 88, H))
out.save(os.path.join(ROOT, 'assets', 'energy_pill.png'), optimize=True)
Image.merge('RGBA', (mask, mask, mask, mask)).save(os.path.join(ROOT, 'assets', 'energy_mask.png'), optimize=True)
xs = [x for x in range(W) for y in (44,) if mp[x, y] > 128]
print('energy_pill.png + energy_mask.png', (W, H), 'inside x', xs[0], '-', xs[-1])

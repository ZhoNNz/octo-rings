"""Octo Rings app icon. Builds a 1024 px master from the game's own octopus art,
then every size the Android APK, iPhone home screen and web manifest need.

Usage: py tools/make_icon.py [variant] [--preview out_dir]
variants: sea (default), sunny, coral
"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OCTO = os.path.join(ROOT, 'assets', 'octo_menu.png')
S = 1024

THEMES = {
    # centre colour, edge colour, ray colour, rim colour
    'sea':   ((88, 214, 255), (10, 92, 170), (255, 255, 255), (16, 34, 90)),
    'sunny': ((255, 236, 150), (36, 170, 220), (255, 255, 240), (16, 34, 90)),
    'coral': ((255, 196, 214), (120, 70, 200), (255, 240, 250), (40, 20, 80)),
}

def radial(size, c0, c1, cx=.5, cy=.42, r=.78):
    w = h = size
    img = Image.new('RGB', (w, h))
    px = img.load()
    for y in range(h):
        for x in range(w):
            d = math.hypot((x / w - cx), (y / h - cy)) / r
            t = min(1, d) ** 1.15
            px[x, y] = tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3))
    return img

def rays(size, color, n=7, alpha=46):
    layer = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ox, oy = size * .5, -size * .25
    for i in range(n):
        a = math.radians(62 + i * (56 / (n - 1)))
        spread = math.radians(3.2 if i % 2 else 2.2)
        L = size * 2
        p1 = (ox + math.cos(a - spread) * L, oy + math.sin(a - spread) * L)
        p2 = (ox + math.cos(a + spread) * L, oy + math.sin(a + spread) * L)
        d.polygon([(ox, oy), p1, p2], fill=color + (alpha,))
    # fade the rays out towards the bottom
    mask = Image.linear_gradient('L').resize((size, size)).point(lambda v: 255 - v)
    layer.putalpha(ImageChops.multiply(layer.getchannel('A'), mask))
    return layer.filter(ImageFilter.GaussianBlur(size * .012))

def bubble(d, cx, cy, r, w):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255, 210), width=max(2, int(w)))
    d.ellipse([cx - r * .55, cy - r * .6, cx - r * .15, cy - r * .2], fill=(255, 255, 255, 230))

def build(theme='sea'):
    c0, c1, rc, rim = THEMES[theme]
    bg = radial(S, c0, c1).convert('RGBA')
    bg.alpha_composite(rays(S, rc))
    # sand-coloured glow at the bottom
    glow = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([-S * .2, S * .78, S * 1.2, S * 1.5], fill=(255, 226, 160, 120))
    bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(S * .05)))

    octo = Image.open(OCTO).convert('RGBA')
    # crop to head, face and the ring tower: they stay readable at 48 px
    crop = octo.crop((60, -40, 900, 800))
    size = int(S * 0.98)
    crop = crop.resize((size, size), Image.LANCZOS)
    ox, oy = int(S * .5 - size * .5 - S * .005), int(S * .06)
    # soft shadow under the octopus
    sh = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    a = crop.getchannel('A').point(lambda v: int(v * .35))
    sh.paste(Image.new('RGBA', crop.size, (8, 30, 70, 255)), (ox + 10, oy + 22), a)
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(S * .02)))
    bg.alpha_composite(crop, (ox, oy))

    # bubbles on the left, rising
    d = ImageDraw.Draw(bg)
    for cx, cy, r in [(.13, .30, .045), (.2, .17, .028), (.1, .12, .018), (.86, .9, .03)]:
        bubble(d, S * cx, S * cy, S * r, S * .009)
    return bg

def rounded(img, radius=.225, rim=None, rim_w=0):
    """Square art with rounded corners (web/PWA, previews). Stores and launchers mask
    the full square themselves, so the APK and iPhone icons stay square."""
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, img.width - 1, img.height - 1], radius=int(img.width * radius), fill=255)
    out = Image.new('RGBA', img.size, (0, 0, 0, 0))
    out.paste(img, (0, 0), m)
    return out

def write_all(master):
    def save(im, rel, size):
        p = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        im.resize((size, size), Image.LANCZOS).save(p, optimize=True)
    flat = master.convert('RGB')
    save(flat, 'icon-512.png', 512)                  # web manifest + favicon
    save(flat, 'icon-180.png', 180)                  # iPhone home screen (iOS rounds it)
    save(flat, 'icon-192.png', 192)
    # Android legacy launcher icons
    for dens, px in {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}.items():
        save(flat, f'android/app/src/main/res/mipmap-{dens}/ic_launcher.png', px)

if __name__ == '__main__':
    args = sys.argv[1:]
    if '--preview' in args:
        out = args[args.index('--preview') + 1]
        os.makedirs(out, exist_ok=True)
        tiles = []
        for t in THEMES:
            m = build(t)
            m.save(os.path.join(out, f'icon_{t}.png'))
            tiles.append(rounded(m))
        sheet = Image.new('RGBA', (3 * 560 + 40, 760), (236, 242, 248, 255))
        for i, t in enumerate(tiles):
            sheet.alpha_composite(t.resize((520, 520), Image.LANCZOS), (20 + i * 560, 20))
            for j, px in enumerate((96, 64, 40)):  # how it reads at launcher sizes
                sheet.alpha_composite(t.resize((px, px), Image.LANCZOS), (40 + i * 560 + j * 150, 580 + (96 - px) // 2))
        sheet.save(os.path.join(out, 'icon_options.png'))
        print('preview written')
    else:
        theme = args[0] if args else 'sea'
        write_all(build(theme))
        print('icons written for', theme)

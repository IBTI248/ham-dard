"""Generate the Ham-Dard logo, app icons and splash image from assets/images/brain.png.

Run (needs Pillow; the ml venv has it):
    ../ml/.venv/bin/python scripts/make_brand_assets.py

Logo = the light-blue brain, a tilted orbit ring (behind the brain at the top, in front at the
bottom), a small four-point sparkle, and a soft glow. Everything is drawn at 2x and scaled down.
"""

import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "images"

BG = (11, 15, 20)  # #0B0F14, app background
BG_TOP = (20, 32, 48)  # lighter navy for the icon gradient
BLUE = (145, 197, 245)  # #91C5F5, primary
LIGHT = (180, 214, 247)  # #B4D6F7, gradient end

S = 2048  # working canvas (2x of 1024)


def brain_layer(width: int) -> tuple[Image.Image, Image.Image]:
    """Brain line art (recoloured light blue) and its filled silhouette, both RGBA/L at `width`."""
    src = Image.open(IMG / "brain.png").convert("RGBA")
    h = round(src.height * width / src.width)
    art = src.resize((width, h), Image.LANCZOS)
    # Silhouette: flood the outside of the outline, everything not reached is "inside the brain".
    solid = art.getchannel("A").point(lambda v: 255 if v > 60 else 0)
    pad = Image.new("L", (width + 4, h + 4), 0)
    pad.paste(solid, (2, 2))
    ImageDraw.floodfill(pad, (0, 0), 128)
    sil = pad.point(lambda v: 0 if v == 128 else 255).crop((2, 2, width + 2, h + 2))
    sil = sil.filter(ImageFilter.MaxFilter(5))
    return art, sil


def ellipse_points(cx, cy, rx, ry, tilt_deg, start, end, n=400):
    t = math.radians(tilt_deg)
    pts = []
    for i in range(n + 1):
        a = start + (end - start) * i / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + x * math.cos(t) - y * math.sin(t), cy + x * math.sin(t) + y * math.cos(t)))
    return pts


def sparkle(draw: ImageDraw.ImageDraw, cx, cy, r, fill):
    """Four-point star with concave sides."""
    pts = []
    for i in range(160):
        a = 2 * math.pi * i / 160
        rr = r * (0.26 + 0.74 * abs(math.cos(2 * a)) ** 3)  # long points on the axes, pinched between
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    draw.polygon(pts, fill=fill)


def heart_points(cx, cy, width, n=400):
    """Classic heart curve, `width` pixels wide, centred on (cx, cy)."""
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x, -y))
    k = width / 32
    oy = (max(p[1] for p in pts) + min(p[1] for p in pts)) / 2
    return [(cx + x * k, cy + (y - oy) * k) for x, y in pts]


def make_logo() -> Image.Image:
    """Transparent 1024x1024 logo, centred, with glow. Content sits roughly in the middle 80%."""
    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    art, sil = brain_layer(1180)
    bx, by = (S - art.width) // 2, (S - art.height) // 2 - 20
    cx, cy = S / 2, S / 2 + 40
    rx, ry, tilt, w = 860, 230, -14, 26

    # Orbit, back half (top arc): hidden where it passes behind the brain.
    back = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(back).line(ellipse_points(cx, cy, rx, ry, tilt, math.pi, 2 * math.pi), fill=BLUE + (255,), width=w, joint="curve")
    mask = Image.new("L", (S, S), 0)
    mask.paste(sil, (bx, by))
    back.putalpha(ImageChops.multiply(back.getchannel("A"), ImageChops.invert(mask)))

    # Orbit, front half (bottom arc): drawn over the brain.
    front = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(front).line(ellipse_points(cx, cy, rx, ry, tilt, 0, math.pi), fill=LIGHT + (255,), width=w, joint="curve")

    # Heart in the middle of the cerebrum: clear the folds inside (plus a small margin), then outline it.
    hx, hy, hw, hline = art.width * 0.475, art.height * 0.40, 380, 26
    heart = heart_points(hx, hy, hw)
    cut = Image.new("L", art.size, 0)
    cd = ImageDraw.Draw(cut)
    cd.polygon(heart, fill=255)
    cd.line(heart + [heart[0]], fill=255, width=hline + 40, joint="curve")
    art.putalpha(ImageChops.multiply(art.getchannel("A"), ImageChops.invert(cut)))
    ImageDraw.Draw(art).line(heart + [heart[0]], fill=LIGHT + (255,), width=hline, joint="curve")

    lines = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    lines.alpha_composite(back)
    lines.alpha_composite(art, (bx, by))
    lines.alpha_composite(front)
    sd = ImageDraw.Draw(lines)
    sparkle(sd, S * 0.80, S * 0.22, 92, LIGHT + (255,))
    sparkle(sd, S * 0.86, S * 0.31, 34, BLUE + (220,))

    # Glow: blurred copy underneath, twice (wide soft + tight bright).
    glow_wide = lines.filter(ImageFilter.GaussianBlur(70))
    glow_tight = lines.filter(ImageFilter.GaussianBlur(18))
    for g, k in ((glow_wide, 0.9), (glow_tight, 0.7)):
        g.putalpha(g.getchannel("A").point(lambda v, k=k: min(255, round(v * k))))
        canvas.alpha_composite(g)
    canvas.alpha_composite(lines)
    return canvas.resize((1024, 1024), Image.LANCZOS)


def gradient_bg(size: int) -> Image.Image:
    """Navy radial-ish gradient: lighter in the middle-top, app background at the edges."""
    img = Image.new("RGB", (size, size), BG)
    px = img.load()
    for y in range(size):
        for x in range(size):
            d = math.hypot((x - size * 0.5) / size, (y - size * 0.42) / size) / 0.7
            d = min(1.0, d)
            px[x, y] = tuple(round(BG_TOP[i] * (1 - d) + BG[i] * d) for i in range(3))
    return img


def main():
    logo = make_logo()
    logo.save(IMG / "logo.png", optimize=True)

    # Splash: just the logo; app.json puts it on the #0B0F14 background.
    logo.save(IMG / "splash-icon.png", optimize=True)

    # App icon (iOS + fallback): logo at ~78% on the navy gradient.
    bg = gradient_bg(256).resize((1024, 1024), Image.BICUBIC).convert("RGBA")
    icon = bg.copy()
    small = logo.resize((860, 860), Image.LANCZOS)
    icon.alpha_composite(small, (82, 92))
    icon.convert("RGB").save(IMG / "icon.png", optimize=True)

    # Android adaptive icon: foreground must sit in the centre 66% safe zone.
    fg = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    fg.alpha_composite(logo.resize((640, 640), Image.LANCZOS), (192, 200))
    fg.save(IMG / "android-icon-foreground.png", optimize=True)
    bg.convert("RGB").save(IMG / "android-icon-background.png", optimize=True)
    mono = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    a = fg.getchannel("A").point(lambda v: 255 if v > 110 else 0)
    mono.paste((255, 255, 255, 255), mask=a)
    mono.save(IMG / "android-icon-monochrome.png", optimize=True)

    # Web favicon.
    icon.resize((48, 48), Image.LANCZOS).convert("RGB").save(IMG / "favicon.png", optimize=True)
    print("wrote logo, splash, icon, adaptive icon, favicon to", IMG)


if __name__ == "__main__":
    main()

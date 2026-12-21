import sys
# Regenerates the app icons and TV images from one square artwork (1254 px or more).
# Usage: python3 scripts/make-app-icons.py <artwork.png> <repo root> <banner preview.png>  (needs Pillow)
from PIL import Image, ImageDraw, ImageFilter
src_path, repo = sys.argv[1], sys.argv[2]
A = f"{repo}/assets"
src = Image.open(src_path).convert("RGB")
NAVY = (11, 18, 96)

def save(img, path):
    img.save(f"{A}/{path}", optimize=True)

def cover(img, w, h):
    s = max(w / img.width, h / img.height)
    r = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x, y = (r.width - w) // 2, (r.height - h) // 2
    return r.crop((x, y, x + w, y + h))

def rounded(img, radius_ratio=0.22):
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius=round(img.width * radius_ratio), fill=255)
    out = img.convert("RGBA"); out.putalpha(mask); return out

# App icon (iOS / web / fallback): the whole illustration.
save(src.resize((1024, 1024), Image.LANCZOS), "images/icon.png")

# Android adaptive icon: the illustration is the background layer, the launcher
# mask keeps its centre (the question mark); the foreground layer is empty.
save(src.resize((1024, 1024), Image.LANCZOS), "images/adaptive-icon-background.png")
save(Image.new("RGBA", (1024, 1024), (0, 0, 0, 0)), "images/adaptive-icon-foreground.png")

# Favicon: tight crop on the question mark, rounded corners.
qmark = src.crop((150, 110, 1104, 1064))
save(rounded(qmark.resize((64, 64), Image.LANCZOS)), "images/favicon.png")

# Apple TV icons (5:3): question mark centred, sides filled with a blurred copy.
def tv_icon(w, h):
    # Radial glow in the artwork's own blues, so the sides continue its background.
    bg = Image.new("RGB", (w, h))
    px = bg.load()
    inner, outer = (70, 150, 255), (20, 40, 170)
    for y in range(h):
        for x in range(w):
            t = min(1.0, ((x - w / 2) ** 2 / (w / 2) ** 2 + (y - h / 2) ** 2 / (h / 1.2) ** 2) ** 0.5)
            px[x, y] = tuple(round(inner[i] + (outer[i] - inner[i]) * t) for i in range(3))
    fg = cover(src.crop((0, 60, 1254, 1194)), round(h * 1254 / 1134), h)
    fg = rounded(fg, 0.0)
    feather = Image.new("L", fg.size, 255)
    d = ImageDraw.Draw(feather)
    edge = fg.width // 12
    for i in range(edge):
        a = round(255 * i / edge)
        d.line((i, 0, i, fg.height), fill=a)
        d.line((fg.width - 1 - i, 0, fg.width - 1 - i, fg.height), fill=a)
    fg.putalpha(feather)
    bg.paste(fg, ((w - fg.width) // 2, 0), fg)
    return bg
for name, (w, h) in {"appletv-icon": (1280, 768), "appletv-icon-small": (400, 240), "appletv-icon-small-2x": (800, 480)}.items():
    save(tv_icon(w, h), f"images/tv/{name}.png")

# Android TV banner (320x180): icon + existing wordmark on the theme collage.
W, H = 1280, 720
banner = cover(Image.open(f"{A}/splash/background.jpg").convert("RGB"), W, H)
banner = Image.blend(banner, Image.new("RGB", (W, H), NAVY), 0.45)
icon = rounded(src.resize((500, 500), Image.LANCZOS))
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(shadow).rounded_rectangle((70, 126, 580, 636), radius=110, fill=(0, 0, 0, 150))
banner.paste(shadow.filter(ImageFilter.GaussianBlur(18)), (0, 0), shadow.filter(ImageFilter.GaussianBlur(18)))
banner.paste(icon, (70, 110), icon)
logo = Image.open(f"{A}/splash/logo.png").convert("RGBA")
lw = 620
logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
banner.paste(logo, (W - lw - 40, (H - logo.height) // 2), logo)
save(banner.resize((320, 180), Image.LANCZOS), "images/tv/android-banner.png")
banner.save(sys.argv[3])

import sys
# Regenerates the app icons from one square artwork (1254 px or more).
# Usage: python3 scripts/make-app-icons.py <artwork.png> <repo root>  (needs Pillow)
from PIL import Image, ImageDraw
src_path, repo = sys.argv[1], sys.argv[2]
A = f"{repo}/assets"
src = Image.open(src_path).convert("RGB")

def save(img, path):
    img.save(f"{A}/{path}", optimize=True)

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

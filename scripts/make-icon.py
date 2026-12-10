# Draws the app icon as a 1024 px PNG; `npx tauri icon` then writes every
# size Tauri needs.
#   python3 scripts/make-icon.py app-icon.png
#   npx tauri icon app-icon.png -o src-tauri/icons
#
# A dark window tile with a title bar, and the terminal prompt ">_" in a
# glowing cyan-to-violet neon gradient.
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter

S = 4  # supersampling
W = 1024 * S
U = lambda v: int(v * S)

CYAN = (34, 211, 238)
VIOLET = (139, 92, 246)
TILE = (80, 80, 944, 944)
RADIUS = 210


def lerp(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def diagonal(c0, c1):
    """A gradient from c0 (top left) to c1 (bottom right)."""
    small = Image.new('RGB', (64, 64))
    for y in range(64):
        for x in range(64):
            small.putpixel((x, y), lerp(c0, c1, (x + y) / 126))
    return small.resize((W, W), Image.BICUBIC).convert('RGBA')


def tile_mask():
    m = Image.new('L', (W, W), 0)
    ImageDraw.Draw(m).rounded_rectangle([U(v) for v in TILE], U(RADIUS), fill=255)
    return m


img = Image.new('RGBA', (W, W), (0, 0, 0, 0))
mask = tile_mask()

# Drop shadow.
shadow = Image.new('RGBA', (W, W), (0, 0, 0, 0))
ImageDraw.Draw(shadow).rounded_rectangle([U(TILE[0]), U(TILE[1] + 24), U(TILE[2]), U(TILE[3] + 24)], U(RADIUS), fill=(0, 0, 20, 150))
img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(U(26))))


# The tile: a dark window with a title bar and its three buttons.
tile = Image.new('RGBA', (W, W), (0, 0, 0, 0))
d = ImageDraw.Draw(tile)
d.rounded_rectangle([U(v) for v in TILE], U(RADIUS), fill=(30, 34, 44, 255))
d.rectangle((U(80), U(80), U(944), U(250)), fill=(48, 54, 68, 255))
tile.putalpha(ImageChops.multiply(tile.getchannel('A'), mask))
img.alpha_composite(tile)
d = ImageDraw.Draw(img)
for i, c in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
    x, r = 210 + i * 82, 27
    d.ellipse((U(x - r), U(165 - r), U(x + r), U(165 + r)), fill=c)

# The prompt ">_" as a mask, filled with the gradient, with a glow behind.
glyph = Image.new('L', (W, W), 0)
g = ImageDraw.Draw(glyph)
chev = [(U(270), U(400)), (U(450), U(567)), (U(270), U(734))]
g.line(chev, fill=255, width=U(84), joint='curve')
for x, y in (chev[0], chev[2]):
    r = U(42)
    g.ellipse((x - r, y - r, x + r, y + r), fill=255)
g.rounded_rectangle((U(510), U(685), U(760), U(767)), U(41), fill=255)

grad = diagonal(CYAN, VIOLET)
for blur, alpha in ((60, 0.9), (22, 0.8)):
    glow = grad.copy()
    glow.putalpha(glyph.filter(ImageFilter.GaussianBlur(U(blur))).point(lambda a: int(a * alpha)))
    img.alpha_composite(glow)
solid = grad.copy()
solid.putalpha(glyph)
img.alpha_composite(solid)
# A bright core so it reads at small sizes.
core = Image.new('RGBA', (W, W), (255, 255, 255, 0))
core.putalpha(glyph.filter(ImageFilter.MinFilter(U(11) | 1)).filter(ImageFilter.MinFilter(U(11) | 1)).filter(ImageFilter.GaussianBlur(U(10))).point(lambda a: int(a * 0.55)))
img.alpha_composite(core)

img.resize((1024, 1024), Image.LANCZOS).save(sys.argv[1] if len(sys.argv) > 1 else 'app-icon.png')

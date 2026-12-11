# Draws the app icon as a 1024 px PNG; `npx tauri icon` then writes every
# size Tauri needs.
#   python3 scripts/make-icon.py app-icon.png
#   npx tauri icon app-icon.png -o src-tauri/icons
#
# Winky: a dark window tile with a title bar, and the terminal prompt ">_"
# as a winking face in a glowing cyan-to-violet neon gradient.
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

# The prompt ">_" as a winking face: ">" is the closed (winking) eye, a
# round open eye beside it, and "_" curls up at the end into a smirk.
glyph = Image.new('L', (W, W), 0)
g = ImageDraw.Draw(glyph)


def dot(x, y, r):
    g.ellipse((U(x - r), U(y - r), U(x + r), U(y + r)), fill=255)


# ">" — the winking eye.
chev = [(250, 395), (420, 505), (250, 615)]
g.line([(U(x), U(y)) for x, y in chev], fill=255, width=U(74), joint='curve')
for x, y in (chev[0], chev[2]):
    dot(x, y, 37)
# The open eye.
dot(660, 505, 78)
# "_" — the cursor, turning up at the right into a smirk: a straight bar,
# then a smooth curve (a quadratic Bezier), drawn as round-capped strokes.
def stroke(points, width):
    pts = [(U(x), U(y)) for x, y in points]
    g.line(pts, fill=255, width=U(width), joint='curve')
    for x, y in points:
        dot(x, y, width / 2)


curve = []
(x0, y0), (cx, cy), (x1, y1) = (560, 745), (700, 745), (748, 672)
for i in range(41):
    t = i / 40
    curve.append(((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1,
                  (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1))
stroke([(330, 745)] + curve, 74)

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
# A catch-light in the open eye makes the wink read at a glance.
d = ImageDraw.Draw(img)
d.ellipse((U(672), U(452), U(712), U(492)), fill=(255, 255, 255, 235))

img.resize((1024, 1024), Image.LANCZOS).save(sys.argv[1] if len(sys.argv) > 1 else 'app-icon.png')

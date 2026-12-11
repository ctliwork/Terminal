# Draws the app icon as a 1024 px PNG; `npx tauri icon` then writes every
# size Tauri needs.
#   python3 scripts/make-icon.py app-icon.png
#   npx tauri icon app-icon.png -o src-tauri/icons
#   python3 scripts/make-icon.py small.png --small   (taskbar sizes, see below)
#   python3 scripts/make-icon.py --ico src-tauri/icons app-icon.png small.png
#
# Winky: a dark tile filling the icon, and the terminal prompt ">_"
# as a winking face in a glowing cyan-to-violet neon gradient.
import sys
# --small: the taskbar and title-bar sizes (16-48 px): a bigger, bolder face
# with no glow, which would only blur at that size.
SMALL = '--small' in sys.argv
from PIL import Image, ImageChops, ImageDraw, ImageFilter

if '--ico' in sys.argv:
    # Rebuild icon.ico and the small PNGs: 16-48 px from the small drawing.
    out, big, small = [a for a in sys.argv[1:] if a != '--ico']
    big, small = Image.open(big).convert('RGBA'), Image.open(small).convert('RGBA')
    pick = lambda n: (small if n <= 48 else big).resize((n, n), Image.LANCZOS)
    pick(32).save(f'{out}/32x32.png')
    pick(256).save(f'{out}/icon.ico', sizes=[(n, n) for n in (16, 20, 24, 32, 40, 48, 64, 256)],
                   append_images=[pick(n) for n in (16, 20, 24, 32, 40, 48, 64)])
    sys.exit()

S = 4  # supersampling
W = 1024 * S
U = lambda v: int(v * S)

CYAN = (34, 211, 238)
VIOLET = (139, 92, 246)
TILE = (24, 24, 1000, 1000)
RADIUS = 220
# The face is drawn in its original 1024 grid and scaled up by K around its
# centre, so it fills the tile and reads at taskbar size.
K = 1.38 if SMALL else 1.32
BOLD = 1.3 if SMALL else 1.0
FC = (500, 570)
F = lambda x, y: ((x - FC[0]) * K + 512, (y - FC[1]) * K + 500)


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

# The tile: a dark window; it fills the icon, as taskbar icons do.
tile = Image.new('RGBA', (W, W), (0, 0, 0, 0))
d = ImageDraw.Draw(tile)
d.rounded_rectangle([U(v) for v in TILE], U(RADIUS), fill=(34, 39, 52, 255))
tile.putalpha(ImageChops.multiply(tile.getchannel('A'), mask))
img.alpha_composite(tile)
# A bright cyan-to-violet rim, so the tile stands out on a dark taskbar;
# thicker in the small drawing, where it is only a pixel or two.
RIM = 40 if SMALL else 18
inner = Image.new('L', (W, W), 0)
ImageDraw.Draw(inner).rounded_rectangle([U(TILE[0] + RIM), U(TILE[1] + RIM), U(TILE[2] - RIM), U(TILE[3] - RIM)], U(RADIUS - RIM), fill=255)
rim = diagonal((103, 232, 249), (167, 139, 250))
rim.putalpha(ImageChops.subtract(mask, inner))
img.alpha_composite(rim)

# The prompt ">_" as a winking face: ">" is the closed (winking) eye, a
# round open eye beside it, and "_" curls up at the end into a smirk.
glyph = Image.new('L', (W, W), 0)
g = ImageDraw.Draw(glyph)


def dot(x, y, r):
    x, y = F(x, y)
    r *= K
    g.ellipse((U(x - r), U(y - r), U(x + r), U(y + r)), fill=255)


# ">" — the winking eye.
chev = [(250, 395), (420, 505), (250, 615)]
g.line([(U(a), U(b)) for a, b in (F(x, y) for x, y in chev)], fill=255, width=U(74 * K * BOLD), joint='curve')
for x, y in (chev[0], chev[2]):
    dot(x, y, 37 * BOLD)
# The open eye.
dot(660, 505, 78 * (1.15 if SMALL else 1))
# "_" — the cursor, turning up at the right into a smirk: a straight bar,
# then a smooth curve (a quadratic Bezier), drawn as round-capped strokes.
def stroke(points, width):
    pts = [(U(a), U(b)) for a, b in (F(x, y) for x, y in points)]
    g.line(pts, fill=255, width=U(width * K * BOLD), joint='curve')
    for x, y in points:
        dot(x, y, width * BOLD / 2)


curve = []
(x0, y0), (cx, cy), (x1, y1) = (560, 745), (700, 745), (748, 672)
for i in range(41):
    t = i / 40
    curve.append(((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1,
                  (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1))
stroke([(330, 745)] + curve, 74)

grad = diagonal(CYAN, VIOLET)
for blur, alpha in (() if SMALL else ((50, 0.8), (18, 0.8))):
    glow = grad.copy()
    glow.putalpha(glyph.filter(ImageFilter.GaussianBlur(U(blur))).point(lambda a: int(a * alpha)))
    img.alpha_composite(glow)
solid = grad.copy()
solid.putalpha(glyph)
img.alpha_composite(solid)
# A bright core so it reads at small sizes.
core = Image.new('RGBA', (W, W), (255, 255, 255, 0))
core.putalpha(Image.new('L', (W, W), 0) if SMALL else glyph.filter(ImageFilter.MinFilter(U(11) | 1)).filter(ImageFilter.MinFilter(U(11) | 1)).filter(ImageFilter.GaussianBlur(U(10))).point(lambda a: int(a * 0.3)))
img.alpha_composite(core)
# A catch-light in the open eye makes the wink read at a glance.
d = ImageDraw.Draw(img)
(ax, ay), (bx, by) = F(672, 452), F(712, 492)
if not SMALL:
    d.ellipse((U(ax), U(ay), U(bx), U(by)), fill=(255, 255, 255, 235))

args = [a for a in sys.argv[1:] if not a.startswith('--')]
img.resize((1024, 1024), Image.LANCZOS).save(args[0] if args else 'app-icon.png')

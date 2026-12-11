# Draws the app icon as a 1024 px PNG; `npx tauri icon` then writes every
# size Tauri needs.
#   python3 scripts/make-icon.py app-icon.png
#   npx tauri icon app-icon.png -o src-tauri/icons
#   python3 scripts/make-icon.py small.png --small   (taskbar sizes, see below)
#   python3 scripts/make-icon.py --ico src-tauri/icons app-icon.png small.png
#
# Winky: a cyan-to-violet tile filling the icon, and the terminal prompt ">_"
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

TILE_C0 = (34, 211, 238)  # cyan, top left
TILE_C1 = (124, 58, 237)  # violet, bottom right
FACE = (255, 255, 255)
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

# The tile: a cyan-to-violet gradient filling the icon, as taskbar icons do,
# with a soft sheen across its top.
tile = diagonal(TILE_C0, TILE_C1)
tile.putalpha(mask)
img.alpha_composite(tile)
sheen = Image.new('L', (W, W), 0)
ImageDraw.Draw(sheen).ellipse((U(-200), U(-620), U(1224), U(430)), fill=46)
light = Image.new('RGBA', (W, W), (255, 255, 255, 0))
light.putalpha(ImageChops.multiply(sheen.filter(ImageFilter.GaussianBlur(U(110))), mask))
img.alpha_composite(light)

# The prompt ">_" as a winking face: ">" is the closed (winking) eye, a
# round open eye beside it, and "_" curls up at the end into a smirk.
glyph = Image.new('L', (W, W), 0)
g = ImageDraw.Draw(glyph)


def dot(x, y, r):
    x, y = F(x, y)
    r *= K
    g.ellipse((U(x - r), U(y - r), U(x + r), U(y + r)), fill=255)


# ">" — the winking eye.
chev = [(255, 365), (425, 475), (255, 585)]
g.line([(U(a), U(b)) for a, b in (F(x, y) for x, y in chev)], fill=255, width=U(74 * K * BOLD), joint='curve')
for x, y in (chev[0], chev[2]):
    dot(x, y, 37 * BOLD)
# The open eye.
dot(665, 475, 78 * (1.15 if SMALL else 1))
# "_" — the cursor, turning up at the right into a smirk: a straight bar,
# then a smooth curve (a quadratic Bezier), drawn as round-capped strokes.
def stroke(points, width):
    pts = [(U(a), U(b)) for a, b in (F(x, y) for x, y in points)]
    g.line(pts, fill=255, width=U(width * K * BOLD), joint='curve')
    for x, y in points:
        dot(x, y, width * BOLD / 2)


def bezier(*pts, n=48):
    """Points along a Bezier curve through control points `pts`."""
    out = []
    for i in range(n + 1):
        t = i / n
        p = list(pts)
        while len(p) > 1:
            p = [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1]) for a, b in zip(p, p[1:])]
        out.append(p[0])
    return out


MOUTH = {
    'old': [(330, 745)] + bezier((560, 745), (700, 745), (748, 672)),
    'a': bezier((350, 705), (520, 800), (735, 675)),
    'b': bezier((300, 705), (380, 810), (620, 815), (705, 695)),
    'c': bezier((380, 720), (520, 760), (640, 760), (740, 700)),
}
import os
stroke(MOUTH[os.environ.get('MOUTH', 'b')], 74)  # MOUTH=a|b|c|old to compare

# Centre the face in the tile, whatever the shapes above add up to.
box = glyph.getbbox()
glyph = ImageChops.offset(glyph, W // 2 - (box[0] + box[2]) // 2, W // 2 - (box[1] + box[3]) // 2)

# The face in white, over a soft shadow so it lifts off the gradient.
shadow = Image.new('RGBA', (W, W), (40, 10, 90, 0))
shadow.putalpha(glyph.filter(ImageFilter.GaussianBlur(U(6 if SMALL else 18))).point(lambda a: int(a * (0.35 if SMALL else 0.45))))
img.alpha_composite(shadow, (0, U(4 if SMALL else 12)))
face = Image.new('RGBA', (W, W), FACE)
face.putalpha(glyph)
img.alpha_composite(face)
args = [a for a in sys.argv[1:] if not a.startswith('--')]
img.resize((1024, 1024), Image.LANCZOS).save(args[0] if args else 'app-icon.png')

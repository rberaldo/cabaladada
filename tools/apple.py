#!/usr/bin/env python3
"""Draw Eris's apple: the hidden home-page easter egg and the favicon.

1980s pixel art: terracotta clay, a black panel with a golden kappa (kallisti),
a MacPaint-style 50% dither on the shadow side, a phosphor-green leaf.

Writes, relative to the repo root:
  _includes/apple.svg                 home page, 24x27 pixels (sized by CSS)
  favicon.svg                         favicon, 16x16 pixels
  assets/images/favicon.png           32x32 fallback favicon
  assets/images/apple-touch-icon.png  180x180 iPhone home-screen icon

Usage: python3 tools/apple.py [--preview DIR]
  --preview DIR  also save 16x enlargements (apple-px.png, favicon-px.png) to DIR
Needs Pillow (pip install pillow). Edit the pixels in draw() calls below.
"""
import argparse, pathlib
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
ap.add_argument("--preview", metavar="DIR", type=pathlib.Path)
args = ap.parse_args()
REPO = pathlib.Path(__file__).resolve().parent.parent
C = {'o': '#e8742f', 'w': '#fff4d6', 'k': '#ffcc33', 'g': '#1fe600', 's': '#c0601f'}
KAPPA = ['#   #', '#  # ', '###  ', '#  # ', '#   #']
segs = [((50,30),(38,22),(14,22),(10,48)), ((10,48),(6,74),(26,104),(42,102)), ((42,102),(46,101),(48,99),(50,99)),
        ((50,99),(52,99),(54,101),(58,102)), ((58,102),(74,104),(94,74),(90,48)), ((90,48),(86,22),(62,22),(50,30))]
def bez(p, t): return tuple((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t*t*c + t**3*d for a, b, c, d in zip(*p))
PTS = [bez(s, i / 40) for s in segs for i in range(40)]

def draw(W, H, TOP, panel, stem, leaf, highlight=None, dither=True):
    R = 10
    mask = Image.new('L', (W * R, H * R))
    ImageDraw.Draw(mask).polygon([((x - 6) * W / 88 * R, ((y - 22) * (H - TOP) / 82 + TOP) * R) for x, y in PTS], fill=255)
    def body(x, y):
        if not (0 <= x < W and 0 <= y < H): return False
        return sum(mask.crop((x * R, y * R, x * R + R, y * R + R)).getdata()) / (R * R * 255) > .5
    g = [['o' if body(x, y) else '.' for x in range(W)] for y in range(H)]
    if dither:  # shadow crescent, lower right
        for y in range(H):
            for x in range(W):
                if g[y][x] == 'o' and not body(x + 2, y + 1) and (x + y) % 2: g[y][x] = '.'
    def put(x0, y0, rows, ch, only_body=True):
        for dy, r in enumerate(rows):
            for dx, c in enumerate(r):
                x, y = x0 + dx, y0 + dy
                if c != ' ' and 0 <= x < W and 0 <= y < H and (body(x, y) or not only_body):
                    g[y][x] = '.' if c == '_' else ch
    px, py = panel
    put(px, py, ['_' * 7] * 7, '.')
    put(px + 1, py + 1, KAPPA, 'k', only_body=False)
    if highlight: put(*highlight, 'w')
    put(*stem, 's', only_body=False)
    put(*leaf, 'g', only_body=False)
    return g

def svg(g, cls=''):
    H, W = len(g), len(g[0]); paths = {}
    for y in range(H):
        for x in range(W):
            if g[y][x] != '.': paths.setdefault(C[g[y][x]], []).append(f'M{x} {y}h1v1h-1z')
    attrs = f' class="{cls}"' if cls else ' xmlns="http://www.w3.org/2000/svg"'
    extra = ' aria-hidden="true" focusable="false"' if cls else ''
    return (f'<svg{attrs} viewBox="0 0 {W} {H}" shape-rendering="crispEdges"{extra}>'
            + ''.join(f'<path fill="{c}" d="{"".join(d)}" />' for c, d in paths.items()) + '</svg>\n')

def png(g, scale, bg=None, pad=0):
    H, W = len(g), len(g[0])
    im = Image.new('RGBA', (W + 2 * pad, H + 2 * pad), bg or (0, 0, 0, 0))
    for y in range(H):
        for x in range(W):
            if g[y][x] != '.': im.putpixel((x + pad, y + pad), tuple(int(C[g[y][x]][i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)

big = draw(24, 27, 4, panel=(9, 13), highlight=(3, 5, ['   ##', ' ##  ', '#    ']),
           stem=(11, 0, ['  #', '  #', ' # ', ' # ', ' # ', ' # ']),
           leaf=(13, 0, ['    ###', '  #####', ' ####  ', '##     ']))
(REPO / '_includes/apple.svg').write_text(svg(big, 'apple'))

ico = draw(16, 16, 3, panel=(4, 7), stem=(7, 0, [' #', ' #', '# ', '# ']), leaf=(9, 0, ['  ##', '####', '##  ']), dither=False)
ico[4][2] = ico[4][13] = '.'; ico[4][7] = 's'; ico[4][8] = '.'  # round the shoulders, sink the stem
ico[15] = list('.....oooooo.....')
(REPO / 'favicon.svg').write_text(svg(ico))
png(ico, 2).save(REPO / 'assets/images/favicon.png')
png(ico, 10, (7, 10, 7, 255), pad=1).save(REPO / 'assets/images/apple-touch-icon.png')  # 180×180, opaque for iOS
if args.preview:
    args.preview.mkdir(parents=True, exist_ok=True)
    png(big, 16, (7, 10, 7, 255)).save(args.preview / 'apple-px.png')
    png(ico, 16, (7, 10, 7, 255)).save(args.preview / 'favicon-px.png')
for g in (big, ico): print('\n'.join(''.join(r) for r in g), '\n')

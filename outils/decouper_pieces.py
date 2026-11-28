# Découpe une planche Gemini (grille cols x lignes, fond blanc) en pièces détourées.
# usage: python decouper_pieces.py planche.png dossier_sortie cols lignes cle1,cle2,... [taille_max]
import sys, os
from collections import deque
from PIL import Image, ImageFilter

src, out_dir, cols, rows, cles = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5].split(',')
tmax = int(sys.argv[6]) if len(sys.argv) > 6 else 384
os.makedirs(out_dir, exist_ok=True)
im = Image.open(src).convert('RGB')
W, H = im.size

def fond(p):
    r, g, b = p
    return min(r, g, b) > 225 and max(r, g, b) - min(r, g, b) < 20

def detourer(cell):
    w, h = cell.size
    px = cell.load()
    masque = Image.new('L', (w, h), 255)
    m = masque.load()
    vu = bytearray(w * h)
    q = deque()
    for x in range(w):
        q.append((x, 0)); q.append((x, h - 1))
    for y in range(h):
        q.append((0, y)); q.append((w - 1, y))
    while q:
        x, y = q.popleft()
        if x < 0 or y < 0 or x >= w or y >= h or vu[y * w + x]:
            continue
        vu[y * w + x] = 1
        if not fond(px[x, y]):
            continue
        m[x, y] = 0
        q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    masque = masque.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))
    o = cell.convert('RGBA'); o.putalpha(masque)
    bb = masque.point(lambda v: 255 if v > 40 else 0).getbbox()
    if bb:
        o = o.crop(bb)
    s = min(1, tmax / max(o.size))
    return o.resize((max(1, round(o.width * s)), max(1, round(o.height * s))), Image.LANCZOS)

n = 0
for r in range(rows):
    for c in range(cols):
        if n >= len(cles):
            break
        cle = cles[n]; n += 1
        if cle == '-':
            continue
        box = (round(c * W / cols) + 3, round(r * H / rows) + 3, round((c + 1) * W / cols) - 3, round((r + 1) * H / rows) - 3)
        p = detourer(im.crop(box))
        p.save(os.path.join(out_dir, cle + '.webp'), 'WEBP', quality=90)
        print(cle, p.size)

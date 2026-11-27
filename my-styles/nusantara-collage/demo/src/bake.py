"""Nusantara Archive Collage · test film "Sebutir Pala": bakes every paper part into parts/*.png + parts/manifest.json.
Old-paper table, torn colour papers (sogan / indigo / cream), cut-outs from the archive prints in raw/ (Banda map c. 1623,
Hollar's Indiaman 1647, the 1599 nutmeg plate), typewriter slips, ransom letters, the VOC seal and the title slip.
Techniques from Vintage Engraving Collage (collage_lib.py is copied from it, MIT). Fixed seeds: deterministic.
Run:  $LIB/.venv/bin/python src/bake.py   (from demo/)
"""
import sys, os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import collage_lib as cl
from collage_lib import fbm, torn, paper_texture, poly_mask, ellipse_mask

RAW = os.path.join(ROOT, 'raw')
OUT = os.environ.get('PARTS_DIR', os.path.join(ROOT, 'parts'))
FONTS = os.path.join(ROOT, 'fonts')
os.makedirs(OUT, exist_ok=True)
B = 1.5
BG_B = 1.25
W, H = 1080, 1920

# ---------- Palette (STYLE.md §3) ----------
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
PAPER = hexc('#E9DCC0'); CARD = hexc('#F5ECD8'); INK = hexc('#231A14')
SOGAN = hexc('#8A5A2B'); BATA = hexc('#B5432F'); NILA = hexc('#2E4A6B')
if os.environ.get('PALETTE') == 'base':      # the base style's palette (Vintage Engraving Collage), for styleframe-vs-base.jpg only
    PAPER = hexc('#ECDFC2'); CARD = hexc('#F6EEDB'); INK = hexc('#221C17'); SOGAN = hexc('#E1AB3B'); BATA = hexc('#C65F3A'); NILA = hexc('#2F7F7A')
NEWS = hexc('#E4DCCB')
cl.PAPER, cl.PAPER_HI, cl.INK = PAPER, CARD, INK
M = {}
font = lambda f, s: ImageFont.truetype(os.path.join(FONTS, f), int(s))
CP, CPB = 'CourierPrime-Regular.ttf', 'CourierPrime-Bold.ttf'
FELL, FELLI, FELLSC = 'IMFeENrm28P.ttf', 'IMFeENit28P.ttf', 'IMFeENsc28P.ttf'


def save(name, rgb, alpha, **meta):
    a = np.clip(alpha, 0, 1)
    ys, xs = np.nonzero(a > 0.004)
    y0, y1, x0, x1 = max(0, ys.min() - 2), min(a.shape[0], ys.max() + 3), max(0, xs.min() - 2), min(a.shape[1], xs.max() + 3)
    im = np.dstack([np.clip(rgb, 0, 255), a * 255])[y0:y1, x0:x1].astype(np.uint8)
    Image.fromarray(im, 'RGBA').save(os.path.join(OUT, name + '.png'), compress_level=3)
    m = dict(w=int(x1 - x0), h=int(y1 - y0), crop=[int(x0), int(y0)], **meta)
    M[name] = m
    return m


def tear_sprite(mask, color, seed, rough, mottle=0.06):
    body, fr = torn(mask, rough=rough, seed=seed)
    h, w = mask.shape
    t = 1 + mottle * fbm(h, w, scales=(3 * B, 12 * B, 40 * B), weights=(0.3, 0.4, 0.3), seed=seed + 11)
    col = color[None, None, :] * t[..., None]
    a = np.maximum(body, fr * 0.92)
    w_ = np.clip(fr * 0.92 - body, 0, 1) / np.maximum(a, 1e-6)
    col = col * (1 - w_[..., None]) + CARD * 1.01 * w_[..., None]
    return col, a


# ---------- 1) Old-paper table ----------
def bake_paper():
    w, h = int((W + 54) * BG_B), int((H + 96) * BG_B)
    tex = paper_texture(h, w, seed=1, fibers=1400)
    tex = 1 + (tex - 1) * 0.75
    Image.fromarray(np.clip(PAPER[None, None, :] * tex[..., None], 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'paper.jpg'), quality=93)
    M['paper'] = dict(w=w, h=h, x=-27, y=-48, scale=BG_B)


# ---------- 2) Torn colour papers (world coordinates) ----------
def flat(name, poly=None, ell=None, color=None, seed=0, rough=4, mottle=0.06):
    if poly is not None:
        xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    else:
        cx, cy, r = ell; xs = [cx - r, cx + r]; ys = [cy - r, cy + r]
    pad = 30
    X0, Y0 = min(xs) - pad, min(ys) - pad
    w, h = int((max(xs) - X0 + pad) * B), int((max(ys) - Y0 + pad) * B)
    if poly is not None:
        m = poly_mask(h, w, [((x - X0) * B, (y - Y0) * B) for x, y in poly]) > 0.5
    else:
        m = ellipse_mask(h, w, (cx - X0) * B, (cy - Y0) * B, r * B, r * B)
    col, a = tear_sprite(m, color, seed, rough * B, mottle)
    mm = save(name, col, a)
    mm['x'] = X0 + mm['crop'][0] / B
    mm['y'] = Y0 + mm['crop'][1] / B


def bake_flats():
    # scene A: indigo sea under the map, a sogan band, a cream strip
    flat('a_sea', poly=[(-60, 760), (240, 700), (520, 735), (800, 690), (1140, 720), (1140, 1520), (860, 1560), (560, 1500), (260, 1545), (-60, 1500)], color=NILA, seed=41)
    flat('a_sogan', poly=[(-60, 560), (400, 520), (760, 470), (1140, 430), (1140, 600), (700, 650), (300, 690), (-60, 720)], color=SOGAN, seed=43, rough=5)
    flat('a_cream', poly=[(-60, 1580), (500, 1530), (1140, 1600), (1140, 1700), (520, 1640), (-60, 1690)], color=CARD * 1.0, seed=45, rough=5, mottle=0.04)
    # scene B: sogan sun, far coast, three indigo waves
    flat('b_sun', ell=(250, 640, 170), color=SOGAN, seed=51, rough=3)
    flat('b_coast', poly=[(-60, 1050), (120, 1010), (300, 1030), (520, 1000), (700, 1040), (700, 1085), (-60, 1095)], color=SOGAN * 0.82, seed=53, rough=3)
    flat('b_wave1', poly=[(-60, 1080), (200, 1060), (460, 1090), (760, 1055), (1140, 1080), (1140, 1400), (-60, 1420)], color=NILA * 1.18, seed=55)
    flat('b_wave2', poly=[(-60, 1300), (260, 1270), (600, 1310), (900, 1270), (1140, 1300), (1140, 1700), (-60, 1720)], color=NILA, seed=57)
    flat('b_wave3', poly=[(-60, 1560), (300, 1530), (640, 1570), (1140, 1530), (1140, 2000), (-60, 2000)], color=NILA * 0.8, seed=59)


# ---------- 3) Cut-outs from the archive prints ----------
def ink_rgba(gray, mask, scale, seed, ink_col=INK, paper=CARD, margin=4, contrast=1.0):
    rgba = cl.cutout(gray, mask, scale, margin=margin * B, seed=seed, paper=paper)
    if contrast != 1.0 or ink_col is not INK:
        ink = 1 - (rgba[..., :3].mean(2) - INK.mean()) / (paper.mean() - INK.mean())
        ink = np.clip((np.clip(ink, 0, 1) - 0.5) * contrast + 0.5, 0, 1) if contrast != 1.0 else np.clip(ink, 0, 1)
        rgba[..., :3] = paper * (1 - ink[..., None]) + ink_col * ink[..., None]
    return rgba


def bake_nuts():
    g = np.asarray(Image.open(os.path.join(RAW, 'pala1599.jpg')).convert('L'), float)
    h, w = g.shape
    # (name, centre x, y, rx, ry, rotation°, world width) in the 1920-px scan
    for n, cx, cy, rx, ry, rot, ww in (('nut_open', 1147, 612, 140, 150, -8, 330), ('nut_a', 1086, 955, 96, 76, 0, 170), ('nut_b', 822, 958, 96, 66, -22, 160)):
        m = ellipse_mask(h, w, cx, cy, rx, ry, rot * math.pi / 180).astype(float)
        m = ndi.gaussian_filter(m, 1.5)
        s = ww * B / (2 * rx)
        rgba = ink_rgba(g, m, s, seed=61 + len(n) * 7 + int(cx) % 13, contrast=1.25)
        save(n, rgba[..., :3], rgba[..., 3])
    # the whole plate (cargo), inside its plate mark
    crop = g[352:1140, 312:1565]
    m = np.zeros_like(crop); m[6:-6, 6:-6] = 1
    rgba = ink_rgba(crop, m, 560 * B / crop.shape[1], seed=71, contrast=1.2)
    save('plate', rgba[..., :3], rgba[..., 3])
    print('nuts + plate')


def bake_map():
    g = np.asarray(Image.open(os.path.join(RAW, 'banda_map.jpg')).convert('L'), float)
    crop = g[440:1190, 860:1905]
    hh, ww = crop.shape
    # flatten the stains of the old sheet so only the drawn lines stay ink
    bg = ndi.median_filter(ndi.zoom(crop, 0.125, order=1), 5)
    bg = ndi.zoom(bg, (hh / bg.shape[0], ww / bg.shape[1]), order=1)[:hh, :ww]
    flatg = np.clip(crop / np.maximum(bg, 1) * 235, 0, 255)
    m = np.zeros((hh, ww), bool); m[10:-10, 10:-10] = True
    body, _ = torn(m, rough=6, seed=81, amp=0.6)
    rgba = cl.cutout(flatg, body, 900 * B / ww, margin=0, seed=83, paper=CARD * 0.985)
    ink = 1 - (rgba[..., :3].mean(2) - INK.mean()) / (CARD.mean() - INK.mean())
    ink = np.clip((np.clip(ink, 0, 1) - 0.12) * 1.5, 0, 1)
    rgba[..., :3] = CARD * 0.985 * (1 - ink[..., None]) + SOGAN * 0.55 * ink[..., None] + INK * 0.45 * ink[..., None]
    save('map', rgba[..., :3], rgba[..., 3])
    print('map')


def bake_ship():
    g = np.asarray(Image.open(os.path.join(RAW, 'hollar_ships.jpg')).convert('L'), float)
    P = [(1335, 10), (1395, 10), (1400, 195), (1430, 205), (1425, 285), (1580, 300), (1600, 470), (1630, 300), (1615, 95), (1660, 95),
         (1675, 300), (1705, 320), (1650, 335), (1650, 480), (1770, 492), (1860, 580), (1905, 760), (1915, 1380), (1700, 1418),
         (1300, 1425), (1185, 1360), (1140, 1285), (1110, 1150), (1150, 960), (1180, 790), (1135, 722), (1205, 560), (1195, 385),
         (1225, 395), (1255, 285), (1270, 205), (1330, 200)]
    h, w = g.shape
    m = ndi.gaussian_filter(poly_mask(h, w, P), 2.0)
    rgba = ink_rgba(g, m, 640 * B / 805, seed=91, ink_col=INK, contrast=1.3)
    save('ship', rgba[..., :3], rgba[..., 3])
    print('ship')


# ---------- 4) Slips, ransom letters, seal ----------
def strip(name, text, fnt, size, paper, ink, seed, padx=14, pady=8, mono=False, blank=False):
    f = font(fnt, size * B)
    asc, desc = f.getmetrics()
    tw = int(f.getlength(text)); th = asc + desc
    px, py = int(padx * B), int(pady * B)
    w, h = tw + 2 * px, th + 2 * py
    P = int(8 * B)
    m = np.zeros((h + 2 * P, w + 2 * P), bool); m[P:P + h, P:P + w] = True
    body, _ = torn(m, rough=1.2 * B, seed=seed, amp=0.45)
    tex = paper_texture(h + 2 * P, w + 2 * P, seed=seed, fibers=max(10, int(w * h / 1800))); tex = 1 + (tex - 1) * 0.6
    col = paper[None, None, :] * tex[..., None]
    img = Image.new('L', (w + 2 * P, h + 2 * P), 0)
    x0, y0 = P + px, P + py
    ImageDraw.Draw(img).text((x0, y0), text, font=f, fill=255)
    tx = np.asarray(img, float) / 255
    if blank:
        save(name + '_bg', col, body)
    r_ = np.random.default_rng(seed)
    tx *= (0.85 + 0.15 * (r_.random(tx.shape) > 0.25)) if mono else (0.92 + 0.08 * (r_.random(tx.shape) > 0.2))
    col = col * (1 - tx[..., None]) + ink * tx[..., None]
    mm = save(name, col, body, text=text)
    mm['tx'] = (x0 - mm['crop'][0]) / B
    mm['adv'] = f.getlength('M') / B if mono else 0
    mm['n'] = len(text)


RANSOM = [(FELLSC, BATA, CARD), (FELL, CARD, INK), (CPB, BATA, CARD), (FELLSC, INK * 1.05, CARD), (FELLI, NEWS, BATA)]


def ransom(prefix, text, size, seed0):
    out = []
    for i, ch in enumerate(text):
        f, pa, ik = RANSOM[(i * 2 + seed0) % len(RANSOM)]
        s = size * (0.9 + 0.22 * ((i * 7 + seed0) % 5) / 4)
        strip(f'{prefix}{i}', ch, f, s, pa, ik, seed0 * 31 + i, padx=12, pady=4)
        out.append(f'{prefix}{i}')
    return out


def bake_seal():
    R = 120; s = int(2 * (R + 10) * B); c = s / 2
    img = Image.new('L', (s, s), 0); d = ImageDraw.Draw(img)
    for r0, wd in ((R, 9), (R - 16, 3)):
        d.ellipse([c - r0 * B, c - r0 * B, c + r0 * B, c + r0 * B], outline=255, width=int(wd * B))
    f = font(FELLSC, 92 * B); t = 'VOC'; d.text((c - f.getlength(t) / 2, c - 70 * B), t, font=f, fill=255)
    f2 = font(CPB, 34 * B); t2 = '· 1602 ·'; d.text((c - f2.getlength(t2) / 2, c + 30 * B), t2, font=f2, fill=255)
    a = np.asarray(img, float) / 255
    r = np.random.default_rng(5)
    speck = ndi.gaussian_filter(r.random(a.shape), 1.2)
    a = a * np.clip((speck - 0.38) * 6, 0.25, 1) * (0.88 + 0.12 * fbm(s, s, scales=(4, 14), weights=(0.5, 0.5), seed=7).clip(-1, 1))
    save('seal', BATA[None, None, :] * np.ones((s, s, 1)), np.clip(a, 0, 1) * 0.92, text='VOC · 1602')


def bake_slips():
    strip('t_banda', 'KEPULAUAN BANDA · ABAD KE-17', CPB, 46, CARD, INK, 401, mono=True, blank=True)
    strip('t_asal', 'satu-satunya asal pala di dunia', CPB, 44, CARD, INK, 402, mono=True, blank=True)
    strip('t_kapal', 'Dibawa kapal VOC ke Eropa', CPB, 50, CARD, INK, 403, mono=True, blank=True)
    strip('t_gravir', 'gravir pala, 1599', CP, 36, NEWS, INK, 404, mono=True, blank=True)
    strip('title', 'Sebutir Pala', FELLI, 104, INK * 1.05, CARD, 441, padx=30, pady=12)
    M['_ransom'] = dict(pala=ransom('rp', 'PALA', 150, 2))


if __name__ == '__main__':
    bake_paper(); bake_flats(); bake_nuts(); bake_map(); bake_ship(); bake_slips(); bake_seal()
    M['_'] = dict(B=B, W=W, H=H)
    json.dump(M, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1, ensure_ascii=False)
    print('manifest', len(M))

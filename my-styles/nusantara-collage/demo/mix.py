"""Sound for "Sebutir Pala" (Nusantara Archive Collage test): paper foley + a keroncong score with gamelan accents.
Reads events.json (exported by the page), writes ${OUT:-out}/mix.wav (48 kHz stereo). No voice.
Score: 96 bpm (a beat 0.625 s, a bar 2.5 s), G major. Cak (modelled banjo-like steel strings) and cuk (ukulele) chop the off-beats,
cello pizzicato plays the keroncong bass pattern, nylon guitar runs arpeggios, flute sings; saron (synthesised bronze bars) on the
PALA letters and the seal, the gong on the turn at 10.6 s, a small gong on the seal, near-silence 9.9–10.6.
Foley adapted from Vintage Engraving Collage's demo mix.py (MIT).
"""
import json, os, sys
import numpy as np, soundfile as sf
LIB = os.environ['LIB']
sys.path.insert(0, LIB)
from core.audio import sampler as S, pluck as PL
from core.audio.sfx import SR, bp, lp, hp, add, compress, limit, whoosh, thump

HERE = os.path.dirname(os.path.abspath(__file__))
OUTD = os.environ.get('OUT', os.path.join(HERE, 'out'))
D = json.load(open(os.path.join(OUTD, 'events.json') if os.path.exists(os.path.join(OUTD, 'events.json')) else os.path.join(HERE, 'events.json')))
DUR = D['dur']; EV = D['ev']; N = int(round(DUR * SR))
rng = np.random.default_rng(11)


def env_ar(n, a, r):
    e = np.ones(n); a = max(1, min(n // 2, a)); r = max(1, min(n - a, r))
    e[:a] = np.linspace(0, 1, a) ** 1.5; e[-r:] = np.linspace(1, 0, r) ** 2
    return e


def paper_slide(d, size=1.0):
    n = max(64, int(d * SR)); x = bp(rng.standard_normal(n), 700 if size >= 1 else 1100, 5200, 2)
    grain = lp(np.abs(rng.standard_normal(n)), 120, 1); grain = 0.55 + 0.45 * grain / (grain.max() + 1e-9)
    return x * grain * env_ar(n, int(0.04 * SR), int(0.5 * n)) * np.linspace(1.0, 0.6, n)


def paper_pat(w=1.0):
    n = int(0.09 * SR); x = lp(hp(rng.standard_normal(n) * np.exp(-np.arange(n) / (0.012 * SR)), 180), 3800)
    th = np.zeros(n); b = thump(v=0.5, f=85)[:n]; th[:len(b)] = b
    return x * 0.9 + th * 0.5 * w


def slap():
    n = int(0.06 * SR)
    return hp(rng.standard_normal(n) * np.exp(-np.arange(n) / (0.006 * SR)), 900) + lp(rng.standard_normal(n) * np.exp(-np.arange(n) / (0.02 * SR)), 600) * 0.6


def clink(f0=2100, v=1.0):
    n = int(0.35 * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for k, (m, dec, a) in enumerate(((1.0, 0.09, 1.0), (1.63, 0.06, 0.6), (2.41, 0.045, 0.45), (3.37, 0.03, 0.3))):
        x += a * np.sin(2 * np.pi * f0 * m * t + k) * np.exp(-t / dec)
    return x * v * 0.5


def key():
    n = int(0.05 * SR); t = np.arange(n) / SR
    return bp(rng.standard_normal(n), 1800, 7000, 2) * np.exp(-t / 0.004) + 0.5 * lp(rng.standard_normal(n), 900) * np.exp(-t / 0.012)


def sea(d):
    n = int(d * SR); t = np.arange(n) / SR
    x = lp(rng.standard_normal(n), 700, 2) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 3.1) ** 2)
    return x * env_ar(n, int(1.0 * SR), int(1.5 * SR))


def saron(f0, d=1.6, v=1.0):
    """Bronze bar: strong fundamental, inharmonic upper modes, quick strike, a slight beating (two bars of one note slightly apart)."""
    n = int(d * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for m, dec, a in ((1.0, 0.9, 1.0), (1.004, 0.9, 0.5), (2.76, 0.25, 0.35), (5.40, 0.09, 0.18), (8.9, 0.04, 0.08)):
        x += a * np.sin(2 * np.pi * f0 * m * t) * np.exp(-t / dec)
    strike = bp(rng.standard_normal(n), 1500, 6000) * np.exp(-t / 0.004) * 0.3
    return (x + strike) * v * 0.35


fx = np.zeros((N, 2))
for e in EV:
    t, ty, pn = e['t'], e['type'], e.get('pan', 0) * 0.7
    if ty == 'slide': add(fx, paper_slide(e['d'], e.get('size', 1)), t, 0.15, pn)
    elif ty == 'land': add(fx, paper_pat(e.get('w', 1)), t, 0.28 * e.get('w', 1), pn)
    elif ty == 'slap': add(fx, slap(), t, 0.20, pn)
    elif ty == 'thud': add(fx, thump(v=1.0, f=62), t, 0.34 * e.get('w', 1), pn); add(fx, paper_pat(1.0), t, 0.22 * e.get('w', 1), pn)
    elif ty == 'key': add(fx, key(), t, 0.15, pn)
    elif ty == 'bell': add(fx, clink(4200, 1.0), t, 0.14, pn)
    elif ty == 'whip': add(fx, lp(whoosh(0.45, 1.0), 5000), t, 0.22, 0)
    elif ty == 'whoosh_s': add(fx, lp(whoosh(0.2, 0.8), 3000), t, 0.12, pn)
    elif ty == 'stamp': add(fx, thump(v=1.0, f=55), t, 0.42, pn); add(fx, slap(), t, 0.25, pn)
    elif ty == 'sea': add(fx, sea(e['d']), t, 0.05, 0)
room = lp(rng.standard_normal(N), 400, 2) * 0.004
fx += np.stack([room, np.roll(room, 997)], 1)

# ---------------- Score ----------------
BEAT, BAR = 0.625, 2.5
S16 = BEAT / 4
ev = []
def E(t, inst, p, d, v, pan=0.0, g=0.7): ev.append((t, inst, p, d, v, pan, g))
plk = np.zeros((N + 3 * SR, 2))
def cak(t, notes, v=0.45, pan=0.35):
    add(plk, PL.strum('banjo', notes, 0.18, vel=v, spread=0.006), t, 0.16, pan)

G, C, D7, Em = (43, [67, 71, 74]), (48, [67, 72, 76]), (38, [66, 69, 72]), (40, [67, 71, 76])
def groove(t0, chord, bars=1.0, vel=1.0):
    root, tri = chord
    n16 = int(round(bars * 16))
    for i in range(n16):
        t = t0 + i * S16; pos = i % 16
        # cello pizzicato: keroncong bass on 1, the "a" of 1, 2-and, 3, the "a" of 3, 4-and
        if pos in (0, 3, 6, 8, 11, 14):
            p = root + {0: 0, 3: 12, 6: 7, 8: 0, 11: 12, 14: 7}[pos]
            E(t, 'cellos_pizz', p, 0.3, 0.52 * vel, -0.15, 0.62)
        # cuk (ukulele): off-beat chords and the 16th pick-up before each beat
        if pos % 4 in (2, 3):
            for j, p in enumerate(tri): E(t + j * 0.006, 'ukulele', p, 0.12, (0.42 if pos % 4 == 2 else 0.3) * vel, 0.3 - 0.05 * j, 0.45)
        # cak: the bright chop on the 'e' and the 'a'
        if pos % 4 in (1, 3) and pos % 8 != 7:
            cak(t, [p + 12 for p in tri[:2]], 0.38 * vel)
    # nylon guitar: one rising arpeggio per bar
    for i, p in enumerate([root + 24, tri[0], tri[1], tri[2], tri[1] + 12 if tri[1] < 72 else tri[0] + 12]):
        if BAR / 2 + i * BEAT / 4 < bars * BAR - 0.1: E(t0 + BAR / 2 + i * BEAT / 4, 'guitar_nylon', p, 0.5, 0.36 * vel, -0.35, 0.5)

# A (0–9.9): starts thin under the typing, full groove from the map
groove(0.0, G, 1, 0.55)
groove(2.5, G); groove(5.0, C); groove(7.5, D7, 0.96)
flute_a = [(3.1, 71, .55), (3.75, 74, .55), (4.35, 76, .3), (4.7, 74, 1.0), (7.5, 72, .6), (8.1, 71, .3), (8.45, 69, .5), (9.0, 66, .8)]
for t, p, d in flute_a: E(t, 'flute', p, d, 0.42, 0.1, 0.55)
SL = {0: 67, 1: 69, 2: 71, 3: 74}  # saron, a pelog-flavoured rising line on P A L A
for i in range(4): add(plk, saron(440 * 2 ** ((SL[i] + 0.25 - 69) / 12)), 5.0 + i * 0.3125, 0.30, -0.2 + 0.13 * i)
add(plk, saron(440 * 2 ** ((62 - 69) / 12), 2.0), 3.15, 0.26, 0)      # the map lands
# 9.9–10.6: near-silence. 10.6: the gong; a low cello holds the turn
E(10.6, 'gong2', 'big', None, 0.75, 0, 0.9)
E(10.6, 'cellos_pizz', 31, 0.6, 0.6, 0, 0.6)
# B (11.0–19.0): full keroncong at sea
groove(11.0, G); groove(13.5, Em); groove(16.0, C, 0.5); groove(17.25, D7, 0.7)
flute_b = [(11.65, 74, .55), (12.25, 76, .3), (12.6, 79, .9), (13.6, 78, .3), (13.95, 76, .55), (14.55, 74, 1.1),
           (16.0, 76, .55), (16.6, 79, .55), (17.25, 78, .55), (17.85, 81, 1.0)]
for t, p, d in flute_b: E(t, 'flute', p, d, 0.44, 0.1, 0.55)
# the seal: small gong + a saron cadence
E(18.0, 'gong2', 'small', None, 0.6, 0.2, 0.7)
for i, p in enumerate([74, 71, 67]): add(plk, saron(440 * 2 ** ((p + 0.25 - 69) / 12), 1.8), 18.0 + i * 0.3125, 0.26, 0.2 - 0.15 * i)
# 19.0: the title, final G chord ringing out
E(19.0, 'cellos_pizz', 31, 2.5, 0.6, 0, 0.65); E(19.0, 'cellos_pizz', 43, 2.5, 0.5, 0, 0.55)
for j, p in enumerate([55, 59, 62, 67, 71, 74]): E(19.0 + j * 0.04, 'guitar_nylon', p, 3.0, 0.42, -0.3 + 0.1 * j, 0.55)
add(plk, PL.strum('banjo', [67, 71, 74, 79], 2.5, vel=0.4, spread=0.02), 19.0, 0.14, 0.3)
E(19.05, 'flute', 79, 2.4, 0.38, 0.1, 0.5)
add(plk, saron(440 * 2 ** ((67.25 - 69) / 12), 3.0), 19.0, 0.22, -0.1)
E(19.0, 'gong2', 'big', None, 0.32, 0, 0.5)

S.seed(9)
music = S.render(ev, dur=DUR + 3, master=False)[:N]
music = music + plk[:N]
music = S.room(music, size=0.36, mix=0.18)
mix = fx + music * 0.85
tt = np.arange(N) / SR
mix *= (np.clip((DUR - tt) / 0.8, 0, 1) ** 1.5)[:, None]
mix = np.stack([compress(mix[:, c], thr=0.35, ratio=2.2) for c in range(2)], 1)
m = mix.mean(1); r = np.sqrt(np.mean(m[np.abs(m) > 1e-3] ** 2))
mix *= 0.1 / r
mix = np.stack([limit(mix[:, c], ceil=0.1 * 10 ** (11 / 20)) for c in range(2)], 1)
mix *= 0.85 / max(1e-9, np.abs(mix).max())
os.makedirs(OUTD, exist_ok=True)
sf.write(os.path.join(OUTD, 'mix.wav'), mix.astype(np.float32), SR)
cr = S.credits(['cellos_pizz', 'ukulele', 'guitar_nylon', 'flute', 'gong2'])
open(os.path.join(OUTD, 'instruments.txt'), 'w').write('\n'.join(cr) if isinstance(cr, list) else str(cr))
print('mix', mix.shape, 'peak', round(float(np.abs(mix).max()), 3))

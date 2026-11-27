"""Fonts for the test film (SIL OFL 1.1), fetched once from github.com/google/fonts into the folder given (default demo/fonts):
IM FELL English Roman / Italic / SC and Courier Prime Regular / Bold. No CJK font: the film is in Indonesian.
Usage: python make_fonts.py [dir]
"""
import os, sys, urllib.request
F = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts'); os.makedirs(F, exist_ok=True)
GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'
FILES = {'IMFeENrm28P.ttf': 'imfellenglish', 'IMFeENit28P.ttf': 'imfellenglish', 'IMFeENsc28P.ttf': 'imfellenglishsc',
         'CourierPrime-Regular.ttf': 'courierprime', 'CourierPrime-Bold.ttf': 'courierprime',
         'OFL-imfell.txt': 'imfellenglish/OFL.txt', 'OFL-courierprime.txt': 'courierprime/OFL.txt'}
for name, src in FILES.items():
    p = os.path.join(F, name)
    if not os.path.exists(p):
        url = GF + (src if src.endswith('.txt') else src + '/' + name)
        open(p, 'wb').write(urllib.request.urlopen(url, timeout=60).read()); print('font', name)

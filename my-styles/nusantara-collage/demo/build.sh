#!/bin/sh
# One command: "Sebutir Pala", the test film of Nusantara Archive Collage (22 s, 1080×1920, music and foley, no voice).
#   sh build.sh              archive images and fonts (if missing) → parts → events → picture → mix → master → readcheck → poster
#   PARTS=1 sh build.sh      re-bake the paper parts
# Writes everything to $OUT (default: a folder outside demo/). Needs the library's core + music tiers and the vsco2ce, vcsl, freepats samples.
set -e
LIB=${LIB:-/home/user/lemo-opuscar}
export LIB
HERE=$(cd "$(dirname "$0")" && pwd)
OUT=${OUT:-"$HERE/../out"}
mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd); export OUT
PY=${PY:-"$LIB/.venv/bin/python"}
WORKERS=${WORKERS:-3}
SIZE=1080x1920
# work copy: the page, its parts and the raw prints live in $OUT/page so demo/ stays clean
W="$OUT/page"; mkdir -p "$W/raw" "$W/parts" "$W/fonts" "$W/src"
cp "$HERE/index.html" "$W/"; cp "$HERE"/src/*.py "$W/src/"; cp "$HERE"/fonts/* "$W/fonts/" 2>/dev/null || true
cp -n "$HERE"/raw/* "$W/raw/" 2>/dev/null || true

# archive prints (thumbnails at 1920 px; Wikimedia rate-limits originals)
"$PY" - "$HERE/SOURCES.jsonl" "$W" <<'PYEOF'
import hashlib, json, os, sys, time, urllib.parse, urllib.request
UA = 'LemoOpuscarDemo/1.0 (https://github.com/lemomo-ai/lemo-opuscar)'
for line in open(sys.argv[1]):
    s = json.loads(line); p = os.path.join(sys.argv[2], s['file'])
    if os.path.exists(p): continue
    n = s['commons'].replace(' ', '_'); h = hashlib.md5(n.encode()).hexdigest(); q = urllib.parse.quote(n)
    u = f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{s['width']}px-{q}"
    for i in range(6):
        try: open(p, 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=60).read()); print('fetched', s['file']); break
        except Exception as e: print('retry', s['file'], e); time.sleep(20 * (i + 1))
PYEOF
"$PY" "$HERE/make_fonts.py" "$W/fonts"
if [ "${PARTS:-0}" = "1" ] || [ ! -f "$W/parts/manifest.json" ]; then "$PY" "$W/src/bake.py"; fi

cd "$LIB"
node core/render/events.mjs "$W" --size $SIZE --out "$OUT/events.json"
node core/render/video.mjs "$W" --size $SIZE --fps 24 --workers "$WORKERS" --out "$OUT/video.mp4"
"$PY" "$HERE/mix.py"
sh core/render/mux.sh "$OUT/video.mp4" "$OUT/mix.wav" "$OUT/test.mp4" 24 1
node core/render/readcheck.mjs "$W" --size $SIZE > "$OUT/readcheck.txt" && echo "readcheck ok" || grep BAD "$OUT/readcheck.txt"
ffmpeg -v error -y -ss 16.5 -i "$OUT/test.mp4" -frames:v 1 -q:v 2 "$OUT/test.jpg"
ffmpeg -v error -y -ss 8.8 -i "$OUT/test.mp4" -frames:v 1 -q:v 2 "$OUT/styleframe.jpg"
echo "done: $OUT/test.mp4"

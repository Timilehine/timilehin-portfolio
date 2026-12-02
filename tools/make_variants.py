#!/usr/bin/env python3
"""Creates high-quality smaller copies of large images for responsive srcset (originals stay untouched as the largest size).
Run on a Mac after adding images: python3 tools/make_variants.py   (uses macOS `sips`). Writes source/assets/v/ and source/srcset.json."""
import json, os, subprocess, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, 'source', 'assets'); V = os.path.join(A, 'v'); os.makedirs(V, exist_ok=True)
OUT = os.path.join(ROOT, 'source', 'srcset.json')
WIDTHS = [800, 1400, 2000]
used = set(json.load(open(os.path.join(ROOT, 'source', 'assets.json'))).values())
old = json.load(open(OUT)) if os.path.exists(OUT) else {}
res = {}
for f in sorted(used):
    ext = f.rsplit('.', 1)[-1].lower()
    if ext not in ('jpg', 'jpeg', 'png', 'webp'): continue
    p = os.path.join(A, f)
    w = int(subprocess.run(['sips', '-g', 'pixelWidth', p], capture_output=True, text=True).stdout.split()[-1])
    if w <= 1000: continue
    if f in old and all(os.path.exists(os.path.join(V, n)) for _, n in old[f]['v']): res[f] = old[f]; continue
    vs = []
    for tw in WIDTHS:
        if tw >= w * 0.85: break
        fmt = 'png' if ext == 'png' else 'jpeg'
        tmp = os.path.join(V, '_tmp.' + ('png' if fmt == 'png' else 'jpg'))
        subprocess.run(['sips', '-s', 'format', fmt] + (['-s', 'formatOptions', '86'] if fmt == 'jpeg' else []) + ['--resampleWidth', str(tw), p, '--out', tmp], check=True, capture_output=True)
        name = f.rsplit('.', 1)[0] + f'-{tw}.' + tmp.rsplit('.', 1)[1]
        os.replace(tmp, os.path.join(V, name)); vs.append([tw, name])
    if vs: res[f] = {'w': w, 'v': vs}
for n in os.listdir(V):
    if not any(n == x for r in res.values() for _, x in r['v']): os.remove(os.path.join(V, n))
json.dump(res, open(OUT, 'w'), indent=0, sort_keys=True)
print(len(res), 'images with variants')

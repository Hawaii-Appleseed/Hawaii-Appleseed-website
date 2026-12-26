"""Save the painted planes as web pictures, cut to where each one starts.   python -I planes.py WIDTH PLANEDIR OUTDIR
At 2880 it also writes ../coast-sizes.json, which holds, for each plane, its width, height and how far its top sits below the horizon in photo units."""
import sys, os, json
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
W, d, o = int(sys.argv[1]), sys.argv[2], sys.argv[3]; k = W/2500; os.makedirs(o, exist_ok=True); HZ, L0 = 1084, 1054; TOP = dict(sky=-60, plain=1084, hill=1500, ridge=1340, shrub=1300)
def one(n):
    im = Image.open(f'{d}/{W}-{n}.png'); t = TOP[n]-HZ
    if n != 'sky':
        y = round((TOP[n]-L0)*k); a = np.asarray(im)[..., 3]; lost = int((a[:max(0, y-1)] > 40).sum()); im = im.crop((0, y, *im.size)); t = L0+y/k-HZ
        if lost and n != 'plain': print('cut off at the top of', n, lost)
    f = f'{o}/front-coast-{n}-{W}.webp'; im.save(f, quality=86, method=5, alpha_quality=90); return n, (*im.size, round(t, 1), os.path.getsize(f))
r = dict(ThreadPoolExecutor(5).map(one, TOP)); json.dump({n: v[:3] for n, v in r.items()}, open(f'{o}/../coast-sizes.json' if W == 2880 else os.devnull, 'w')); print({n: f'{v[0]}x{v[1]} from {v[2]}, {v[3]//1024} KB' for n, v in r.items()}, sum(v[3] for v in r.values())//1024, 'KB')

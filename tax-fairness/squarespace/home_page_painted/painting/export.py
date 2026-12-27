"""Web-size pictures for the page (the phone street pictures come from spots.py).   python -I export.py [all|NAME ...]"""
import os, sys; WORK = os.path.join(os.environ['TFC_WORK'], '')      # the working folder: see README.md
import sys, os, base64, json, numpy as np
from concurrent.futures import ThreadPoolExecutor
from scipy import ndimage as nd
from PIL import Image
P = os.environ.get('PLANES', WORK+'planes/'); OUT = os.environ.get('OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../pictures', '')); os.makedirs(OUT, exist_ok=True)
def shrink(im, w):                                                   # resize without dark fringes round see-through edges
    if im.size[0] == w: return im
    h = round(im.size[1]*w/im.size[0])
    if im.mode != 'RGBA': return im.resize((w, h), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)/255; a[..., :3] *= a[..., 3:]; r = np.stack([np.asarray(Image.fromarray(a[..., c]).resize((w, h), Image.LANCZOS)) for c in range(4)], -1); r[..., :3] /= np.maximum(r[..., 3:], 1e-3); return Image.fromarray((np.clip(r, 0, 1)*255+.5).astype(np.uint8), 'RGBA')
def put(im, name, q=82): f = OUT+'front-'+name+'.webp'; im.save(f, quality=q, method=6, alpha_quality=88); return name, im.size, os.path.getsize(f)//1024
def planes(n, widths, v=''): f = Image.open(P+n+'-front.png'); return [put(shrink(f, w), f'{n}-front{v}-{w}', 82) for w in widths]
def street():                                                        # painted 2640 units wide: laptops get the middle 1440, wide screens all of it
    f = Image.open(P+'street-front.png'); m = f.crop((1200, 0, 4080, f.height)); return [put(shrink(m, w), f'street-front3-{w}') for w in (2880, 1440)]+[put(shrink(f, 2500), 'street-wide')]
def clear(n, widths, q=82): i = Image.open(P+n+'.png'); return [put(shrink(i, w), n+(f'-{w}' if len(widths) > 1 or n == 'table' else ''), q) for w in widths]
def named(n, out, widths, q): i = Image.open(P+n+'.png'); return [put(shrink(i, w), out+(f'-{w}' if len(widths) > 1 or n == 'table' else ''), q) for w in widths]
def flat(n, widths, q=80): i = Image.open(P+n+'.png').convert('RGB'); return [put(shrink(i, w), n+(f'-{w}' if len(widths) > 1 or n == 'table' else ''), q) for w in widths]
JOB = {'homes': lambda: planes('homes', (2880, 1440), 4), 'street': street, 'table': lambda: flat('table', (2480,), 76), 'table-phone': lambda: flat('table-phone', (1040,), 74), 'receipts': lambda: named('receipts', 'receipts-flat', (2040, 1020), 82), 'receipts-phone': lambda: named('receipts-phone', 'receipts-flat-phone', (1500,), 82), 
    # our priorities (paintland.py): the Capitol and its lawn, its sky, the two sign boards and the stake with its shadow
    'capitol': lambda: named('land', 'capitol-front', (2880, 1440), 80)+named('sky', 'capitol-sky', (2225, 1440), 78), 'capitol-phone': lambda: named('land-phone', 'capitol-front-phone', (1200,), 78)+named('sky-phone', 'capitol-sky-phone', (1200,), 74),
    'signs': lambda: named('board-white', 'board-white', (1000,), 80)+named('board-blue', 'board-blue', (1000,), 80)+named('post', 'post', (1120,), 84)+named('post-phone', 'post-phone', (1200,), 84)}
def edge():                                                          # the floor colors already in edges.json stay as they are
    d = {}
    for n in ('edge-top', 'edge-top2', 'edge-top3', 'edge-bottom', 'edge-bottom2'): f = f'{P}{n}.webp'; Image.open(P+n+'.png').save(f, quality=40, method=6, alpha_quality=70); d[n] = 'data:image/webp;base64,'+base64.b64encode(open(f, 'rb').read()).decode()
    q = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../edges.json'); d = {**json.load(open(q)), **d}; json.dump(d, open(q, 'w')); return [('edges', {k: len(v)//1024 if isinstance(v, str) else v for k, v in d.items()}, 0)]
JOB['edges'] = edge
if __name__ == '__main__':
    n = sys.argv[1:] or ['all']; n = list(JOB) if n == ['all'] else n
    with ThreadPoolExecutor(4) as ex:
        t = 0
        for r in ex.map(lambda k: JOB[k](), n):
            for x in r: print(*x); t += x[2]
    print('together', t, 'KB')

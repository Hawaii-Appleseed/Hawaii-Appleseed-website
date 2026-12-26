"""The phone pictures.   python -I spots.py [marks] [NAME ...]
clinic, walkup, school, grocery: one small painting each, whole building, loose brush ends on all four sides, sky painted in.   homes-phone: the house and its sky as two pictures, so they can still drift apart.
marks: only the brushed patches the four small paintings sit on (planes/spot-N.png)"""
import sys, os, numpy as np
HERE = os.path.join(os.environ['TFC_WORK'], ''); OUT = os.environ.get('OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../pictures', '')); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'coast')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy import ndimage as nd
from PIL import Image
P = HERE+'planes/'
W, H = 1160, 674                                                     # picture size: 3x of 387 x 225 css px
NAMED = {'clinic': 'clinic2', 'walkup': 'walkup2', 'school': 'school2'}                    # a changed picture needs a new name: the old address stays cached
SPOT = {'clinic': 3, 'walkup': 8, 'school': 15, 'grocery': 22}; SKY = {'clinic': (700, 860), 'walkup': (1240, 850), 'school': (1330, 1010), 'grocery': (912, 770, 'mirrored'), 'homes-phone': (1010, 700)}
def patch(seed, w=W, h=H, inset=(38, 20, 38, 20), rows=6):
    """a patch of paint laid in sideways strokes: each stroke lands and lifts where it likes, the bristles run dry at its ends, and the long sides wander a little. inset: left, top, right, bottom"""
    r = np.random.default_rng(seed); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); l, t, rr, b = inset
    def soft(n, s, lo, hi): v = nd.gaussian_filter1d(r.normal(0, 1, n+400), s)[200:200+n]; v = (v-v.min())/(np.ptp(v)+1e-6); return lo+(hi-lo)*v
    def hairs(sy, sx): v = nd.gaussian_filter(r.normal(0, 1, (h, w)).astype(np.float32), (sy, sx)); return v/v.std()
    top, bot = t+soft(w, 150, -9, 10), h-b+soft(w, 150, -10, 9); u = np.linspace(0, 1, w); top = top+11*np.abs(2*u-1)**5; bot = bot-11*np.abs(2*u-1)**5
    cut = np.sort(np.concatenate([[-60], np.linspace(t, h-b, rows+1)[1:-1]+r.normal(0, 15, rows-1), [h+60]]))                                  # where one stroke ends and the next begins
    def side(sg):
        off = r.permutation(np.linspace(-1, 1, rows))*21+r.normal(0, 5, rows); e = off[np.clip(np.searchsorted(cut, np.arange(h))-1, 0, rows-1)]; e = nd.gaussian_filter1d(e, 7)+soft(h, 60, -6, 6); y = np.arange(h); e = e+30*np.exp(-np.clip(y-t, 0, None)/24)+30*np.exp(-np.clip(h-b-y, 0, None)/24); return e[:, None]
    fine = hairs(1.3, 26)*.55+hairs(4.2, 46)*.62; dl, dr = xx-l-side(0), (w-rr-xx)-side(1); d = np.minimum(dl, dr); ends = np.clip(d/30+.42+fine*.34, 0, 1); ends = np.where(d > 34, 1, ends); d2 = np.minimum(yy-top[None], bot[None]-yy); long = np.clip((d2+hairs(1.0, 90)*3.2)/4.5+.5, 0, 1); return np.clip(ends*long, 0, 1).astype(np.float32)
sky_ = None
def sky(w, h, at, k):                                                # a calm piece of the opening view's own sky
    global sky_; sky_ = sky_ or Image.open(OUT+'front-coast-sky-2880.webp').convert('RGB'); x, y = at[:2]; cw, ch = int(w*k), int(h*k); x = min(x, sky_.width-cw); a = np.asarray(sky_.crop((x, y, x+cw, min(y+ch, sky_.height-8))))[:, ::-1 if len(at) > 2 else 1]; n = ch-len(a)      # the sky picture ends here: it carries on as its own reflection
    if n > 0: a = np.concatenate([a, a[::-1][:n]])
    return np.asarray(Image.fromarray(a).resize((w, h), Image.LANCZOS)).astype(np.float32)/255
def over(dst, im): a = np.asarray(im).astype(np.float32)/255; return dst*(1-a[..., 3:])+a[..., :3]*a[..., 3:]
def load(n, s, size=None): i = Image.open(P+n+'-'+s+'.png').convert('RGBA'); return i
def shrink(im, w):
    h = round(im.height*w/im.width)
    if im.mode != 'RGBA': return im.resize((w, h), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)/255; a[..., :3] *= a[..., 3:]; r = np.stack([np.asarray(Image.fromarray(a[..., c]).resize((w, h), Image.LANCZOS)) for c in range(4)], -1); r[..., :3] /= np.maximum(r[..., 3:], 1e-3); return Image.fromarray((np.clip(r, 0, 1)*255+.5).astype(np.uint8), 'RGBA')
def spot(n):
    f = load(n, 'front'); w, h = f.size; im = over(sky(w, h, SKY[n], .80), f); im = np.asarray(Image.fromarray((np.clip(im, 0, 1)*255+.5).astype(np.uint8)).resize((W, H), Image.LANCZOS)); A = np.asarray(Image.open(P+f'spot-{n}.png')).astype(np.float32)/255
    o = Image.fromarray(np.dstack([im, (A*255+.5).astype(np.uint8)]), 'RGBA'); f = OUT+'front-'+NAMED.get(n, n)+'.webp'; o.save(f, quality=80, method=6, alpha_quality=85); print(n, o.size, os.path.getsize(f)//1024, 'KB')
def homes():
    f = load('homes-phone', 'front'); w, h = f.size; im = sky(w, h, SKY['homes-phone'], .72); o = shrink(Image.fromarray((np.clip(im, 0, 1)*255+.5).astype(np.uint8)), 1200); q = OUT+'front-homes-phone-sky.webp'; o.save(q, quality=80, method=6); print('homes-phone-sky', o.size, os.path.getsize(q)//1024, 'KB'); o = shrink(f, 1200); q = OUT+'front-homes-phone-front2.webp'; o.save(q, quality=80, method=6, alpha_quality=88); print('homes-phone-front', o.size, os.path.getsize(q)//1024, 'KB')
if __name__ == '__main__':
    a = sys.argv[1:]; names = [n for n in a if n != 'marks'] or (['clinic', 'walkup', 'school', 'grocery', 'homes-phone'] if 'marks' not in a else [])
    if 'marks' in a:
        for n, seed in SPOT.items(): A = patch(seed); Image.fromarray((A*255+.5).astype(np.uint8)).save(P+f'spot-{n}.png')
    for n in names: homes() if n == 'homes-phone' else spot(n)

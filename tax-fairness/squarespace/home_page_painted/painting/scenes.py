"""The painted scenes under the opening view: trees, houses, street, with see-through edges. The sky is the opening view's own, behind them on the page.   python -I scenes.py NAME ...
References come from render.mjs: ref/NAME-front.png, its marks (-id), how far away everything is (-far) and where the hedges stand (-plants.json). Out: planes/NAME-front.png. The mountains are left out; HILLS=1 for render.mjs and this script paints them again, as planes/NAME-hills.png."""
import os, sys; WORK = os.path.join(os.environ['TFC_WORK'], '')      # the working folder: see README.md
import numpy as np, math, sys, os, time, json
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'coast'); sys.path.insert(0, S); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy import ndimage as nd
from PIL import Image
from strokes import dab, layer, flow
from paint import hx, ss, G, mix, ramp, noise, fill, simple, sdist, lit, LW
import flora, yard
HERE = WORK; R, O = HERE+'ref/', HERE+'planes/'; os.makedirs(O, exist_ok=True); JOBS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jobs.json')))
load = lambda n: np.asarray(Image.open(R+n+'.png').convert('RGBA')).astype(np.float32)/255
def go(C, h, A, rf, lim, sizes, base, bk, T, lenk, op=.95, spill=3., dry=.45, body=1., jit=.05, wob=.4, step=.62, fs=(2.4, 16), full=1, seed=1, detail=1.):
    th = flow(rf, fs[0], fs[1], base, bk); d = np.full(A.shape, detail, np.float32); n = 0
    for i, w in enumerate(sizes): n += layer(C, h, A, G(rf, w*.20).astype(np.float32), th, lim, w, max(1.5, w*step), 0. if i < full else T*(1.25-.12*i), lenk, op, spill, dry, body, jit, seed*100+i, wob, d)
    return n
def quiet(c):                                                        # the scene's toy colours, taken down to the coast's: softer, shadows lifted
    l = c@LW; ch = c-l[..., None]; r = np.clip(ch[..., 0]-np.maximum(ch[..., 1], ch[..., 2]), 0, 1); g = np.clip(ch[..., 1]-np.maximum(ch[..., 0], ch[..., 2]), 0, 1); return np.clip((.15+.82*l**.94)[..., None]+ch*.74+r[..., None]*np.array([-.10, .05, .06])+g[..., None]*np.array([.10, -.06, -.02]), 0, 1).astype(np.float32)
def warp(ims, amp, cell, seed):                                      # a hand's wobble: no line stays ruler straight
    H, W = ims[0].shape[:2]; dx, dy = (noise((H, W), cell, seed)-.5)*2*amp, (noise((H, W), cell, seed+9)-.5)*2*amp; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); return [np.stack([nd.map_coordinates(a[..., c], [yy+dy, xx+dx], order=1, mode='nearest') for c in range(a.shape[-1])], -1).astype(np.float32) for a in ims]
def unmix(a): return np.where(a[..., 3:] > .02, np.clip(a[..., :3]/np.maximum(a[..., 3:], .02), 0, 1) if False else a[..., :3], 0)
def save(name, C, h, A, amt): c = (lit(C, h, amt)*255+.5).astype(np.uint8); Image.fromarray(np.dstack([c, (np.clip(A, 0, 1)*255+.5).astype(np.uint8)]), 'RGBA').save(O+name+'.png', compress_level=1)
def hills(name, k):
    a, m = warp([load(name+'-hills'), load(name+'-hills-id')], 2.2*k, 110*k, 3); H, W = a.shape[:2]; al = a[..., 3]; l = fill(a[..., :3], al > .95, 1)@LW; N1, N2, N3 = noise((H, W), 420*k, 8), noise((H, W), 130*k, 4), noise((H, W), 40*k, 6)
    C, h, A = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32), np.zeros((H, W), np.float32); y = np.arange(H)[:, None]*np.ones((1, W)); far, mid, near = (m[..., 2] > .5), (m[..., 1] > .5), (m[..., 0] > .5); ref = np.zeros((H, W, 3), np.float32)
    for reg, st, hp, mist, gain in ((far & (al > .5), [(0, '#6f97a6'), (.28, '#86aab2'), (.52, '#9dbdbb'), (.78, '#b7cfc0'), (1, '#d5e0cb')], 90, .42, 1.15), (mid & (al > .5), [(0, '#527e76'), (.28, '#6d9884'), (.55, '#8fb08c'), (.80, '#b1c594'), (1, '#d2d9a8')], 70, .30, 1.1), (near & (al > .5), [(0, '#4a6f58'), (.28, '#66885f'), (.55, '#8ea668'), (.80, '#b4c07a'), (1, '#d8d99c')], 60, .10, 1.)):
        if reg.sum() < 500: continue
        w = G(reg.astype(np.float32), hp*k)+1e-3; q = np.where(reg, l, 0); lo = G(q, hp*k)/w; f = G(l, 2*k)-lo; sd = np.std(f[reg])+1e-4; t = np.clip(.50+f/(sd*4.2)*gain+(lo-lo[reg].mean())*1.2+(N2-.5)*.20+(N3-.5)*.14, 0, 1); top = np.where(reg.any(0), reg.argmax(0), H); d = np.clip((y-top[None])/(150*k), 0, 1); c = ramp(t, st); c = mix(c, hx('#e4ebe8')[None, None], (mist*d**1.5*(.7+.6*N1)).astype(np.float32)); ref = np.where(reg[..., None], c, ref)
    al = np.clip(al, 0, 1); ref = fill(ref, al > .5, 1); C[:] = ref; A[:] = (al > .5)*1.
    for reg, sz, sd_ in ((far & (al > .5), [54, 30, 17, 10, 6.5], 1), (mid & (al > .5), [48, 27, 15, 9, 6], 2), (near & (al > .5), [44, 25, 14, 9, 6], 3)):
        if reg.sum() < 500: continue
        go(C, h, A, fill(ref, reg, 2*k), sdist(reg), [s*k for s in sz], (N1-.5)*1.1+.15, .22, .034, 3.0, spill=2.6*k, jit=.045, wob=.22, dry=.5, body=.85, fs=(2.2*k, 12*k), full=1, seed=sd_)
    A = np.minimum(A, np.clip(sdist(al > .5)/(1.6*k)+.9, 0, 1)); save(name+'-hills', C, h, A, .26)
LEAF = [(0, '#34523f'), (.20, '#46674a'), (.42, '#66874c'), (.62, '#8fa656'), (.80, '#b7c56f'), (.93, '#dbdf98'), (1, '#efeebd')]
GRASS = [(0, '#4f745f'), (.30, '#73946a'), (.58, '#98ae74'), (.82, '#bcc587'), (1, '#dadba6')]
def plug(C, A, k, most=60):                                               # pinholes in the greenery close with the paint around them; the larger gaps stay sky
    lab, n = nd.label(A < .8); size = np.bincount(lab.ravel(), minlength=n+1); shut = (size < most*k*k)[lab] & (lab > 0); near = fill(C, A > .6, .8*k); C = np.where((A < .5)[..., None], near, C); return C.astype(np.float32), np.where(shut, 1, A).astype(np.float32)
def away(name):                                                      # how far each point is from the eye, in metres (sky: very far)
    a = np.asarray(Image.open(R+name+'-front-far.png').convert('RGBA')).astype(np.float32); return np.where(a[..., 3] > 127, (np.round(a[..., 0]/2)+a[..., 1]/250)/125*400, 1e4).astype(np.float32)
def front(name, k):
    job = JOBS[name]; a, m, dist = warp([load(name+'-front'), load(name+'-front-id'), away(name)[..., None]], 1.7*k, 80*k, 5); dist = dist[..., 0]; H, W = a.shape[:2]; al = np.where((m[..., 1] > .5) & (dist > job['d']+23), 0, a[..., 3]); on = al > .5; raw = fill(a[..., :3], al > .97, .6); l = raw@LW; N1, N2, N3, N4 = noise((H, W), 300*k, 8), noise((H, W), 70*k, 4), noise((H, W), 21*k, 9), noise((H, W), 11*k, 2)
    leaf, lawn = on & (m[..., 0] > .5), on & (m[..., 1] > .5); green = lawn.copy(); lab, n_ = nd.label(leaf); big = nd.sum(leaf, lab, range(1, n_+1)) > 24*k*k; leaf = np.concatenate([[False], big])[lab]; lab, n_ = nd.label(lawn); lawn = np.concatenate([[False], nd.sum(lawn, lab, range(1, n_+1)) > 420*k*k])[lab]
    rows = np.flatnonzero(lawn.sum(1) > W*.02); under = np.zeros((H, W), bool); under[(rows[0]+int(3*k)) if len(rows) else H:] = True; hole = under & ~on; raw = np.where(hole[..., None], fill(raw, lawn, .6), raw) if lawn.any() else raw; l = raw@LW; dist = np.where(hole, job['d'], dist); lawn |= hole & (np.arange(H)[:, None] < H-2); on |= hole; al = np.where(hole, 1, al)      # hairline gaps between lawn and sidewalk
    blade = leaf & (nd.uniform_filter((m[..., 2] > .5).astype(np.float32), 5) > .45); clump = leaf & ~blade; built = on & ~leaf & ~lawn; q = quiet(raw)
    # what is left of the scene's own plants: ti, pots, the produce. Light and shade from the scene; plants of another colour keep it
    own = np.clip(raw[..., 0]-raw[..., 1]*1.02, 0, 1); lg = G(l, 1.6*k); t = np.clip((lg-.10)/.50, 0, 1)**.86; tb = np.clip(((l-.06)/.40), 0, 1)**.9*.86; t = np.clip(t*.92+(N3-.5)*.44+(N4-.5)*.30+(N2-.5)*.16-.055, 0, 1); t = np.where(blade, tb+(N2-.5)*.10, t); lf = mix(ramp(t, LEAF), q, ss(.02, .10, own))
    # grass: the same light, brushed sideways
    lo = G(l, 3*k); tg = np.clip(np.minimum((lo-.18)/.44, .90)-.24*ss(job['d']+8, job['d']+13.5, dist)+(noise((H, W), 60*k, 7)-.5)*.10+(nd.zoom(noise((H, W//5+2), 26*k, 3), (1, 5.05), order=1)[:H, :W]-.5)*.22, 0, 1); gr = ramp(tg, GRASS); ref = np.where(leaf[..., None], lf, np.where((lawn | green)[..., None], gr, simple(q, 1.2*k, 1.2*k))).astype(np.float32); ref = fill(ref, on, 1)
    C, h, A = ref.copy(), np.zeros((H, W), np.float32), np.clip(al, 0, 1).astype(np.float32); z = np.zeros((H, W), np.float32)
    if lawn.sum() > 400: go(C, h, A, fill(ref, lawn, 2*k), sdist(lawn), [30*k, 17*k, 10*k, 6*k], z, .72, .040, 3.2, spill=2.0*k, jit=.06, wob=.22, dry=.5, fs=(2*k, 9*k), seed=2)
    # behind the houses: far greenery, then the few trees, farthest first; each only where nothing nearer stands in front of it
    cam = flora.Cam(job); free = lambda d: sdist(dist > d).astype(np.float32); F_ = job.get('far', {})
    if F_ is not None: L = flora.Layer((H, W), '#a9c0a3'); flora.far(L, free(cam.d+13), cam, k, **F_); L.C[:], L.A[:] = plug(L.C, L.A, k, 700); L.over(C, h, A)
    # what closes a lot at the back and along its sides: before the trees and the houses, which stand in front of it. beside: for what runs away from the eye at x, hidden only by what stands nearer there
    beside = lambda x, z0, z1, m: sdist(dist > cam.along(x, z0, z1)[None]-m).astype(np.float32); plants = sorted(json.load(open(R+name+'-plants.json')), key=lambda b: b['z']); runs, bare = [], C.copy()
    for i, b in enumerate(plants):
        w = b.get('deep')
        if not w and b['z'] >= -4: continue
        L = flora.Layer((H, W), '#8fa87a'); lim = beside(min(b['x0'], b['x1'], key=lambda x: abs(x-cam.x)), b['z']-w/2, b['z']+w/2, 1.) if w else free(cam.d-b['z']-b['h']*.5); flora.bush(L, lim, cam, b['x0'], b['x1'], b['y'], b['z'], b['h'], k, 20+i, None if w else b['fl'], w); L.C[:], L.A[:] = plug(L.C, L.A, k); L.over(C, h, A); runs.append(L)
    if 'fence' in job:
        x0, x1, zb, zf, ga, gb = job['fence']; yard.fence(C, h, A, cam, x0, x1, zb, k, seed=60, keep=free(cam.d-zb-.4))
        for i, x in enumerate((x0, x1)): yard.fence_side(C, h, A, cam, x, zb, zf, beside(x, zb, zf, .35), k, lit_=x > cam.x, seed=50+i)
    for i, (n, x, z_, tall, yaw, *o) in enumerate(sorted(job.get('trees', []), key=lambda t: t[2])):
        o = o[0] if o else {}; lim = free(cam.d-z_-1.); at = flora.stem(n, x, z_, tall, yaw, o) if 'seat' in o else None
        if at: yard.shade(C, cam, *at, np.where(lawn, lim, -1))
        L = flora.Layer((H, W), '#8fa87a'); flora.tree(L, lim, cam, n, x, z_, tall, yaw, o, k, 5+i); L.over(C, h, A)
        if at: yard.foot(C, h, A, cam, *at, lim, k, 60+i, bare)
    stand = G((built | leaf).astype(np.float32), .7*k); C += (ref-C)*stand[..., None]; h *= 1-stand
    go(C, h, A, fill(ref, built, 1.5*k), sdist(built), [34*k, 19*k, 11*k, 6.6*k, 4.4*k, 3.1*k]+[2.1*k]*(name in ('grocery', 'school')), z, .10, .038, 3.2, spill=1.8*k, jit=.040, wob=.12, dry=.42, body=1., fs=(1.2*k, 5*k), seed=3)
    fine = built & (m[..., 2] > .25) & (m[..., 2] < .75) & (m[..., 0] < .2) & (m[..., 1] < .2)      # signs, flags, carts: once more with the finest brush
    if fine.sum() > 60: near = nd.binary_dilation(fine, iterations=int(4*k)) & built; go(C, h, A, fill(ref, built, 1.5*k), sdist(near), [2.9*k, 1.8*k], z, .10, .05, 2.6, spill=.5*k, jit=.03, wob=.10, dry=.30, body=.9, fs=(.8*k, 3*k), seed=6)
    if clump.sum() > 60: go(C, h, A, fill(ref, clump, 2*k), sdist(clump), [9.5*k, 7*k, 4.6*k], (N2-.5)*5.5, .55, .055, 1.7, spill=2.*k, jit=.07, wob=1.4, dry=.35, body=1.1, step=.60, fs=(1.5*k, 5*k), full=2, seed=4)
    if blade.sum() > 200: go(C, h, A, fill(ref, blade, 1.2*k), sdist(blade), [9*k, 5.6*k, 4*k, 2.8*k, 2*k], z, .04, .034, 2.8, spill=1.6*k, jit=.07, wob=.18, dry=.4, body=1.1, step=.55, fs=(1.0*k, 3*k), full=2, seed=5)
    if job.get('worn'): yard.wear(C, h, dist, cam, k, job['worn'])
    for L in runs: L.A *= np.clip(sdist(built)/k+2, 0, 1); L.over(C, h, A)      # the walls went over the hedges beside them: back in front
    for i, b in enumerate(plants):
        if b.get('deep') or b['z'] < -4: continue
        L = flora.Layer((H, W), '#8fa87a'); flora.bush(L, free(cam.d-b['z']-b['h']*.5), cam, b['x0'], b['x1'], b['y'], b['z'], b['h'], k, 20+i, b['fl']); L.C[:], L.A[:] = plug(L.C, L.A, k); L.over(C, h, A)
    worn = job.get('worn', 0); bad = [dict(gone=(8,), lean={7: .05, 9: -.13, 15: .06}), dict(gone=(13, 14), lean={12: .10, 4: -.05})] if worn > 1 else [{}, {}]
    if worn > 1: yard.weeds(C, h, A, cam, [(-5.9, -4.5, 8.4, .5), (3.6, 5.6, 8.2, .45)], k)
    if 'fence' in job: yard.fence(C, h, A, cam, x0, ga, zf, k, seed=40, worn=worn, **bad[0]); yard.fence(C, h, A, cam, gb, x1, zf, k, seed=41, worn=worn, **bad[1]); yard.posts(C, h, A, cam, (x0, ga, gb, x1), zf, k)
    if worn > 1: yard.weeds(C, h, A, cam, [(-4.9, -3.8, 9.55, .38), (4.4, 5.9, 9.55, .42), (-1.3, -.7, 9.55, .3)], k, 71)
    C, A = plug(C, A, k); save(name+'-front', C, h, A, .30)
if __name__ == '__main__':
    for n in sys.argv[1:]: t0 = time.time(); k = {'homes-phone': 1.6, 'homes-phone-w1': 1.6, 'homes-phone-w2': 1.6, 'clinic': 1.75, 'walkup': 1.75, 'school': 1.75, 'grocery': 1.75}.get(n, 1.); os.environ.get('HILLS') and hills(n, k); front(n, k); print(n, round(time.time()-t0, 1), 's', flush=True)

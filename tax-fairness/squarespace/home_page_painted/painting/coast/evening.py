"""The last section's evening sky, and the people standing on the footer, with the same brush.   TFC_WORK=... python -I evening.py [evening] [evening_phone]
From the sunset photo the site already used ($TFC_WORK/coast/sunset.webp). Laptop pictures are for a 1440-wide window at twice that; phone pictures for a 390-wide screen at three times that."""
import numpy as np, math, sys, os, json, time
from scipy import ndimage as nd
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from strokes import dab, layer, flow
from paint import hx, ss, G, mix, ramp, noise, fill, simple, sdist, lit, LW
K, NAVY, ORANGE, BLUE = 2, hx('#253551'), hx('#d4541e'), hx('#3c73b9'); rng = np.random.default_rng(7); OUT = os.environ.get('OUT', os.path.join(HERE, '../../pictures'))
def save(C, h, a, amt, name, o): c = (lit(C, h, amt)*255+.5).astype(np.uint8); im = Image.fromarray(c) if a is None else Image.fromarray(np.dstack([c, (np.clip(a, 0, 1)*255+.5).astype(np.uint8)]), 'RGBA'); im.save(f'{o}/front-{name}.webp', quality=88, method=5, alpha_quality=92); print(name, im.size, os.path.getsize(f'{o}/front-{name}.webp')//1024, 'KB')
def go(C, h, A, rf, lim, sizes, base, bk, T, lenk, op=.95, spill=3., dry=.45, body=1., jit=.05, wob=.4, step=.62, fs=(2.4, 16), full=1, seed=1):
    th = flow(rf, fs[0], fs[1], base, bk); d = np.ones(A.shape, np.float32)
    for i, w in enumerate(sizes): layer(C, h, A, G(rf, w*.22).astype(np.float32), th, lim, w, max(1.5, w*step), 0. if i < full else T*(1.25-.12*i), lenk, op, spill, dry, body, jit, seed*100+i, wob, d)
LAPTOP = dict(name='evening', K=2, W=1440, H=885, m=22, s=.87, X0=190, Y0=175, spare=26, brush=1.187, people=(44, 24, 13), calm=lambda X, Y: (1-ss(480, 760, X))[None]*(1-ss(700, 790, Y))[:, None], sky=(40, 720), top=(60, 420), fade=70)
PHONE = dict(name='evening-phone', K=3, W=390, H=860, m=12, s=.42, X0=-194.5, Y0=521, spare=12, brush=.92, people=(34, 19, 10), calm=lambda X, Y: np.ones(len(X))[None]*(1-ss(560, 700, Y))[:, None], sky=(150, 700), top=(200, 640), fade=170, ramp=[(0, '#e2eefb'), (.30, '#eef4f8'), (.52, '#fbf4ec'), (.80, '#fce3d1'), (1, '#f6d0be')], cut=(slice(560, 656), slice(1376, 1500)), peopletop=600)
def evening(o, c=LAPTOP):
    """the homepage's sunset photo: same people, same ridge, in navy instead of black, so they stand on the footer"""
    K, s, X0, Y0, m = c['K'], c['s'], c['X0'], c['Y0'], c['m']; W, H = (c['W']+2*m)*K, c['H']*K; im = np.asarray(Image.open(os.path.join(os.environ['TFC_WORK'], 'coast/sunset.webp')).convert('RGB')).astype(np.float32)/255; X = (np.arange(W)+.5)/K-m; Y = (np.arange(H)+.5)/K; px = (X-X0)/s; py = (Y-Y0)/s; l0 = im@LW
    solid = l0 < .205; solid[:380] = False; shore = np.interp(np.arange(1500), [0, 60, 105, 150, 190, 250, 288, 296, 306, 340, 370, 400, 425, 462], [760, 760, 764, 758, 760, 756, 750, 735, 719, 703, 689, 676, 671, 672]); solid[(np.arange(1000)[:, None] < shore[None]) & (np.arange(1500)[None] < 462)] = False; solid[512:530, 850:870] = True; lab, n = nd.label(solid); sz = nd.sum(solid, lab, range(1, n+1)); solid = np.isin(lab, 1+np.flatnonzero(sz > 60)); solid[805:] = True
    keep = solid.copy()
    if 'cut' in c: solid[c['cut']] = False          # a folding chair that would be sliced by the edge of the screen
    soft = G(solid.astype(np.float32), .8); xx = np.clip(np.abs(px), 0, 1499)[None].repeat(H, 0); yy = np.clip(py, 0, 999)[:, None].repeat(W, 1); left = px < 0
    f = nd.map_coordinates(soft, [yy, xx], order=1); f = np.where(left[None] & (yy > 760+nd.gaussian_filter1d(rng.normal(0, 1, W), 30)[None]*24*np.clip(-px/70, 0, 1)[None]), np.maximum(f, 1.), np.where(left[None], f*(yy > 700), f)); f = np.clip((f-.5)*2.2+.5, 0, 1)
    # the sky and sea behind the people, with the people taken out
    q = nd.binary_dilation(keep, iterations=5); i = nd.distance_transform_edt(q, return_distances=False, return_indices=True); B = im[i[0], i[1]]; B = np.where(q[..., None], G(B, 9), im); hor = 690; row = np.where(np.arange(1000) > hor+70, hor+70, np.arange(1000)); B = B[row]; yk = np.where(py < 0, -py*.35, py); yk = np.clip(yk, 0, 999)[:, None].repeat(W, 1)
    S = np.stack([nd.map_coordinates(B[..., k], [yk, xx], order=1) for k in range(3)], -1); v = Y/c['H']; N = noise((H, W), min(420*K, W), 3); l = S@LW; ch = S-l[..., None]; sea = (py > hor)[:, None] & np.ones(W, bool)[None]
    yel = np.clip(np.minimum(ch[..., 0], ch[..., 1])-ch[..., 2], 0, 1); ch = ch+np.stack([yel*.10, -yel*.10, yel*.52], -1); gr = np.clip(ch[..., 1]-(ch[..., 0]+ch[..., 2])/2, 0, 1); ch[..., 1] -= gr*.85; L = .70+.27*np.clip((G(l, 5)-.22)/.55, 0, 1)**.8; rf = np.clip(L[..., None]+G(ch, 3)*np.array([.95, .80, .85]), 0, 1); top = (1-ss(*c['top'], Y))[:, None]; rf = mix(rf, ramp(np.clip(v[:, None]*2.2+(N-.5)*.25*ss(0, 90, Y)[:, None], 0, 1), [(0, '#e2eefb'), (.45, '#e3ecf2'), (1, '#f8ebdf')]), np.maximum(top*.78, (1-ss(0, c['fade'], Y))[:, None]))
    calm = c['calm'](X, Y); g = ramp(np.clip((Y-c['sky'][0])/(c['sky'][1]-c['sky'][0]), 0, 1), c.get('ramp', [(0, '#e2eefb'), (.32, '#e9eef0'), (.60, '#f9ebde'), (.84, '#fbdcc7'), (1, '#f4cbb9')]))[:, None]; rf = mix(rf, G(rf, 60)*.18+g*.82, calm*.92); w = ramp(np.clip((py-hor)/85, 0, 1), [(0, '#a9b6cf'), (.5, '#8c9fc1'), (1, '#7689b0')])[:, None]+(G(l, 2)-G(l, 24))[..., None]*.55; rf = np.where(sea[..., None], np.clip(w, 0, 1), rf).astype(np.float32)
    C, h, a = rf.copy(), np.zeros((H, W), np.float32), np.ones((H, W), np.float32); air = np.where(sea, -99, 99).astype(np.float32); k = c['brush']
    go(C, h, a, fill(rf, ~sea, 4), air, [150*k, 88*k, 48*k, 26*k, 15*k], (N-.5)*.35, .74, .032, 4.4, jit=.02, wob=.24, dry=.62, body=.75, fs=(7*k, 34*k), full=2); go(C, h, a, fill(rf, sea, 4), -air, [40*k, 22*k, 12*k], np.zeros((H, W), np.float32), .92, .026, 5., spill=1.5, jit=.03, wob=.08, dry=.6, body=.8); soft_ = .20+.36*calm; C = mix(C, G(C, 5*k), soft_*(~sea)); save(C, h, None, .18, c['name']+'-sky', o)
    # people and ridge
    e = c['spare']*K; H2 = H+e; f = np.concatenate([f, np.ones((e, W), f.dtype)]); d = nd.distance_transform_edt(f > .5); rf = np.zeros((H2, W, 3), np.float32)+NAVY; n2 = noise((H2, W), 60*K, 5); u = s/.87; up = np.exp(-d/(46*K*u))*(d > 0); rf = np.clip(rf*(1+(n2-.5)[..., None]*.34*np.minimum(up[..., None]*1.4, 1))+up[..., None]*np.array([.035, .040, .050]), 0, 1).astype(np.float32); C, h, a = rf.copy(), np.zeros((H2, W), np.float32), f.astype(np.float32); lm = sdist(f > .5)
    go(C, h, a, rf, lm, list(c['people']), np.zeros((H2, W), np.float32)+.05+(n2-.5)*.8, .55, .012, 3.4, spill=1.2, jit=.05, wob=.4, dry=.5, body=.8, fs=(3, 14)); fl = ss(12*K*u, 74*K*u, d)[..., None]; C = C*(1-fl)+NAVY*fl; h *= 1-fl[..., 0]; a = np.maximum(f, a*(lm > -1.2)); y0 = c.get('peopletop', 0)*K; save(C[y0:], h[y0:], a[y0:], .30, c['name']+'-people', o)
def evening_phone(o): evening(o, PHONE)
if __name__ == '__main__':
    for n in sys.argv[1:] or ['evening', 'evening_phone']: rng = np.random.default_rng(7); t = time.time(); dict(evening=evening, evening_phone=evening_phone)[n](OUT); print(n, round(time.time()-t, 1), 's')

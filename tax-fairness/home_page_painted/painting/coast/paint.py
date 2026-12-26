"""The quiet oil, from our own photo of the coast: its own colours lifted and softened, on planes that can drift:
sky | sea, coast and plain | right hillside | left ridge | shrub in front.      python -I paint.py WIDTH OUTDIR sky|plain|hill|front
Sizes and positions are in photo units (the photo is 2500 wide, 1875 tall). The horizon sits at row HZ in every plane."""
import numpy as np, math, sys, os, time
from scipy import ndimage as nd
from scipy.interpolate import PchipInterpolator
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from strokes import dab, layer, flow
HZ, S0, S1, L0, L1 = 1084., -60., 1146., 1054., 1872.                # horizon; first and last photo row of the sky picture and of the land pictures
LEVEL = PchipInterpolator([0, 1650, 1940, 2100, 2260, 2420, 2500], [0, 0, 3, 8, 12, 19, 22])      # the photo's horizon dips at the right; this levels it
LW = np.array([.30, .55, .15], np.float32)
hx = lambda s: np.array([int(s[i:i+2], 16) for i in (1, 3, 5)], np.float32)/255
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
G = lambda a, s: nd.gaussian_filter(a, s) if a.ndim == 2 else np.stack([nd.gaussian_filter(a[..., c], s) for c in range(a.shape[-1])], -1)
sdist = lambda m: (nd.distance_transform_edt(m)-nd.distance_transform_edt(~m)).astype(np.float32)
mix = lambda a, b, f: a*(1-f[..., None])+b*f[..., None]
def ramp(v, stops): xs = [s[0] for s in stops]; cs = np.stack([hx(s[1]) for s in stops]); return np.stack([np.interp(v, xs, cs[:, c]) for c in range(3)], -1).astype(np.float32)
def noise(shape, cell, seed, oct=4):
    r = np.random.default_rng(seed); out = np.zeros(shape, np.float32); amp = 1.; tot = 0
    for o in range(oct): n = (int(shape[0]/cell)+4, int(shape[1]/cell)+4); g = r.random(n).astype(np.float32); out += amp*nd.zoom(g, (shape[0]/(n[0]-3), shape[1]/(n[1]-3)), order=3)[:shape[0], :shape[1]]; tot += amp; amp *= .5; cell = max(2, cell/2)
    return np.clip(out/tot, 0, 1)
def fill(rf, m, s):                                                  # carry a layer's colours on under whatever stands in front of it
    i = nd.distance_transform_edt(~m, return_distances=False, return_indices=True); f = rf[i[0], i[1]]; return np.where(m[..., None], rf, G(f, s)).astype(np.float32)
def simple(A, ry, rx):                                               # flatten small detail but keep edges (each point takes its calmest neighbouring patch)
    ry, rx = max(1, int(round(ry))), max(1, int(round(rx))); l = A@LW; best = np.full(l.shape, 9e9, np.float32); out = A.copy(); sz = (ry+1, rx+1)
    for oy in (-(sz[0]//2), (sz[0]-1)//2):
        for ox in (-(sz[1]//2), (sz[1]-1)//2): f = lambda z: nd.uniform_filter(z, sz, origin=(oy, ox)); v = f(l*l)-f(l)**2; q = v < best; best = np.where(q, v, best); out = np.where(q[..., None], np.stack([f(A[..., c]) for c in range(3)], -1), out)
    return out.astype(np.float32)
def paint(W, part, seed=1):
    k = W/2500.; Z = np.load(os.path.join(os.environ['TFC_WORK'], 'coast')+'/layers.npz'); photo = np.asarray(Image.open(os.path.join(os.environ['TFC_WORK'], 'coast')+'/photo.jpg').convert('RGB')).astype(np.float32)/255; a, b = (S0, S1) if part == 'sky' else (L0, L1); H = int((b-a)*k); row = a+(np.arange(H)+.5)/k; X = (np.arange(W)+.5)/k; xx = np.clip(X, 0, 2499)[None].repeat(H, 0); r_ = row[:, None].repeat(W, 1); yy = r_+LEVEL(X)[None]; rng = np.random.default_rng(4); u = xx/2500
    samp = lambda im: np.stack([nd.map_coordinates(im[..., c], [np.clip(yy, 0, 1874), xx], order=1) for c in range(3)], -1).astype(np.float32); N1, N2, N3 = noise((H, W), 300*k, 8), noise((H, W), 95*k, 4), noise((H, W), 36*k, 9)
    def go(C, h, A, rf, lim, sizes, base, bk, T, lenk, op=.95, spill=3., dry=.45, body=1., jit=.08, wob=.5, step=.62, fs=(2.4, 16), full=1, detail=None):
        th = flow(rf, fs[0]*k+.6, fs[1]*k, base, bk); d = np.ones(A.shape, np.float32) if detail is None else detail.astype(np.float32)
        for i, s in enumerate(sizes): w = max(2.2, s*k); r2 = G(rf, w*.22).astype(np.float32); layer(C, h, A, r2, th, lim, w, max(1.5, w*step), 0. if i < full else T*(1.25-.12*i), lenk, op, spill*k, dry, body, jit, seed*100+i, wob, d)
    zero = lambda v=0.: np.full((H, W), v, np.float32)
    def mark(C, h, A, lim, pts, w, c, op=.9, dry=.2, body=.8): p = np.array(pts, np.float64); dab(C, h, A, p[:, 0].copy(), p[:, 1].copy(), len(p), max(1.1, w), c[0], c[1], c[2], op, rng.uniform(0, 50), lim, 3*k, dry, body)
    def tone(A, m, stops, hp=70, low=.35, own=.5, nz=.12, g=1., fine=1.2):      # light and folds from the photo; colour from a lifted ramp plus the photo's own shifts in hue
        l = G(A@LW, fine*k); w = G(m.astype(np.float32), hp*k)+1e-3; lo = G(l*m, hp*k)/w; f = l-lo; t = f/(np.std(f[m])*4.4)+.5; q = (lo-lo[m].mean())/(np.std(lo[m])*4.4+1e-4); t = np.clip(t+q*low+(N2-.5)*nz, 0, 1)**g; Ab = G(A, 2.2*k); ch = Ab-(Ab@LW)[..., None]; ch = ch-ch[m].mean(0); return np.clip(ramp(t, stops)+np.clip(ch, -.10, .10)*own, 0, 1).astype(np.float32)
    def cut(m): f = nd.map_coordinates(G(m.astype(np.float32), max(.7, .5/k)), [np.clip(yy, 0, 1874), xx], order=1); return f > .5, np.clip((f-.5)*2.4+.5, 0, 1).astype(np.float32)
    # ---------------------------------------------------------------- sky
    if part == 'sky':
        yy = np.abs(np.minimum(r_, HZ-7)+LEVEL(X)[None]*ss(300, 1000, r_)); A = samp(photo); l = G(A@LW, 5*k); c = np.clip((l-np.percentile(l, 3))/(np.percentile(l, 98)-np.percentile(l, 3)), 0, 1); c = np.clip(.23+.76*c+(N1-.5)*.12, 0, 1)
        cl = ramp(c, [(0, '#a9bbd1'), (.26, '#c3d1e0'), (.48, '#dbe5ed'), (.70, '#edf0ee'), (.88, '#f8f5ee'), (1, '#fdf9f1')]); blue = ss(.28, .50, G(A[..., 2]-A[..., 0], 5*k)); bl = ramp(np.clip((r_-300)/780+(N2-.5)*.25, 0, 1), [(0, '#86b6de'), (.55, '#8fbfe3'), (1, '#b4d6ec')]); sky = mix(cl, bl, blue*.94)
        calm = (1-ss(.42, .66, u))*(1-ss(930, 1075, r_)); flat = G(sky, 80*k); sky = mix(sky, flat*.55+hx('#e3ecf3')*.45, calm*.58); top = 1-ss(-60, 200, r_); sky = mix(sky, hx('#dfe8ef')[None, None], top*.8); warm = ss(880, 1050, r_)*.22; sky = mix(sky, hx('#f8f0e4')[None, None], warm*(1-blue)); sky = mix(sky, nd.gaussian_filter1d(sky, 60*k, axis=1), ss(1052, 1078, r_)).astype(np.float32)
        C, h, a = sky.copy(), zero(), zero(1.); go(C, h, a, sky, zero(99.), [150, 88, 48, 26, 15], (N1-.5)*.5, .62, .034, 4.2, jit=.022, wob=.32, dry=.62, body=.75, fs=(7, 34), full=2, detail=1+.35*ss(820, 1000, r_)-.3*calm); soft = .22+.40*calm; return {'sky': (mix(C, G(C, 5*k), soft), h, a, .20-.09*calm)}
    out = {}; low = r_ > HZ
    # ---------------------------------------------------------------- sea, coast and plain
    if part == 'plain':
        A = samp(Z['plate'].astype(np.float32)/255); l = A@LW; rr = r_
        coast = [(0, 1372), (60, 1364), (120, 1358), (250, 1352), (400, 1352), (450, 1350), (520, 1345), (620, 1336), (660, 1330), (690, 1322), (720, 1318), (790, 1310), (810, 1303), (830, 1292), (870, 1285), (915, 1282), (955, 1278), (945, 1272), (900, 1268), (852, 1265), (880, 1258), (920, 1252), (950, 1243), (1000, 1236), (1060, 1225), (1100, 1215), (1130, 1207), (1142, 1202), (1120, 1195), (1105, 1186), (1120, 1180), (1150, 1170), (1180, 1160), (1200, 1156), (1250, 1153)]
        cx = np.array([1250, 1330, 1420, 1618, 1912, 2206, 2485, 2510]); cy = np.array([1153, 1147, 1143, 1136, 1133, 1125, 1114, 1113]); xs = np.arange(1250, 2511, 6); w = np.random.default_rng(3).normal(0, 1, len(xs)); ys = PchipInterpolator(cx, cy)(xs)+nd.gaussian_filter1d(w, 1.6)*1.7+nd.gaussian_filter1d(w[::-1], 5)*2.6; pts = [(-20, HZ-40)]+[(-20, 1373)]+coast+list(zip(xs, ys))+[(2520, HZ-40)]
        q = 3; I = Image.new('L', (W*q, H*q), 0); ImageDraw.Draw(I).polygon([(x*k*q, (y-L0)*k*q) for x, y in pts], fill=255); sf = np.asarray(I.resize((W, H), Image.BOX)).astype(np.float32)/255; low = rr > HZ; sea = (sf > .5); land = low & ~sea; f0 = lambda im, s: G(im, s*k+.35)
        hp = l-G(l, 12*k); dist = sdist(sea)/k; surf = ss(.055, .18, hp)*ss(.46, .62, l)*((dist > -9) & (dist < 62) & (rr > 1140) & (xx < 1300)); far = np.clip((rr-HZ)/300, 0, 1); ref = zero()[..., None]+hx('#c9dcea')
        # the water: pale at the horizon, bluer nearer, greener over the reef, with the photo's cloud shadows
        t = np.clip(far*1.02+(G(l, 90*k)-G(l, 9*k))*1.0+(N1-.5)*.15, 0, 1); w_ = ramp(t, [(0, '#a3c8e2'), (.12, '#93bcdd'), (.42, '#77a9d3'), (.8, '#669dca'), (1, '#639ac7')]); reef = np.exp(-np.clip(dist, 0, 300)/30)*.72*ss(.25, .6, far); w_ = mix(w_, hx('#8fc4cb')[None, None], np.clip(reef, 0, .8))
        # the plain: fields flattened to clean strips; their own hues over sage and straw; haze put back with distance
        F = simple(A, 2.6*k, 9*k); Af = np.stack([nd.gaussian_filter(F[..., c], (1.0*k, 3.2*k)) for c in range(3)], -1); lf = Af@LW; ch = Af-lf[..., None]; w1 = G(land.astype(np.float32), 130*k)+1e-3; cast = G(ch*land[..., None], 130*k)/w1[..., None]; lo = G(lf*land, 130*k)/w1; sd = np.sqrt(G(((lf-lo)**2)*land, 130*k)/w1)+.02; t = np.clip(.46+(lf-lo)/(sd*4.6)+(lo-.42)*.5+(N2-.5)*.04, 0, 1)
        p = ramp(t, [(0, '#728f73'), (.28, '#86a07a'), (.52, '#9bb082'), (.76, '#b4bf8d'), (1, '#d3d2a4')])+np.clip(G(ch-cast, 2.5*k), -.09, .09)*np.array([1.15, .9, .75], np.float32); dk = ss(1440, 1600, rr); p2 = tone(simple(A, 4*k, 5*k), land & (rr > 1390), [(0, '#587a68'), (.40, '#779670'), (.76, '#a3b27a'), (1, '#cbcb93')], own=.35, nz=.06); p = mix(p, p2, dk)
        haze = np.clip(.50*(1-ss(1130, 1290, rr))+.06+.10*(1-ss(1290, 1480, rr)), 0, 1); p = mix(np.clip(p, 0, 1), hx('#bccfd6')[None, None], haze); hills = land & (rr < np.interp(X, [1090, 1180, 1300, 1500, 2500], [1186, 1194, 1202, 1216, 1222])[None]+(N2-.5)*34); f = G(hills.astype(np.float32), 4*k)*land; p = mix(p, tone(simple(A, 2.5*k, 5*k), hills, [(0, '#7d9c98'), (.5, '#93ada1'), (1, '#b1c4a9')], hp=40, own=.12, nz=.08), np.clip(f*1.0, 0, .90)); air = np.exp(-np.clip(-dist, 0, 400)/26)*(X[None] > 1250)*land; p = mix(p, hx('#a9c1cf')[None, None], .55*air)
        ref = np.where(sea[..., None], w_, p).astype(np.float32); ref = np.where(low[..., None], ref, fill(ref, low, 1)); edge = np.clip((rr-HZ)*k+.5, 0, 1).astype(np.float32); open_ = lambda m: np.where(rr < HZ+30, np.maximum(sdist(m | ~low), 0)+0., sdist(m)).astype(np.float32)
        C, h, a = ref.copy(), zero(), zero(1.); go(C, h, a, fill(ref, sea, 3*k), open_(sea), [58, 32, 18, 11], (N1-.5)*.08, .88, .024, 5.2, spill=1.4, jit=.028, wob=.10, dry=.6, body=.8)
        slope = ss(1420, 1540, rr); dt = 1+.35*(G(surf, 5*k) > .03)+.15*(rr < 1330); go(C, h, a, fill(ref, land, 3*k), sdist(land), [44, 25, 14, 8.5], (N1-.5)*(.16+.9*slope), .74-.40*slope, .040, 3.3, spill=1.5, jit=.040, wob=.16, body=.95, detail=dt, fs=(2., 12))
        # tree lines between the fields: only the long dark ones in the photo, each drawn as one or two loose strokes
        ln = zero(99.); pl = Z['plate'].astype(np.float32); l0 = G(pl@LW/255, .8); bt = nd.grey_closing(l0, size=(11, 1))-l0; lab, n = nd.label(nd.binary_closing(bt > .062, np.ones((1, 7)))); ob = nd.find_objects(lab); m = 0
        for i, (sy, sx) in enumerate(ob):
            w_px, y0 = sx.stop-sx.start, (sy.start+sy.stop)/2
            if w_px < 34 or not 1212 < y0 < 1492 or (sy.stop-sy.start) > .42*w_px: continue
            q = lab[sy, sx] == i+1; xs = np.linspace(4, w_px-5, max(4, min(9, w_px//14))).astype(int); path = [(sx.start+x, sy.start+np.flatnonzero(q[:, max(0, x-3):x+4].any(1)).mean()) for x in xs if q[:, max(0, x-3):x+4].any()]
            if len(path) < 3: continue
            xm = path[len(path)//2][0]; yl = [y-LEVEL(x) for x, y in path]; nr = np.clip((y0-1212)/250, 0, 1); iy, ix = min(H-1, max(0, int((yl[len(yl)//2]-L0)*k))), min(W-1, int(xm*k))
            if dist[iy, ix] > -12: continue
            fade = ss(1212, 1236, y0)*(1-ss(1440, 1492, y0)); c = (hx('#86a18a')*(1-nr)+hx('#5f8069')*nr)*rng.uniform(.96, 1.05); mark(C, h, a, ln, [(x*k, (y-L0)*k) for (x, _), y in zip(path, nd.gaussian_filter1d(np.array(yl), 1.))], (2.6+2.6*nr)*k*rng.uniform(.8, 1.25), c, op=.62*fade, dry=.35); m += 1
        print('tree lines', m)
        # surf: small loose whites that follow the breaking water
        th = flow(np.repeat(G(surf, 1.5*k)[..., None], 3, -1), .8, 5*k, zero(-.10), .25); c0 = np.argwhere(surf > .22); c0 = c0[rng.permutation(len(c0))]; used = np.zeros((H, W), bool); wh = [hx('#ffffff'), hx('#fafcfb'), hx('#eaf3f5')]; q = max(1, int(1.7*k))
        for y, x in c0:
            if used[y, x]: continue
            used[max(0, y-q):y+q+1, max(0, x-3*q):x+3*q+1] = True; s = surf[y, x]; an = th[y, x]; an = an-math.pi if an > math.pi/2 else an; an = float(np.clip(an, -.5, .35)); ll = (4.5+8*s)*k*rng.uniform(.6, 1.4); dx, dy = math.cos(an)*ll, math.sin(an)*ll; mark(C, h, a, ln, [(x-dx, y-dy), (x, y-.4*k), (x+dx, y+dy)], (1.7+2.1*s)*k*rng.uniform(.75, 1.25), wh[rng.integers(3)], op=.42+.52*s, dry=.45)
        # the towns: pale flecks where the photo has roofs
        l0 = pl@LW/255; hp0 = l0-G(l0, 7); yy0, xx0 = np.mgrid[0:1875, 0:2500]; rf = (hp0 > .085) & (l0 > .50) & (yy0 > 1322) & (yy0 < 1452) & (xx0 > 330) & (xx0 < 1250) & (pl.max(-1)-pl.min(-1) < 62); lab, n = nd.label(rf); ar = nd.sum(rf, lab, range(1, n+1)); cen = np.array(nd.center_of_mass(rf, lab, range(1, n+1))); ro = [hx(s) for s in ('#f7f5ee', '#efede6', '#e4e8e7', '#f0dfcd', '#dfc4b1')]; m = 0
        for i in np.argsort(-ar)[:430]:
            y0, x0 = cen[i]
            if ar[i] < 4 or dist[min(H-1, max(0, int((y0-L0)*k))), min(W-1, int(x0*k))] > -4: continue
            s = np.clip(math.sqrt(ar[i]), 2.4, 8.5)*k; x, y = x0*k, (y0-L0)*k; mark(C, h, a, ln, [(x-s*.8, y), (x, y+rng.uniform(-.3, .3)*k), (x+s*.8, y)], s*.78, ro[rng.integers(5)], op=rng.uniform(.55, .9), dry=.15); m += 1
        # two roads, and the wind turbines: a tower and three blades each
        for pts, w in (([(590, 1425), (584, 1450), (575, 1480), (562, 1512)], 4.6), ([(1085, 1335), (1100, 1368), (1094, 1392), (1078, 1424)], 3.4)): mark(C, h, a, ln, [(x*k, (y-L0)*k) for x, y in pts], w*k, hx('#d9ddd2'), op=.55, dry=.1)
        tb = []
        for t in sorted(Z['turbines'], key=lambda t: t[1]-t[2]): tb += [t] if all(abs(t[0]-o[0]) > 17 or abs(t[2]-o[2]) > 24 for o in tb) else []        # tallest first, none on top of another
        for x, y0, y1 in sorted(tb, key=lambda t: t[2]):
            y0, y1 = y0-LEVEL(x), y1-LEVEL(x); hh = np.clip((y1-y0)*1.36, 20, 32); base = (y1+1-L0)*k; X0 = x*k; hub = base-hh*.70*k; bl = hh*.37*k; an = rng.uniform(0, 2.09); c = hx('#fdfefd')
            mark(C, h, a, ln, [(X0, base), (X0+.1, (base+hub)/2), (X0, hub)], 2.0*k, c, op=.95, dry=.02)
            for j in range(3): t_ = an+j*2.094; mark(C, h, a, ln, [(X0, hub), (X0+math.cos(t_)*bl*.5, hub+math.sin(t_)*bl*.5), (X0+math.cos(t_)*bl, hub+math.sin(t_)*bl)], 1.5*k, c, op=.9, dry=.25)
        print('roofs', m, 'surf px', len(c0)); out['plain'] = (C, h, edge, .34); return out
    A = samp(photo); under = lambda rf, e: (rf.copy(), zero(), e.copy())
    if part == 'hill':
        m, e = cut(Z['hill']); shr, _ = cut(nd.binary_dilation(Z['shrub'], iterations=9)); q = m & ~shr; rf = tone(simple(A, 4.5*k, 4.5*k), q, [(0, '#4f6b5a'), (.38, '#6f8861'), (.74, '#a0ab6e'), (1, '#cdc98a')], hp=60, low=.5, own=.45, nz=.08); d = np.clip(sdist(m)/k/150, 0, 1); rf = mix(rf, hx('#bccac3')[None, None], .16*(1-d)); rf = fill(rf, q, 8*k); C, h, a = under(rf, e); go(C, h, a, rf, sdist(m), [44, 25, 14, 9], zero(-.62)+(N1-.5)*1.1, .30, .048, 3.0, spill=3.5, jit=.06, wob=.5, fs=(2., 12)); out['hill'] = (C, h, a, .42); return out
    ln = zero(99.); P_ = lambda pts: [(x*k, (y-L0)*k) for x, y in pts]
    def twig(C, h, a, pts, w0, w1, c, op=.92):                       # a branch that thins toward its end
        p = np.array(pts, float); t = np.linspace(0, 1, len(p)); f = PchipInterpolator(t, p); n = max(3, len(p)*2)
        for i in range(n): q = f(np.linspace(i/n, (i+1.15)/n if i < n-1 else 1, 4)); mark(C, h, a, ln, P_(q), (w0+(w1-w0)*(i+.5)/n)*k, c*rng.uniform(.94, 1.06), op=op, dry=.05, body=.7)
    m, e = cut(Z['ridge']); rf = tone(simple(A, 3*k, 3*k), m, [(0, '#3f5f50'), (.34, '#5d7d58'), (.68, '#8fa366'), (.9, '#b9c480'), (1, '#d3d898')], hp=70, low=.40, own=.45, nz=.06); rf = fill(rf, nd.distance_transform_edt(m) > 6*k, 4*k); C, h, a = under(rf, e); wood = hx('#62685a')
    for pts, w0, w1 in (([(98, 1474), (92, 1448), (97, 1424), (94, 1408), (104, 1396), (112, 1384)], 6, 3), ([(94, 1412), (86, 1400), (80, 1392)], 3.4, 2), ([(98, 1424), (112, 1412), (124, 1402), (138, 1394)], 3.6, 2), ([(94, 1446), (80, 1442), (70, 1434)], 3.2, 2), ([(140, 1440), (146, 1424), (160, 1412)], 4, 2.4)): twig(C, h, a, pts, w0, w1, wood)
    for cx, cy, rx, ry, n in ((106, 1377, 27, 9, 34), (82, 1391, 13, 6, 12), (136, 1391, 14, 6, 13), (67, 1431, 11, 6, 9), (162, 1405, 14, 9, 14)):      # wind-swept crowns
        for q in rng.normal(0, .5, (n, 2)): x, y, s = cx+q[0]*rx, cy+q[1]*ry, rng.uniform(5, 9); an = rng.uniform(-.45, .15); mark(C, h, a, ln, P_([(x-s*math.cos(an), y-s*math.sin(an)), (x, y-.8), (x+s*math.cos(an), y+s*math.sin(an))]), s*.62*k, [hx('#56735a'), hx('#6c8860'), hx('#879a63'), hx('#a3b076')][min(3, int(np.clip(1.6-q[1]*1.6+rng.uniform(-.6, .6), 0, 3)))], op=.88, dry=.35)
    go(C, h, a, rf, sdist(m), [42, 24, 14, 9, 6], zero(.55)+(N1-.5)*1.2, .25, .050, 2.6, spill=3.2, jit=.06, wob=.5, fs=(1.8, 9)); out['ridge'] = (C, h, a, .42)
    m, e = cut(Z['shrub']); rf = tone(simple(A, 2.2*k, 2.2*k), m, [(0, '#36543f'), (.24, '#4d6d45'), (.50, '#7f994e'), (.76, '#b3c26c'), (.93, '#dce09b'), (1, '#efefbf')], hp=110, low=.30, own=.40, nz=.03, fine=.5, g=.95); rf = fill(rf, nd.distance_transform_edt(m) > 2.6*k, 1.5*k); C, h, a = under(rf, e); wood = hx('#5d5f49')
    for pts, w0, w1 in (([(1500, 1745), (1530, 1722), (1552, 1700), (1564, 1672)], 5, 3), ([(1312, 1552), (1330, 1586), (1356, 1614), (1392, 1646)], 3.4, 4), ([(990, 1636), (1004, 1672), (1030, 1706), (1058, 1742)], 6, 9), ([(1072, 1640), (1074, 1690), (1076, 1770)], 12, 15), ([(1196, 1536), (1222, 1556), (1248, 1592)], 3, 3.4)): twig(C, h, a, pts, w0, w1, wood)
    go(C, h, a, rf, sdist(m), [26, 16, 11, 7.5, 5.2], zero(-1.2)+(N1-.5)*.8, .08, .040, 2.6, spill=1.6, jit=.05, wob=.22, dry=.32, fs=(1.1, 4), detail=zero(1.15)); out['shrub'] = (C, h, a, .46); return out
def lit(C, h, amt, az=-2.2):                                         # low light across the paint
    h = nd.gaussian_filter(h, .8); gy, gx = np.gradient(h); s = -(gx*math.cos(az)+gy*math.sin(az))*amt; return np.clip(C*(1+np.clip(s, -.12, .14))[..., None], 0, 1)
if __name__ == '__main__':
    t0 = time.time(); W = int(sys.argv[1]); o = sys.argv[2]; os.makedirs(o, exist_ok=True)
    for n, (C, h, a, amt) in paint(W, sys.argv[3]).items():
        c = (lit(C, h, amt)*255+.5).astype(np.uint8)
        if n == 'sky': Image.fromarray(c).save(f'{o}/{W}-sky.png', compress_level=1)
        else: Image.fromarray(np.dstack([c, (np.clip(a, 0, 1)*255+.5).astype(np.uint8)]), 'RGBA').save(f'{o}/{W}-{n}.png', compress_level=1)
    print(sys.argv[3], round(time.time()-t0, 1), 's')

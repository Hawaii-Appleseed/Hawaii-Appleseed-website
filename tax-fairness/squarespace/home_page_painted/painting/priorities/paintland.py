"""Our Priorities, in pieces: the sky, the Capitol with its lawn (see-through above the roof), the sign boards, and a stake with its sign's shadow. The words are live text on the page.
python -W ignore -I -B paintland.py NAME ...     NAME: sky, sky-phone, land, land-phone (each land in two strips: land:top, land:lawn), join, join-phone, boards, post, post-phone
references: node land.mjs land.json -> ref/. Out: planes/NAME.png."""
import sys, json, os, time, numpy as np
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../coast'); sys.path.insert(0, S); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from scipy import ndimage as nd
from PIL import Image
from paint import hx, ss, G, mix, ramp, noise, fill, sdist, lit, LW
from scenes import go, warp, quiet
D = os.path.join(os.environ['TFC_WORK'], ''); J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'land.json'))); FLOOR = hx('#f7f4ea')
MARK = {'stone': (1, 0, 0), 'floor': (0, 1, 0), 'pool': (0, 0, 1), 'far': (0, 1, 1), 'panel': (1, 0, .5), 'lawn': (0, .5, 0), 'stake': (.5, .5, 0)}
GRASS = [(0, '#6f9270'), (.25, '#8daa78'), (.5, '#abc185'), (.75, '#c6d39a'), (1, '#dee4b6')]
STONE = [(0, '#3d4a66'), (.13, '#515d78'), (.27, '#7c8396'), (.42, '#aca8a6'), (.55, '#cdc2b0'), (.70, '#e6dac4'), (.85, '#f8efdc'), (1, '#fffaec')]
# where the pictures are cut, in the drawing's own pixels (1483 wide for the laptop, 406 for the phone): top, seam, foot; k is the brush
CUT = {'land': (294, 760, 1400, 2880/1483, .5*2880/1483), 'land-phone': (24, 214, 1040, 1200/406, .294*1200/406)}
def load(n, y0=None, y1=None): i = Image.open(D+'ref/'+n+'.png').convert('RGBA'); i = i if y0 is None else i.crop((0, y0, i.width, y1)); return np.asarray(i).astype(np.float32)/255
def rows(shape, cy, cx, seed, oct=3):                                 # noise drawn out sideways: grass, water, wood
    r = np.random.default_rng(seed); out = np.zeros(shape, np.float32); tot = 0; amp = 1.
    for o in range(oct): n = (int(shape[0]/cy)+4, int(shape[1]/cx)+4); out += amp*nd.zoom(r.random(n).astype(np.float32), (shape[0]/(n[0]-3), shape[1]/(n[1]-3)), order=3)[:shape[0], :shape[1]]; tot += amp; amp *= .55; cy, cx = max(3, cy/2), max(6, cx/2)
    return np.clip(out/tot, 0, 1)
def save(name, C, h, A=None, amt=.24):
    c = (np.clip(lit(C, h, amt), 0, 1)*255+.5).astype(np.uint8); c = c if A is None else np.dstack([c, (np.clip(A, 0, 1)*255+.5).astype(np.uint8)]); os.makedirs(D+'pic', exist_ok=True); Image.fromarray(c, 'RGB' if A is None else 'RGBA').save(D+'planes/'+name+'.png', compress_level=1)
def clouds(ref, hy, k, seed, spots, y0=0):                            # trade-wind clouds: flat below, piled above, lit from the left
    H, W = ref.shape[:2]; r = np.random.default_rng(seed); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); n1, n2 = noise((H, W), 120*k, seed+3), noise((H, W), 34*k, seed+4)
    for cx, cy, w, h, op in spots:
        cx, cy, w, h = cx*W, y0+cy*hy, w*W, h*hy; m = np.zeros((H, W), np.float32); X, Y = xx+(n1-.5)*90*k+(n2-.5)*26*k, yy+(n1[::-1]-.5)*60*k+(n2[::-1]-.5)*22*k
        for i in range(17): u = r.uniform(-1, 1); q = h*(.30+.42*r.random())*(1-.62*abs(u)**1.4); x0 = cx+u*w*.5; y_ = cy-q*.62-h*.34*r.random()*(1-abs(u)); m = np.maximum(m, np.clip(1.25-np.sqrt(((X-x0)/(q*1.55))**2+((Y-y_)/q)**2), 0, 1))
        m = np.clip(m*2.1, 0, 1)*(1-ss(cy-h*.02, cy+h*.10, yy+(n2-.5)*16*k)); b = G(m, 9*k); gy, gx = np.gradient(G(m, 15*k)); sh = np.clip(.60+(gx*.9+gy*.8)*15*k-.36*ss(cy-h*.62, cy, yy), 0, 1); ref = mix(ref, ramp(sh, [(0, '#c6d4e3'), (.35, '#dbe5ee'), (.62, '#f3f4f1'), (1, '#fffdf7')]), (b*op).astype(np.float32))
    return ref.astype(np.float32)
SPOTS = {'big': [(.20, .62, .42, .22, .9), (.90, .80, .30, .22, .9), (.56, .26, .30, .10, .5)], 'phone': [(.16, .80, .56, .30, .9), (.95, .52, .42, .28, .85)]}
AIR = [(0, '#e4eef6'), (.12, '#d5e5f2'), (.32, '#c8def0'), (.62, '#deeaf3'), (.86, '#eff3f1'), (1, '#f7f3e9')]
def air(H, W, y0, hy, k, spots, seed=7): v = np.clip((np.arange(H)[:, None]-y0)/hy, 0, 1)*np.ones((1, W)); return clouds(ramp(np.clip(v+(rows((H, W), 90*k, 700*k, seed)-.5)*.16, 0, 1), AIR), hy, k, seed, spots, y0)
def sky(name, W, H, y0, hy, k, spots):                                # y0 to y0 + hy: from the top of the sky to the horizon; above that it stays pale
    ref = air(H, W, y0, hy, k, spots); C, h, A = ref.copy(), np.zeros((H, W), np.float32), np.ones((H, W), np.float32); go(C, h, A, ref, np.full((H, W), 99., np.float32), [s*k for s in (120, 66, 36, 20, 12)], (noise((H, W), 260*k, 8)-.5)*.6, .50, .030, 4.0, spill=2*k, jit=.022, wob=.34, dry=.62, body=.7, fs=(5*k, 26*k), full=2, seed=1); save(name, C, h)
def stone(raw):
    l = raw@LW; base = ramp(np.clip(l*1.02, 0, 1), STONE); q = quiet(raw); warm = np.clip((raw[..., 0]-raw[..., 2]-.13)/.16, 0, 1)*(l < .50); glass = np.clip((raw[..., 2]-raw[..., 0]-.03)/.08, 0, 1)
    c = mix(base*.80+q*.20, base*.14+q*.52+hx('#b5805f')*.34, warm*.92); return mix(c, ramp(np.clip(l*1.5, 0, 1), [(0, '#3d4f70'), (.5, '#6783a3'), (1, '#c0d4e4')]), glass*.8).astype(np.float32)
def grass(shape, l, near, k, y=0): H, W = shape; tg = np.clip((l-.40)/.46, 0, 1)*.86+(noise((H, W), 60*k, 7)-.5)*.10+(rows((H, W), 9*k, 130*k, 13)-.5)*.30*(.35+.65*near); return mix(ramp(np.clip(tg, 0, 1), GRASS), hx('#dfe6cf')[None, None], (.42*(1-ss(.0, .22, near))).astype(np.float32))
def mow(C, h, A, ref, m, k): go(C, h, A, fill(ref, m, 2*k), sdist(m), [s*k for s in (34, 19, 11, 6.5)], np.zeros(m.shape, np.float32), .72, .036, 3.4, spill=1.6*k, jit=.045, wob=.20, dry=.5, body=.7, fs=(2*k, 9*k), full=2, seed=11)
def land(name, part):
    q = J[name]; top, seam, foot, s, k = CUT[name]; pad = 26; y0, y1 = (top, seam+pad) if part == 'top' else (seam-pad, foot); r0, r1 = round(y0*s), round(y1*s); hz = q['hz']*q['h']; deep = 420 if name == 'land' else 344     # deep: how much lawn the first picture had, for the same shading
    a, m = warp([load(name, r0, r1), load(name+'-id', r0, r1)], .9*k, 70*k, 5); H, W = a.shape[:2]; z = np.zeros((H, W), np.float32); near = np.clip(((np.arange(H)[:, None]+r0)/s-hz)/deep, 0, 1).astype(np.float32)*np.ones((1, W), np.float32)
    if part == 'lawn': l = G(a[..., :3]@LW, 1.6*k); ref = grass((H, W), l, near, k); C, h, A = ref.copy(), z.copy(), z+1; mow(C, h, A, ref, np.ones((H, W), bool), k); return save(name+'-lawn', C, h, A)
    keys = list(MARK); w = np.stack([np.abs(m[..., :3]-np.array(MARK[n], np.float32)).sum(-1) for n in keys]).argmin(0); on = m[..., 3] > .5; R = {n: on & (w == i) for i, n in enumerate(keys)}; al = np.clip(a[..., 3], 0, 1); hy = hz*s-r0
    N2 = noise((H, W), 60*k, 4); raw = fill(a[..., :3], a[..., 3] > .97, .5); l = raw@LW; back = air(H, W, -r0, hz*s, k, []); C = z[..., None]*np.ones(3, np.float32)
    ref = stone(raw); wood = ramp(np.clip((fill(raw, R['panel'], .5)@LW)*1.15, 0, 1), [(0, '#5a4a4c'), (.18, '#80675f'), (.36, '#a08072'), (.60, '#b4937f'), (1, '#c9aa92')]); ref = np.where(R['panel'][..., None], wood, ref)
    f = np.clip(fill(raw, R['floor'], .6)@LW+(noise((H, W), 170*k, 5)-.5)*.05, 0, 1); fl = ramp(f, [(0, '#8290ab'), (.35, '#9fabbf'), (.55, '#bfc6cf'), (.72, '#ddd8cc'), (.82, '#f0e7d6'), (.89, '#f8f2e5'), (1, '#fcf9f0')]); ref = np.where(R['floor'][..., None], mix(fl, FLOOR[None, None], z+.25), ref)
    if R['pool'].any():                                               # the pools give back the building and the sky, broken by small ripples
        mr = np.asarray(Image.open(D+'ref/'+name+'-mirror.png').convert('RGBA'))[::-1][r0:r1].astype(np.float32)/255; dx = (rows((H, W), 5*k, 70*k, 3)-.5)*22*k; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); mr = np.stack([nd.map_coordinates(mr[..., i], [Y, X+dx], order=1) for i in range(4)], -1); sk = back[np.clip((2*hy-Y).astype(int), 0, H-1), X.astype(int)]; wt = mix(sk*.86+hx('#8fb6d6')*.14, stone(mr[..., :3])*.80+hx('#7fa6c6')*.20, np.clip(mr[..., 3], 0, 1).astype(np.float32)); wt = mix(wt, hx('#f6fafb')[None, None], (ss(.70, .82, rows((H, W), 4*k, 90*k, 9))*.35).astype(np.float32)); ref = np.where(R['pool'][..., None], wt, ref); del mr, wt, sk, dx, X, Y
    g_ = R['far']; haze = back[np.clip(int(hy)-3, 0, H-1)][None]*np.ones((H, 1, 1), np.float32); ref = np.where(g_[..., None], mix(ramp(np.clip(l*1.15+(noise((H, W), 9*k, 3)-.5)*.36, 0, 1), [(0, '#6d8d73'), (.4, '#8fac84'), (.7, '#b3c79b'), (1, '#dbe3bd')]), haze, z+.34), ref); del back, haze
    lawn = R['lawn']; ref = np.where(lawn[..., None], grass((H, W), G(fill(raw, lawn, 1)@LW, 1.6*k), near, k), ref).astype(np.float32); ref = fill(ref, on, 1); C, h, A = ref.copy(), z.copy(), al.copy()
    mow(C, h, A, ref, lawn, k)
    for r, sz, ba, bk, T, ln, sp, seed in ((R['floor'], (64, 36, 20, 11), z, .45, .020, 4.6, 1.0, 2), (R['pool'], (22, 13, 7.5, 4.6), z, .92, .030, 4.6, .8, 3), (g_, (16, 10, 6.5, 4.4), (N2-.5)*4., .5, .05, 1.7, 1.6, 4)):
        if r.sum() > 400: go(C, h, A, fill(ref, r, 1.5*k), sdist(r), [s_*k for s_ in sz], ba, bk, T, ln, spill=sp*k, jit=.014 if seed == 2 else .028, wob=.12, dry=.55, body=.55 if seed == 2 else .8, fs=(2*k, 10*k), full=2 if seed == 2 else 1, seed=seed)
    b = R['stone'] | R['panel']; go(C, h, A, fill(ref, b, 1.2*k), sdist(b), [s_*k for s_ in (34, 19, 11, 6.6, 4.2, 2.6)], z, .06, .030, 3.4, spill=1.0*k, jit=.030, wob=.10, dry=.42, body=.95, fs=(1.1*k, 5*k), full=1, seed=5)
    save(name+'-top', C, h, A)
def join(name):                                                       # the building's strip runs into the lawn's over a few brush widths
    top, seam, foot, s, k = CUT[name]; pad = 26; a, b = (np.asarray(Image.open(D+f'planes/{name}-{p}.png')).astype(np.float32) for p in ('top', 'lawn')); r0, r1 = round((seam-pad)*s)-round(top*s), a.shape[0]; H = r0+b.shape[0]; o = np.zeros((H, a.shape[1], 4), np.float32); o[:r1] = a; w = np.clip((np.arange(r0, r1)-r0)/(r1-r0), 0, 1)[:, None, None]; w = w*w*(3-2*w); w = np.clip(w+(noise((r1-r0, a.shape[1]), 24*k, 3)[..., None]-.5)*.5*(1-np.abs(2*w-1)), 0, 1); o[r0:r1] = a[r0:]*(1-w)+b[:r1-r0]*w; o[r1:] = b[r1-r0:]; Image.fromarray((o+.5).clip(0, 255).astype(np.uint8), 'RGBA').save(D+f'planes/{name}.png', compress_level=1); print(name, o.shape)
def boards():                                                         # painted plywood: brushed sideways, the edge a hand's width of paint off true
    k = 1.5; W, H = 1290, 800; p = 12
    for name, a_, b_, seed in (('white', '#fefcf6', '#f1efe8', 21), ('blue', '#366cb0', '#2a5b9d', 24)):
        m = np.zeros((H, W), np.float32); m[p:-p, p:-p] = 1; m, = warp([m[..., None]], 3.2, 90, seed); on = m[..., 0] > .5; z = np.zeros((H, W), np.float32); g = np.linspace(0, 1, H)[:, None]*np.ones((1, W)); t = np.clip(g*.70+(noise((H, W), 260*k, seed)-.5)*.5+(rows((H, W), 5*k, 120*k, seed)-.5)*.40, 0, 1)[..., None].astype(np.float32); ref = (hx(a_)*(1-t)+hx(b_)*t).astype(np.float32)
        C, h, A = ref.copy(), z.copy(), np.clip(G(on.astype(np.float32), .7), 0, 1); go(C, h, A, ref, sdist(on), [s*k for s in (30, 16, 9, 5, 2.8)], z, .10, .020, 4.6, spill=.6*k, jit=.012, wob=.05, dry=.5, body=.75, fs=(1.5*k, 7*k), full=2, seed=seed); save('board-'+name, C, h, A, .22)
def post(name, k, box):                                               # one stake, the grass at its foot and the shadow its sign throws, see-through
    a, b, m = warp([load(name), load(name+'-none'), load(name+'-id')], .9*k, 70*k, 5); x0, y0, x1, y1 = box; a, b, m = a[y0:y1, x0:x1], b[y0:y1, x0:x1], m[y0:y1, x0:x1]; H, W = a.shape[:2]; z = np.zeros((H, W), np.float32); yy = np.arange(H)[:, None]*np.ones((1, W)); xx = np.arange(W)[None]*np.ones((H, 1))
    sk = np.abs(m[..., :3]-np.array(MARK['stake'])).sum(-1) < .2; shut = nd.binary_dilation(sk, iterations=int(4*k)); dens = np.clip(1-(a[..., :3]@LW)/np.maximum(b[..., :3]@LW, .05), 0, 1); dens = np.where(shut, 0, dens)[..., None]; dens = fill(dens, ~shut, 3*k)[..., 0]; full = np.percentile(dens[dens > .1], 90); sh = np.clip(G(dens, 2.5*k)/full, 0, 1)
    ys, xs = np.nonzero(sk); f_, xa, xb = ys.max(), xs.min(), xs.max(); r_ = np.random.default_rng(5); st = max(2, int(2.4*k)); jag = lambda lo, hi: np.interp(np.arange(W), np.arange(0, W, st), r_.uniform(lo, hi, len(range(0, W, st))))[None]*k
    streak = rows((H, W), 6*k, 95*k, 9); on = G(sh, 6*k) > .06; tone = np.clip(.10+(rows((H, W), 9*k, 130*k, 13)-.5)*.40+(noise((H, W), 60*k, 7)-.5)*.2, 0, 1); ref = ramp(tone, [(0, '#6b8f6c'), (.5, '#7d9f73'), (1, '#93b07c')]).astype(np.float32)
    C, h, A = ref.copy(), z.copy(), z.copy()
    if on.sum() > 400: go(C, h, A, ref, sdist(on), [s*k for s in (22, 13, 8, 5)], z, .74, .02, 4.2, spill=2.6*k, jit=.04, wob=.16, dry=.62, body=.7, fs=(2*k, 9*k), full=2, seed=2)
    A = G(A, 1.2*k)*.74*ss(.10, .92, G(sh, 5*k)+(streak-.5)*.62); cut = jag(3, 13); up = sk & (yy > f_-cut); sk = sk & ~up; env = np.clip(1-np.abs(xx-(xa+xb)/2)/((xb-xa)/2+17*k), 0, 1)**.6; tuft = (((yy > f_-jag(3, 24)*env) & (yy < f_+3.5*k*env) & (env > 0)) | up)
    wd = ramp(np.clip(fill(a[..., :3], sk, .5)@LW*1.1+(rows((W, H), 3*k, 60*k, 4).T-.5)*.22, 0, 1), [(0, '#7d614a'), (.45, '#b08a62'), (.7, '#d0ad7c'), (1, '#eed9b0')]).astype(np.float32); s_ = np.clip(G(sk.astype(np.float32), .6*k), 0, 1); C += (wd-C)*s_[..., None]; A = np.maximum(A, s_); h *= 1-s_; go(C, h, A, fill(wd, sk, .8*k), sdist(sk), [s*k for s in (7, 4.4, 2.8, 1.8)], z+1.57, .04, .03, 3.6, spill=.5*k, jit=.03, wob=.08, dry=.35, body=.9, fs=(1*k, 4*k), full=1, seed=14)
    dk = ss(.3, .8, sh); bl = mix(ramp(np.clip(.40+(rows((H, W), 40*k, 3.4*k, 31, 1)-.5)*.34, 0, 1), GRASS), ramp(np.clip(.22+(rows((H, W), 40*k, 3.4*k, 31, 1)-.5)*.30, 0, 1), GRASS), dk.astype(np.float32)); t_ = np.clip(G(tuft.astype(np.float32), .5*k), 0, 1)*.85; C += (bl-C)*(t_/np.maximum(np.maximum(A, t_), 1e-3))[..., None]; A = np.maximum(A, t_); go(C, h, A, fill(bl, tuft, .8*k), sdist(tuft), [s*k for s in (4.2, 2.8, 1.8)], z+1.57, .16, .05, 3.0, spill=1.0*k, jit=.05, wob=.18, dry=.3, body=.9, fs=(1*k, 4*k), full=1, seed=19)
    save(name, C, h, A, .22); print(name, (W, H), 'stake', (xa+xb)/2/W, (xb-xa+1)/W, 'foot', (f_+1)/H)
def draft(name):
    if name == 'sky': return sky(name, 2225, 1380, 249, 1011, .75, SPOTS['big'])
    if name == 'sky-phone': return sky(name, 1200, 900, 0, 800, .87, SPOTS['phone'])
    if ':' in name: return land(*name.split(':'))
    if name.startswith('join'): return join('land'+name[4:])
    if name == 'boards': return boards()
    if name == 'post': return post(name, 1.5, (3*140, 3*268, 3*700, 3*448))
    if name == 'post-phone': return post(name, 1.03, (round(3.5*70), round(3.5*262), round(3.5*520), round(3.5*382)))
    raise SystemExit('unknown '+name)
if __name__ == '__main__':
    for n in sys.argv[1:]: t0 = time.time(); draft(n); print(n, round(time.time()-t0, 1), 's', flush=True)

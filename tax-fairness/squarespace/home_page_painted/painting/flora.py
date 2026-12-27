"""Trees, hedges and the greenery far behind, painted leaf by leaf.
Tree shapes come from real models, boiled down by trees/boil.py (Poly Haven, public domain; trees/README.md): every leaf spray is a mark with a place, a direction and a size. Light is worked out inside the crown (how much foliage the sun and the sky have to pass through), then the marks are laid back to front as brush dabs, with the limbs in between."""
import numpy as np, math, sys, os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'coast'); sys.path.insert(0, S)
from numba import njit
from scipy import ndimage as nd
from strokes import dab
from paint import hx, G, ramp
F = os.path.join(os.environ['TFC_WORK'], 'trees', '')
TAN = math.tan(math.radians(11))
GREEN = [(0, '#6b8b73'), (.30, '#819e76'), (.58, '#9bb180'), (.82, '#b7c492'), (1, '#ced5a9')]
FAR = [(0, '#9ab5a3'), (.45, '#a8bfa4'), (.80, '#b7c8aa'), (1, '#c4d0b3')]
BARK = [(0, '#77726a'), (.5, '#988e7f'), (1, '#bdb09c')]
_C = {}


def shape(n):
    if n not in _C: _C[n] = {k: v for k, v in np.load(F+n+'.npz').items()}
    return _C[n]


class Cam:                                               # the scene's own camera (c/stage.js): eye at x, y, looking straight ahead; hz = where the horizon sits
    def __init__(s, q): s.k = q.get('dpr', 2); s.W, s.H = round(q['w']*s.k), round(q['h']*s.k); s.x, s.y, s.d, s.hz, s.t = q.get('x', 0), q.get('y', 5.4), q['d'], q['hz'], q.get('t', 2)
    def ppm(s, z): return s.H/2/TAN/(s.d-z)
    def to(s, p): m = s.ppm(p[..., 2]); return s.W/2+(p[..., 0]-s.x)*m, s.hz*s.H+(s.y-p[..., 1])*m, m
    def along(s, x, z0, z1): return np.clip((x-s.x)*s.H/2/TAN/np.where(np.abs(np.arange(s.W)-s.W/2) < 1, 1e-3, np.arange(s.W)-s.W/2), s.d-z1, s.d-z0).astype(np.float32)      # how far away a fence or hedge running straight back at x is, for each column of the picture


def sun(t):                                              # where the light comes from at the hour the scene is lit (same table as c/stage.js)
    T, AZ, EL = [0, 1, 2, 3], [-52, -40, -22, 34], [27, 42, 55, 46]; a, e = math.radians(np.interp(t, T, AZ)), math.radians(np.interp(t, T, EL)); return np.array([math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)])


def turn(p, yaw): c, s = math.cos(yaw), math.sin(yaw); return np.stack([p[..., 0]*c+p[..., 2]*s, p[..., 1], -p[..., 0]*s+p[..., 2]*c], -1)


class Air:                                               # how thick the foliage is, on a small grid
    def __init__(s, P, area, n=44):
        lo, hi = P.min(0)-.02, P.max(0)+.02; s.h = min(float((hi-lo).max())/n, float(hi[1]-lo[1])/9); N = np.ceil((hi-lo)/s.h).astype(int)+3; s.lo, s.n = lo, n; i = np.floor((P-lo)/s.h+1).astype(int); g = np.zeros(N, np.float32); np.add.at(g, (i[:, 0], i[:, 1], i[:, 2]), area/s.h**2); s.g = nd.gaussian_filter(g, .8); s.b = np.gradient(nd.gaussian_filter(s.g, 2.4))
    def at(s, P): return (P-s.lo)/s.h+1
    def through(s, P, d, step=1.3):
        q = s.at(P); T = np.zeros(len(P), np.float32)
        for a in np.arange(1.2, s.n, step): T += nd.map_coordinates(s.g, (q+d*a).T-.5, order=1, mode='constant')*step
        return T
    def out(s, P): q = s.at(P).T-.5; n = -np.stack([nd.map_coordinates(x, q, order=1) for x in s.b], 1); return n/(np.linalg.norm(n, axis=1, keepdims=True)+1e-6)


SKY = [np.array(d)/np.linalg.norm(d) for d in [(-.9, 1, .5), (.9, 1, .5), (0, 1, .9), (-.5, .35, 1.2), (.5, .35, 1.2), (0, 1.4, -.3)]]
def tones(P, area, sd, ks):                              # light on each leaf, 0 … 1 within the plant
    air = Air(P, area); vs = np.exp(-air.through(P, sd)*ks); vk = np.mean([np.exp(-air.through(P, d, 1.8)*ks*.8) for d in SKY], 0); n = air.out(P); q = .60*vs*(.45+.55*(np.clip(n@sd, -1, 1)*.5+.5))+.40*vk*(.6+.4*(n[:, 1]*.5+.5)); a, b = np.percentile(q, [4, 97]); return np.clip((q-a)/(b-a), 0, 1), air


@njit(cache=True, fastmath=True)
def raster(X, Y, Z, F, sh, W, H, x0, y0, zb, im):        # limbs: nearest surface at every point, with its shade
    for t in range(len(F)):
        a, b, c = F[t, 0], F[t, 1], F[t, 2]; ax, ay, bx, by, cx, cy = X[a]-x0, Y[a]-y0, X[b]-x0, Y[b]-y0, X[c]-x0, Y[c]-y0; D = (bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
        if abs(D) < 1e-9: continue
        for y in range(max(0, int(min(ay, by, cy))), min(H-1, int(max(ay, by, cy))+1)+1):
            for x in range(max(0, int(min(ax, bx, cx))), min(W-1, int(max(ax, bx, cx))+1)+1):
                u = ((x+.5-ax)*(cy-ay)-(y+.5-ay)*(cx-ax))/D; v = ((bx-ax)*(y+.5-ay)-(by-ay)*(x+.5-ax))/D
                if u < -.02 or v < -.02 or u+v > 1.02: continue
                z = Z[a]+(Z[b]-Z[a])*u+(Z[c]-Z[a])*v
                if z > zb[y, x]: zb[y, x] = z; im[y, x] = sh[t]


class Layer:                                             # a sheet of its own for each plant, laid over the picture when it is done
    def __init__(s, shp, c): s.C = np.zeros((*shp, 3), np.float32)+hx(c); s.h = np.zeros(shp, np.float32); s.A = np.zeros(shp, np.float32)
    def over(s, C, h, A): a = s.A; b = A*(1-a); n = a+b; C[:] = np.where(n[..., None] > 1e-4, (s.C*a[..., None]+C*b[..., None])/np.maximum(n, 1e-4)[..., None], C); h[:] = h*(1-a)+s.h*a; A[:] = n


def leaves(L, lim, cam, W3, Ax, area, tone, k, rng, size=9., cover=5., green=GREEN, limbs=None, bark=BARK, jit=.05, tj=.07, spill=1.2, op=(.80, .97), fat=(.46, .66)):
    """lay the marks back to front. W3: places, Ax: directions (metres); limbs: (zb, im, x0, y0) as drawn by raster, twice as fine"""
    X, Y, m = cam.to(W3); X2, Y2, _ = cam.to(W3+Ax*.05); dx, dy = X2-X, Y2-Y; ln = np.hypot(dx, dy)/(m*.05)+1e-6; an = np.arctan2(dy, dx); see = (X > -20) & (X < cam.W+20) & (Y > -20) & (Y < cam.H+20); s = size*k
    if see.sum() < 3: return
    gx, gy = np.floor(X[see]/(3*k)).astype(int), np.floor(Y[see]/(3*k)).astype(int); foot = len(np.unique(gx*100003+gy))*9*k*k; p = np.where(see, area, 0).astype(np.float64); n = int(min((p > 0).sum(), cover*max(foot, 50)/(s*s*.42))); o = rng.choice(len(W3), n, replace=False, p=p/p.sum()); o = o[np.argsort(W3[o, 2])]
    col = ramp(np.clip(tone+rng.normal(0, tj, len(tone)), 0, 1), green); zs = np.quantile(W3[o, 2], np.linspace(0, 1, 15)); zs[0] = -1e8; zs[-1] = 1e8; xs, ys = np.zeros(3), np.zeros(3); at = 0
    for i in range(14):
        if limbs is not None:
            zb, im, x0, y0 = limbs; sl = (zb >= zs[i]) & (zb < zs[i+1])
            if sl.any():
                h_, w_ = zb.shape[0]//2, zb.shape[1]//2; al = sl.reshape(h_, 2, w_, 2).mean((1, 3)).astype(np.float32); v = np.where(sl, im, 0).reshape(h_, 2, w_, 2).mean((1, 3))/np.maximum(al, .01); q = (slice(y0, y0+h_), slice(x0, x0+w_)); al = al*np.clip(lim[q]/(1.2*k)+.5, 0, 1); L.C[q] += (ramp(np.clip(v*1.25, 0, 1), bark)-L.C[q])*al[..., None]; L.A[q] += (1-L.A[q])*al; L.h[q] += (.30-L.h[q])*al*.6
        while at < n and W3[o[at], 2] < zs[i+1]:
            j = o[at]; at += 1; l = s*(.55+.45*min(1., ln[j]))*rng.uniform(.75, 1.25)*(1.25-.35*i/13); a = an[j]+rng.normal(0, .25); ux, uy = math.cos(a)*l*.5, math.sin(a)*l*.5; b = rng.normal(0, .06)*l; xs[:] = X[j]-ux, X[j]+b*math.sin(a), X[j]+ux; ys[:] = Y[j]-uy, Y[j]-b*math.cos(a), Y[j]+uy; c = col[j]*(1+rng.normal(0, jit)); dab(L.C, L.h, L.A, xs, ys, 3, l*rng.uniform(*fat), c[0], c[1], c[2], rng.uniform(*op), rng.uniform(0, 50), lim, spill*k, .35, .8)


def seat(V, T, flare):                                   # leave out the flat disc some models stand on; let the trunk widen into the ground instead
    T = T[V[T][:, :, 1].max(1) > .012]; lo = V[np.unique(T)]; lo = lo[lo[:, 1] < .07]; c = (lo.min(0)+lo.max(0))/2; V = V.copy(); f = 1+flare*np.clip(1-V[:, 1]/.05, 0, 1)**2; near = V[:, 1] < .05
    for i in (0, 2): V[near, i] = c[i]+(V[near, i]-c[i])*f[near]
    return V, T


def stem(name, x, z, tall, yaw, o):                      # where the trunk meets the ground, and how wide it is there (metres)
    M = shape(name); V, T = seat(M['V'], M['F'], o['seat']); lo = V[np.unique(T)]; lo = turn(lo[lo[:, 1] < .03], yaw)*tall; return x+(lo[:, 0].min()+lo[:, 0].max())/2, z+(lo[:, 2].min()+lo[:, 2].max())/2, (lo[:, 0].max()-lo[:, 0].min())/2


def tree(L, lim, cam, name, x, z, tall, yaw=0., o={}, k=1., seed=5):
    """one tree standing at x, z (metres). lim: how far each point of the picture lies inside the region the tree may cover"""
    M = shape(name); rng = np.random.default_rng(seed); sd = sun(cam.t); wide = np.array([o.get('wide', 1.), 1, o.get('wide', 1.)]); low = o.get('low', 0.); base = np.array([x, o.get('y', 0.)-low*tall, z]); P, Ax, ar = turn(M['P']*wide, yaw), turn(M['A'].astype(np.float32), yaw), M['L']*M['W']
    if low: keep = P[:, 1] > low; P, Ax, ar = P[keep], Ax[keep], ar[keep]
    tone, air = tones(P, ar, sd, o.get('ks', .55)); W3 = base+P*tall; limbs = None
    if not o.get('bare') and len(M['F']):
        V, T = M['V'], M['F']
        if o.get('seat') is not None: V, T = seat(V, T, o['seat'])
        V = base+turn(V*wide, yaw)*tall; X, Y, _ = cam.to(V); x0, y0, x1, y1 = int(max(0, X.min()-4)), int(max(0, Y.min()-4)), int(min(cam.W, X.max()+4)), int(min(cam.H, Y.max()+4))
        if x1-x0 > 3 and y1-y0 > 3:
            n = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-9; n *= np.where(n[:, 2:] < 0, -1, 1); mid = (V[T].mean(1)-base)/tall; sh = (.18+.52*np.clip(n@sd, 0, 1)*np.exp(-air.through(mid, sd, 1.6)*.5)+.30*(n[:, 1]*.5+.5)).astype(np.float32)
            zb = np.full(((y1-y0)*2, (x1-x0)*2), -1e9, np.float32); im = np.zeros_like(zb); raster(X.astype(np.float32)*2, Y.astype(np.float32)*2, V[:, 2].astype(np.float32), T, sh, zb.shape[1], zb.shape[0], x0*2, y0*2, zb, im); limbs = (zb, im, x0, y0)
    leaves(L, lim, cam, W3, Ax, ar, tone, k, rng, o.get('leaf', 7.), o.get('cover', 6.), o.get('green', GREEN), limbs, o.get('bark', BARK), o.get('jit', .05), o.get('tj', .07))


def bush(L, lim, cam, x0, x1, y, z, h, k=1., seed=7, fl=None, deep=None, green=GREEN, leaf=6.5, cover=6., bump=.07, flat=.35, jit=.045, tj=.06):
    """a clipped hedge: leaves on the skin of a soft-cornered block that is not quite even"""
    rng = np.random.default_rng(seed); d = deep or h*.95; w = x1-x0; n = int(np.clip(26*(w*(h+d*.4)+(deep is not None and d > 3*w)*d*h*2.4)*(cam.ppm(z)/(leaf*k))**2, 900, 160000)); u = np.stack([rng.uniform(-1, 1, n), rng.uniform(0, 1, n), rng.uniform(-1, 1, n)], 1); f = rng.random(n); run = deep is not None and d > 3*w; e0, e1 = (.06, .36) if run else (.52, .90); ft = f < e0; tp = (f >= e0) & (f < e1); sd_ = f >= e1;      # run: a hedge going back beside a house shows its long sides
    u[ft, 2] = 1; u[tp, 1] = 1; u[sd_, 0] = np.sign(u[sd_, 0]); hw, r = w/2, min(h, d)*flat
    p = np.stack([u[:, 0]*hw, u[:, 1]*h, u[:, 2]*d/2], 1); c = np.stack([np.clip(p[:, 0], -hw+r, hw-r), np.clip(p[:, 1], 0, h-r), np.clip(p[:, 2], -d/2+r, d/2-r)], 1); v = p-c; v /= np.linalg.norm(v, axis=1, keepdims=True)+1e-6; p = c+v*r; s = rng.uniform(0, 40)
    b = np.sin(p[:, 0]*5.1+s)*np.cos(p[:, 1]*6.3+p[:, 0]*1.7+s)+.7*np.sin(p[:, 0]*11.3+p[:, 2]*8+s*2)*np.cos(p[:, 1]*10.1+s); p += v*(b*bump*.6+rng.normal(0, .035, n))[:, None]; p[:, 1] = np.maximum(p[:, 1], .02); a = rng.normal(0, 1, (n, 3))+v*.7+np.array([0, .5, 0]); a /= np.linalg.norm(a, axis=1, keepdims=True); W3 = p+np.array([(x0+x1)/2, y, z]); ar = np.full(n, 9*(d if run else w)*h/n)
    tone, _ = tones(p, ar, sun(cam.t), .5); tone = np.clip(tone*.75+.25*np.clip(v@sun(cam.t)*.6+.4, 0, 1)+(b*.06), 0, 1); leaves(L, lim, cam, W3, a, ar, tone, k, rng, leaf, cover, green, jit=jit, tj=tj, spill=1.0)
    if fl:                                               # a few flowers, small
        c = hx(fl); m = int(max(2, w*h*1.5)); q = rng.choice(np.flatnonzero(ft & (u[:, 1] > .25)), m, replace=False); X, Y, _ = cam.to(W3[q]+np.array([0, 0, .06]))
        for X_, Y_ in zip(X, Y): e = leaf*k*rng.uniform(.50, .72); t = rng.uniform(0, 3.1); g = c*(1+rng.normal(0, .05)); dab(L.C, L.h, L.A, np.array([X_-math.cos(t)*e*.4, X_, X_+math.cos(t)*e*.4]), np.array([Y_-math.sin(t)*e*.4, Y_, Y_+math.sin(t)*e*.4]), 3, e, g[0], g[1], g[2], .92, rng.uniform(0, 50), lim, 1.0*k, .3, .8)


def far(L, lim, cam, k=1., seed=3, h=3.0, z=-17., leaf=11., green=FAR, step=2.6):
    """the greenery behind the back gardens: low, pale and running on, so nobody reads single trees in it"""
    rng = np.random.default_rng(seed); half = cam.W/2/cam.ppm(z)+3; xs = np.arange(cam.x-half, cam.x+half, step); names = ['island_tree_01', 'tree_small_02', 'jacaranda_tree']
    for z_, x in sorted((z-rng.uniform(0, 5), x+rng.uniform(-.8, .8)) for x in xs):
        n = names[rng.integers(3)]; t = h*rng.uniform(.80, 1.25)/.68; tree(L, lim, cam, n, x, z_, t, rng.uniform(0, 6.28), {'low': .32, 'bare': 1, 'green': green, 'leaf': leaf, 'cover': 4., 'jit': .016, 'tj': .035, 'wide': 1.25 if n == 'jacaranda_tree' else 1.5}, k, int(rng.integers(1e6)))
    bush(L, lim, cam, cam.x-half, cam.x+half, 0, z+1.5, h*.50, k, seed, None, 2.0, green, leaf, 5., bump=.5, flat=.5, jit=.016, tj=.035)

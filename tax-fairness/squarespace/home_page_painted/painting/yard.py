"""What meets the ground: picket fences, painted one picket at a time, and the grass and shade at the foot of a tree. Used by scenes.py."""
import numpy as np, math
from PIL import Image, ImageDraw
from scipy import ndimage as nd
import flora
from strokes import dab
from paint import hx, ramp, sdist
BLADE = [(0, '#5f8258'), (.35, '#7f9f63'), (.7, '#a3b873'), (1, '#c3cc8a')]
WHITE, SHADE, BACK = '#faf7ee', '#cfd2cf', '#dfe0da'


def _stroke(L, x0, y0, x1, y1, w, c, lim, rng, k, op=.9, spill=.6, dry=.08, body=.8):
    j = rng.normal(0, .02*math.hypot(x1-x0, y1-y0)+.2, 2); dab(L.C, L.h, L.A, np.array([x0, (x0+x1)/2+j[0]*.3, x1]), np.array([y0, (y0+y1)/2, y1]), 3, w, c[0], c[1], c[2], op, rng.uniform(0, 50), lim, spill*k, dry, body)


def _shape(shp, polys, s=4):                              # soft-edged mask of a few polygons, only worked out where they are
    im = Image.new('L', (shp[1], shp[0])); P = np.concatenate(polys); x0, y0 = np.maximum(np.floor(P.min(0)).astype(int)-3, 0); x1, y1 = np.ceil(P.max(0)).astype(int)+3
    t = Image.new('L', ((x1-x0)*s, (y1-y0)*s)); d = ImageDraw.Draw(t)
    for p in polys: d.polygon([((x-x0)*s, (y-y0)*s) for x, y in p], fill=255)
    im.paste(t.resize((x1-x0, y1-y0), Image.BOX), (int(x0), int(y0))); return np.asarray(im).astype(np.float32)/255


def blades(L, lim, xs, ys, tall, k, rng, near=None):                 # grass, a blade at a time, farthest first
    for i in np.argsort(ys):
        h = (tall if np.isscalar(tall) else tall[i])*rng.uniform(.55, 1.15); lean = rng.normal(0, .28)*h; c = ramp(np.array([np.clip(rng.normal(.5, .22), 0, 1)]), BLADE)[0]
        if near is not None: q = near[int(np.clip(ys[i]+3*k, 0, near.shape[0]-1)), int(np.clip(xs[i], 0, near.shape[1]-1))]; c = q*rng.uniform(.84, 1.07)*.8+c*.2      # mostly the lawn's own color there
        dab(L.C, L.h, L.A, np.array([xs[i], xs[i]+lean*.35, xs[i]+lean]), np.array([ys[i], ys[i]-h*.55, ys[i]-h]), 3, rng.uniform(1.9, 3.1)*k, c[0], c[1], c[2], .92, rng.uniform(0, 50), lim, 1.*k, .45, .7)


def fence(C, h, A, cam, x0, x1, z, k, tall=.95, pitch=.27, wide=.145, seed=40):
    """pickets with clear gaps, two rails behind them, grass along the foot"""
    rng = np.random.default_rng(seed); shp = A.shape; m = cam.ppm(z); X = lambda x: cam.W/2+(x-cam.x)*m; Y = lambda y: cam.hz*cam.H+(cam.y-y)*m; n = round((x1-x0-wide)/pitch); xs = np.linspace(x0+wide/2, x1-wide/2, n+1)
    rails = [np.array([(X(x0+.02), Y(y+.045)), (X(x1-.02), Y(y+.045)), (X(x1-.02), Y(y-.045)), (X(x0+.02), Y(y-.045))]) for y in (tall*.27, tall*.72)]; L = flora.Layer(shp, BACK); M = _shape(shp, rails); L.A[:] = M; lim = sdist(M > .5).astype(np.float32)
    for r in rails:
        for a in np.arange(r[0, 0], r[1, 0], 26*k): _stroke(L, a, r[:, 1].mean(), min(a+34*k, r[1, 0]), r[:, 1].mean()+rng.normal(0, .3), .07*m, hx(BACK)*(1+rng.normal(0, .02)), lim, rng, k)
    L.A[:] = np.minimum(L.A, M); L.over(C, h, A)
    boards = []
    for x in xs: w, t, l = wide/2*rng.uniform(.95, 1.05), tall*(1+rng.normal(0, .010)), rng.normal(0, .005); boards.append(np.array([(X(x-w), Y(.0)), (X(x+w), Y(.0)), (X(x+w+l), Y(t-.09)), (X(x+l), Y(t)), (X(x-w+l), Y(t-.09))]))
    L = flora.Layer(shp, WHITE); M = _shape(shp, boards); L.A[:] = M; lim = sdist(M > .5).astype(np.float32)
    for b in boards:
        xa, xb = b[0, 0], b[1, 0]; xm, w = (xa+xb)/2, xb-xa; yt, yb = b[3, 1], b[0, 1]
        _stroke(L, xm, yb, b[3, 0], yt, w*1.1, np.minimum(hx(WHITE)*(1+rng.normal(0, .012)), 1), lim, rng, k); _stroke(L, xb-w*.10, yb, b[2, 0]-w*.10, b[2, 1], w*.30, hx(SHADE), lim, rng, k, .75)
    L.A[:] = M; L.over(C, h, A)
    n = int((x1-x0)*17); L = flora.Layer(shp, BLADE[1][1]); blades(L, np.full(shp, 99, np.float32), X(rng.uniform(x0-.12, x1+.12, n)), Y(rng.uniform(-.03, .02, n)), .13*m, k, rng); L.over(C, h, A)


def shade(C, cam, x, z, r, lim):                          # the soft dark where a trunk meets the lawn, drawn out away from the sun
    m = cam.ppm(z); u, v, _ = cam.to(np.array([x, 0., z])); yy, xx = np.mgrid[0:C.shape[0], 0:C.shape[1]].astype(np.float32); R = r*m; d = xx-u; e = np.hypot(np.where(d > 0, d/(R*3.6), d/(R*1.7)), (yy-v)/(R*.55)); a = .62*np.exp(-e**2*1.4)*(lim > 0); C += (hx('#5b7c56')-C)*a[..., None].astype(np.float32)


def foot(C, h, A, cam, x, z, r, lim, k, seed):            # grass standing in front of the trunk's foot
    rng = np.random.default_rng(seed); m = cam.ppm(z); u, v, _ = cam.to(np.array([x, 0., z])); n = int(40+50*r); near = C.copy(); t = rng.normal(0, .60, n); ys = v+m*r*(.20*np.sqrt(np.clip(1-(t/1.6)**2, 0, 1))+rng.uniform(-.10, .16, n)); L = flora.Layer(A.shape, BLADE[1][1]); blades(L, lim, u+t*r*1.35*m, ys, .17*m*np.exp(-t**2*.45), k, rng, near); L.over(C, h, A)

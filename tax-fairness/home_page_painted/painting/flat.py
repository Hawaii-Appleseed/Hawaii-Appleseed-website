"""The brushed edges where a painting ends and the white page begins.   python -I flat.py edges"""
import os, sys; WORK = os.path.join(os.environ['TFC_WORK'], '')      # the working folder: see README.md
import numpy as np, math, sys, os, time
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'coast'); sys.path.insert(0, S); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy import ndimage as nd
from scipy.interpolate import PchipInterpolator
from PIL import Image, ImageDraw
from strokes import dab
from paint import hx, ss, G, mix, ramp, noise, fill, simple, sdist, lit, LW
from scenes import go
O = WORK+'planes/'
COAST = [(-20, 1373), (0, 1372), (60, 1364), (120, 1358), (250, 1352), (400, 1352), (450, 1350), (520, 1345), (620, 1336), (660, 1330), (690, 1322), (720, 1318), (790, 1310), (810, 1303), (830, 1292), (870, 1285), (915, 1282), (955, 1278), (945, 1272), (900, 1268), (852, 1265), (880, 1258), (920, 1252), (950, 1243), (1000, 1236), (1060, 1225), (1100, 1215), (1130, 1207), (1142, 1202), (1120, 1195), (1105, 1186), (1120, 1180), (1150, 1170), (1200, 1156)]
def loose(W, H, side, depth, seed, w=(60, 110)):
    """the end of the paint: long strokes laid sideways along the top or bottom edge, dry where the brush lifts"""
    r = np.random.default_rng(seed); C = np.zeros((H, W, 3), np.float32); h = np.zeros((H, W), np.float32); A = np.zeros((H, W), np.float32); lim = np.full((H, W), 99., np.float32)
    def s_(x0, y0, x1, y1, wd, dry): n = 9; q = np.linspace(0, 1, n); wob = nd.gaussian_filter1d(r.normal(0, 1, n), 2)*wd*.10; p = np.stack([x0+(x1-x0)*q, y0+(y1-y0)*ss(0, .35, q)+wob*(q > 0)], 1); dab(C, h, A, p[:, 0].copy(), p[:, 1].copy(), n, wd, 1., 1., 1., 1., r.uniform(0, 50), lim, 4, dry, 1.)
    for i in range(24): m = r.uniform(-.05, 1.05)*W; L = r.uniform(.14, .32)*W*(1 if r.random() < .5 else -1); wd = r.uniform(*w)*.62; s_(m, depth+wd*.70, m+L, depth-r.uniform(-.10, .40)*depth+wd*.35, wd, .55)
    x = -60.
    while x < W+60: wd = r.uniform(*w)*.7; L = r.uniform(.05, .10)*W; s_(x, depth+wd*.62, x+L, depth+wd*.55+r.normal(0, 5), wd, .1); x += L*.55
    # solid paint from just inside the strokes' outer line, so the dry bristles show only at the very edge and nothing behind them has holes
    top = np.where((A > .5).any(0), np.argmax(A > .5, axis=0), depth+30).astype(np.float32); line = nd.gaussian_filter1d(nd.percentile_filter(top, 82, size=181, mode='nearest'), 26, mode='nearest')+13; A = np.maximum(A, np.clip((np.arange(H)[:, None]-line[None])/5+.5, 0, 1)).astype(np.float32); A = np.clip(A*1.06, 0, 1); return A if side == 't' else A[::-1]
EDGE = {'edge-top': ('t', 1), 'edge-top2': ('t', 9), 'edge-top3': ('t', 5), 'edge-bottom': ('b', 10), 'edge-bottom2': ('b', 2)}
def edges():
    W, H = 2880, 170
    for n, (side, seed) in EDGE.items(): A = loose(W, H, side, 74, seed); e = A if side == 't' else A[::-1]; vis = np.argmax(e > .5, axis=0); print(n, 'seed', seed, 'solid side', e[-1].min().round(3), 'visible edge', vis.min(), int(np.median(vis)), vis.max(), 'all solid from', int((e.min(1) < .98).nonzero()[0].max())+1); Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), (A*255+.5).astype(np.uint8)]), 'RGBA').save(O+n+'.png')
if __name__ == '__main__':
    for n in sys.argv[1:]: t0 = time.time(); globals()[n](); print(n, round(time.time()-t0, 1), 's', flush=True)

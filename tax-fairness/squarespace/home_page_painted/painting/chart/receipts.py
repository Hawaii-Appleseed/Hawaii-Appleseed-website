"""The chart section's pictures: a plain blue table, and two flat paper receipts, with no shadows of their own, and the table's even shade as one see-through picture.
python -W ignore -I -B receipts.py table|table-phone|bill|bill-phone     references: render.mjs jobs.json -> ref/NAME-paper.png. bill is saved as planes/receipts.png, which is the name export.py uses"""
import sys, os, json, time, numpy as np
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../coast'); sys.path.insert(0, S); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from scipy import ndimage as nd
from PIL import Image
from paint import hx, ss, G, mix, ramp, noise, fill, sdist, lit, LW
from scenes import go, warp
HERE = os.path.join(os.environ['TFC_WORK'], ''); R, O = HERE+'ref/', HERE+'planes/'; os.makedirs(O, exist_ok=True)
SHADE, DEEP = hx('#0c2b58'), .42                                       # the shade laid over the table; the page carries on with the same tone past the picture's edges
load = lambda n: np.asarray(Image.open(R+n+'.png').convert('RGBA')).astype(np.float32)/255
def rows(shape, cy, cx, seed, oct=3):                                 # noise drawn out sideways: wood
    r = np.random.default_rng(seed); out = np.zeros(shape, np.float32); tot = 0; amp = 1.
    for o in range(oct): n = (int(shape[0]/cy)+4, int(shape[1]/cx)+4); out += amp*nd.zoom(r.random(n).astype(np.float32), (shape[0]/(n[0]-3), shape[1]/(n[1]-3)), order=3)[:shape[0], :shape[1]]; tot += amp; amp *= .55; cy, cx = max(3, cy/2), max(6, cx/2)
    return np.clip(out/tot, 0, 1)
def table(name, W, H, k, first, board=138.6*2):                       # k = 1: two picture px to a design px. first: where the first gap between boards falls
    r = np.random.default_rng(4); y = np.arange(H, dtype=np.float32)[:, None]; g1, g2 = rows((H, W), 5*k, 260*k, 3), rows((H, W), 26*k, 500*k, 6); n = ((y-first*k)/(board*k)); i = np.floor(n).astype(int); tone = r.uniform(-.045, .045, 40)[np.clip(i, -5, 30)+5]; t = np.clip(.60+tone+(g1-.5)*.30+(g2-.5)*.26, 0, 1)
    tb = ramp(t, [(0, '#33689e'), (.28, '#3b74ab'), (.55, '#427eb4'), (.80, '#4d8abd'), (1, '#6299c9')]).astype(np.float32); wob = (noise((8, W), 170*k, 5)[:1]-.5)*3.2*k; gap = np.abs(((y-first*k+board*k*.5+wob) % (board*k))-board*k*.5); tb = mix(tb, hx('#27527f')[None, None], (np.clip(1.9*k-gap+.5, 0, 1)*.86).astype(np.float32)); below = ((y-first*k+wob) % (board*k)); tb = mix(tb, hx('#7fafd6')[None, None], (np.exp(-((below-4.4*k)/(1.5*k))**2)*.34).astype(np.float32))
    C, h, A = tb.copy(), np.zeros((H, W), np.float32), np.ones((H, W), np.float32); z = np.zeros((H, W), np.float32); go(C, h, A, tb, np.full((H, W), 99., np.float32), [s*k for s in (58, 34, 19, 11, 6.5, 4.2)], z, .80, .026, 5.0, spill=1.4*k, jit=.035, wob=.05, dry=.55, body=.9, fs=(1.6*k, 9*k), full=2, seed=1); c = (lit(C, h, .24)*255+.5).astype(np.uint8); Image.fromarray(c).save(O+name+'.png', compress_level=1)
def receipts(name, k):
    a, = warp([load(name+'-paper')], 1.1*k, 90*k, 5); H, W = a.shape[:2]; m = np.ones((H, W), np.float32); z = np.zeros((H, W), np.float32); paper = a[..., 3] > .5; d = sdist(paper)
    # the shade: one even coat of dark blue, thinned, over the whole table. The papers cast no shadow and no window light falls on them (Devin, 2026-12-26)
    on = G(m, 2.2*k)+(noise((H, W), 60*k, 21)-.5)*.30 > .5; lab, n = nd.label(on & ~paper); size = nd.sum(on & ~paper, lab, range(1, n+1)); on = np.concatenate([[False], size > 2600*k*k])[lab]; on |= nd.binary_dilation(paper, iterations=int(2*k)) & nd.binary_dilation(on, iterations=int(5*k)); ds = sdist(on); g1, g2 = rows((H, W), 5*k, 260*k, 13), rows((H, W), 26*k, 500*k, 16); ref = mix(np.ones((H, W, 3), np.float32)*SHADE, hx('#1d4377')[None, None], np.clip((g1-.5)*.9+(g2-.5)*.9, 0, 1).astype(np.float32)); C, h, A = ref.copy(), z.copy(), z.copy()
    go(C, h, A, ref, ds, [s*k for s in (58, 34, 19, 11, 6.5)], z, .78, .012, 5.0, spill=5*k, jit=.035, wob=.07, dry=.62, body=.9, fs=(1.6*k, 9*k), full=2, seed=2); A = np.maximum(A, np.clip((ds-3*k)/(9*k), 0, 1)); C = lit(C, h, .20)
    yy, xx = np.mgrid[0:H, 0:W]; rim = np.minimum.reduce([xx, yy, W-1-xx, H-1-yy]).astype(np.float32); even = 1-ss(24*k, 90*k, rim); C = mix(C, SHADE[None, None], even.astype(np.float32)); As = A*(DEEP+(1-even)*(g2-.5)*.10)
    # the papers: warm white, the scene's own light and shade on them
    l = fill(a[..., :3], a[..., 3] > .97, .6)@LW; lp = np.clip((l-.42)/(.97-.42), 0, 1); ref = ramp(np.clip(lp+(rows((H, W), 30*k, 90*k, 9)-.5)*.05, 0, 1), [(0, '#6f82a0'), (.34, '#a4b3c6'), (.62, '#d3dae0'), (.86, '#f4f2ea'), (1, '#fffdf7')]).astype(np.float32); raw = fill(a[..., :3], a[..., 3] > .97, .6); lab, n = nd.label(G(((raw.max(-1)-raw.min(-1)) > .10).astype(np.float32), 3*k) > .24); big = nd.sum(lab > 0, lab, range(1, n+1)) > 900*k*k; thing = np.concatenate([[False], big])[lab] if n else lab > 0; thing = nd.binary_fill_holes(thing); ref = np.where(thing[..., None], np.clip(raw*1.02+.03, 0, 1), ref).astype(np.float32)      # the coins and the watch keep their own colors
    ref = fill(ref, paper, 1.5*k); P, hp, Ap = ref.copy(), z.copy(), z.copy()
    go(P, hp, Ap, ref, d, [s*k for s in (30, 17, 9.5, 5.6, 3.6, 2.5)], z+1.35, .40, .026, 3.4, spill=.6*k, jit=.022, wob=.22, dry=.5, body=.85, fs=(1.2*k, 6*k), full=1, seed=3); P = lit(P, hp, .24); Ap = np.clip(np.maximum(Ap*np.clip(d/(1.2*k)+.9, 0, 1), np.clip(d/(1.4*k)+.5, 0, 1)), 0, 1)
    al = Ap+As*(1-Ap); c = (P*Ap[..., None]+C*(As*(1-Ap))[..., None])/np.maximum(al, 1e-3)[..., None]; c = np.where((al > .004)[..., None], c, SHADE); Image.fromarray(np.dstack([(np.clip(c, 0, 1)*255+.5).astype(np.uint8), (np.clip(al, 0, 1)*255+.5).astype(np.uint8)]), 'RGBA').save(O+name.replace('bill', 'receipts')+'.png', compress_level=1); print(name, (W, H), 'even tone', round(float(np.median(al[2:8, 2:-2])), 3))
JOB = {'table': lambda: table('table', 3600, 1395, .75, 52), 'table-phone': lambda: table('table-phone', 1040, 2400, .66, 66, 347), 'bill': lambda: receipts('bill', 1.), 'bill-phone': lambda: receipts('bill-phone', .67)}
if __name__ == '__main__':
    for n in sys.argv[1:]: t0 = time.time(); JOB[n](); print(n, round(time.time()-t0, 1), 's', flush=True)

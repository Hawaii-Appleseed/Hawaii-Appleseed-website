"""Brush strokes: curved, bristled, with thickness. Paints a picture from an under-painting, layer by layer, big brushes first."""
import numpy as np, math
from numba import njit
from scipy import ndimage as nd
@njit(cache=True)
def hsh(a, b):
    x = math.sin(a*127.1+b*311.7)*43758.5453; return x-math.floor(x)
@njit(cache=True)
def vn(x, y):
    i, j = math.floor(x), math.floor(y); f, g = x-i, y-j; f = f*f*(3-2*f); g = g*g*(3-2*g); a = hsh(i, j); b = hsh(i+1, j); c = hsh(i, j+1); d = hsh(i+1, j+1); return a+(b-a)*f+(c-a)*g+(a-b-c+d)*f*g
@njit(cache=True, fastmath=True)
def dab(C, H, A, px, py, n, w, cr, cg, cb, op, seed, lim, spill, dry, body):
    """one stroke along px,py. lim: signed distance to the region (pixels, + inside), so paint stops near an edge"""
    h, wd = A.shape; r = w*.5; x0 = max(0, int(px[:n].min()-r-2)); x1 = min(wd-1, int(px[:n].max()+r+2)); y0 = max(0, int(py[:n].min()-r-2)); y1 = min(h-1, int(py[:n].max()+r+2)); L = 0.
    cum = np.zeros(n)
    for k in range(1, n): L += math.hypot(px[k]-px[k-1], py[k]-py[k-1]); cum[k] = L
    if L < 1: return
    for y in range(y0, y1+1):
        for x in range(x0, x1+1):
            if lim[y, x] < -spill: continue
            bd = 1e9; bs = 0.; bo = 0.
            for k in range(n-1):
                ax, ay = px[k], py[k]; dx, dy = px[k+1]-ax, py[k+1]-ay; ll = dx*dx+dy*dy+1e-9; t = ((x-ax)*dx+(y-ay)*dy)/ll; t = 0. if t < 0 else 1. if t > 1 else t; ex, ey = x-ax-t*dx, y-ay-t*dy; d = ex*ex+ey*ey
                if d < bd: bd = d; bs = cum[k]+t*math.sqrt(ll); bo = (dx*ey-dy*ex)/math.sqrt(ll)
            d = math.sqrt(bd)
            if d > r: continue
            u = bo/r; s = bs/L; e = d/r                               # across, along, edge
            br = vn(u*w*.42+seed*17., bs*.018+seed*3.)*.65+vn(u*w*.95+seed*5., bs*.05)*.35          # bristles
            wob = .10*(vn(bs*.09+seed, seed*9.)-.5); a = 1.-max(0., min(1., (e-.80-wob)/.20)); a *= min(1., bs/(r*.45)+.35)
            if s > 1-dry: a *= 1.-max(0., min(1., ((s-1+dry)/dry)*1.5-br*1.35))
            a *= max(0., min(1., (br-.10)*7.))*.35+.65
            q = lim[y, x]
            if q < spill*.6: a *= max(0., min(1., (q+spill)/(1.6*spill)+(br-.5)*.7))
            a *= op
            if a <= .003: continue
            sh = 1.+(br-.5)*.13; C[y, x, 0] += (cr*sh-C[y, x, 0])*a; C[y, x, 1] += (cg*sh-C[y, x, 1])*a; C[y, x, 2] += (cb*sh-C[y, x, 2])*a; A[y, x] += (1-A[y, x])*a
            ridge = (br*.75+.35*(e**3))*body*(1-.25*s); H[y, x] += (H[y, x]*.35+ridge-H[y, x])*a
@njit(cache=True, fastmath=True)
def layer(C, H, A, ref, th, lim, w, step, T, lenk, op, spill, dry, body, jit, seed, wob, detail):
    """lay strokes of one width wherever the picture still differs from the under-painting"""
    np.random.seed(seed); h, wd = A.shape; gx = int(wd/step)+1; gy = int(h/step)+1; order = np.random.permutation(gx*gy); px = np.zeros(14); py = np.zeros(14); n0 = 0
    for q in order:
        x = (q % gx+np.random.random())*step; y = (q//gx+np.random.random())*step; i, j = int(x), int(y)
        if i < 1 or j < 1 or i >= wd-1 or j >= h-1 or lim[j, i] < 0: continue
        rd = max(1, int(w*.35)); e = 0.; m = 0
        for b in range(max(0, j-rd), min(h, j+rd+1), max(1, rd//2)):
            for a in range(max(0, i-rd), min(wd, i+rd+1), max(1, rd//2)): e += abs(C[b, a, 0]-ref[b, a, 0])+abs(C[b, a, 1]-ref[b, a, 1])+abs(C[b, a, 2]-ref[b, a, 2]); m += 1
        if e/max(1, m) < T*(1.6-detail[j, i]) and A[j, i] > .9: continue
        cr, cg, cb = ref[j, i, 0], ref[j, i, 1], ref[j, i, 2]; seg = w*.55; nmax = max(3, min(13, int(lenk*w/seg*(.7+.6*np.random.random())))); a0 = th[j, i]+(np.random.random()-.5)*wob; dx, dy = math.cos(a0), math.sin(a0)
        if np.random.random() < .5: dx, dy = -dx, -dy
        px[0], py[0] = x-dx*seg*nmax*.4, y-dy*seg*nmax*.4; n = 1
        for k in range(1, nmax+1):
            xx, yy = px[k-1]+dx*seg, py[k-1]+dy*seg; px[k], py[k] = xx, yy; n = k+1; ii = min(wd-1, max(0, int(xx))); jj = min(h-1, max(0, int(yy)))
            if k > 2 and (abs(ref[jj, ii, 0]-cr)+abs(ref[jj, ii, 1]-cg)+abs(ref[jj, ii, 2]-cb)) > .55: break
            t = th[jj, ii]; tx, ty = math.cos(t), math.sin(t)
            if tx*dx+ty*dy < 0: tx, ty = -tx, -ty
            dx, dy = dx*.55+tx*.45, dy*.55+ty*.45; g = math.hypot(dx, dy)+1e-9; dx /= g; dy /= g
        v = 1+(np.random.random()-.5)*jit; hu = (np.random.random()-.5)*jit*.55; cr2 = min(1., max(0., cr*v+hu*.5)); cg2 = min(1., max(0., cg*v)); cb2 = min(1., max(0., cb*v-hu*.6))
        dab(C, H, A, px, py, n, w*(.8+.4*np.random.random()), cr2, cg2, cb2, op, np.random.random()*50, lim, spill, dry, body); n0 += 1
    return n0
def flow(ref, s1, s2, base=None, k=0.):
    """brush direction: along the shapes in the picture, easing to a chosen direction where there are none"""
    g = nd.gaussian_filter(ref.mean(-1), s1); gy, gx = np.gradient(g); a = nd.gaussian_filter(gx*gx, s2); b = nd.gaussian_filter(gy*gy, s2); c = nd.gaussian_filter(gx*gy, s2); co = np.sqrt((a-b)**2+4*c*c); vx, vy = -(a-b), -2*c                       # double angle, along the edge
    n = co+1e-9; vx, vy = vx/n, vy/n; w = co/(a+b+1e-9)*np.clip(co/np.percentile(co, 70), 0, 1)
    if base is not None: w = w*(1-k); vx = vx*w+np.cos(2*base)*(1-w); vy = vy*w+np.sin(2*base)*(1-w)
    return (.5*np.arctan2(vy, vx)).astype(np.float32)

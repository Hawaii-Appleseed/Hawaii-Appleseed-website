// The ground, the street, the mountains behind it, and the sea at the end of it
import { T, V, Kit, col } from './kit.js';
import { clump, palm } from './parts.js';
export const X0 = -46, X1 = 268, SHORE = 200;
const C = '#ddd6ca', CURB = '#f1ece2';
export function ground(k, drives = []) {
  const a = X0 - 260, b = X1 + 260, m = (a + b) / 2, w = b - a;
  // lawn as far as the shore, then a park that ends in sand
  k.box(SHORE - a, .02, 100, (a + SHORE) / 2, -.04, -42, '#8cc06f'); k.box(b - SHORE, .03, 18, (b + SHORE) / 2, -.04, 2, '#8cc06f');
  k.box(w, .14, 2.3, m, 0, 11.6, C); k.box(w, .17, .26, m, 0, 12.86, CURB); k.box(w, .015, 13, m, 0, 19.4, '#737988'); k.box(w, .17, .26, m, 0, 26, CURB); k.box(w, .02, 420, m, 0, 236, '#86b96c');
  for (let x = X0; x < X1; x += 1.5) k.box(.03, .005, 2.3, x, .14, 11.6, '#b9b2a6'); for (let x = X0; x < X1; x += 5) k.box(2.6, .006, .16, x, .016, 19.2, '#f0d27a');
  for (const [x, w, z0 = 0] of drives) k.box(w, .06, 11 - z0, x, 0, (11 + z0) / 2, '#cfc8bc');
}
const h1 = i => { const s = Math.sin(i * 127.1) * 43758.5453; return s - Math.floor(s); }, n1 = x => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return h1(i) * (1 - u) + h1(i + 1) * u; };
const ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
// a pali: a tall face cut by gullies that run down it and widen as they go; o.end = where it falls away into the sea
export function pali(z0, base, amp, c, dark, seed, o = {}) {
  const x0 = X0 - (o.out || 200), x1 = o.end ? o.end[1] + 4 : X1 + (o.out || 200), nx = Math.round((x1 - x0) / (o.dx || .8)), ny = o.ny || 26, P = [], Cc = [], I = [], a = col(c), b = col(dark), D = o.depth || 26;
  const top = x => (base + amp * (n1(x * .013 + seed) * .56 + n1(x * .034 + seed * 2) * .28 + n1(x * .10 + seed * 3) * .16)) * (o.end ? 1 - Math.pow(ss(o.end[0], o.end[1], x), .8) : 1);
  const fold = (x, v) => { const w = x + 5 * (n1(x * .05 + seed) - .5) * v, r = f => 1 - Math.abs(n1(w * f + seed * 5) * 2 - 1); return r(.10) * .55 + r(.23) * .30 + r(.55) * .15; };
  for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const x = x0 + (x1 - x0) * i / nx, v = j / ny, f = fold(x, v), H = top(x) * (1 - .10 * fold(x, 0)), sp = Math.pow(v, 1.7); P.push(x, H * Math.pow(1 - v, .92) - .3, z0 + D * sp + (f - .5) * (4 + 16 * v) * (o.fold || 1)); const s = Math.min(1, Math.max(0, f * 1.3 - .14)); Cc.push(b.r + (a.r - b.r) * s, b.g + (a.g - b.g) * s, b.b + (a.b - b.b) * s); }
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const p = j * (nx + 1) + i, q = p + nx + 1; I.push(p, q, p + 1, p + 1, q, q + 1); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('color', new T.Float32BufferAttribute(Cc, 3)); const A = new Float32Array(P.length); for (let i = 0; i < A.length; i += 3) { A[i] = 5; A[i + 1] = o.tex || .5; } g.setAttribute('aux', new T.Float32BufferAttribute(A, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}
// a belt of trees between the back gardens and the hills
export function grove(k, xa, xb) { const g = ['#6fae62', '#5c9f5f', '#7fb868', '#4f9a6b', '#8bbd6a']; for (let x = xa; x < xb; x += k.r(3.2, 5.4)) { const r = k.r(2.0, 3.6), z = k.r(-24, -14); clump(k, r, x, r * .62, z, g[(k.r() * 5) | 0], { sy: .86, d: 5, w: .12 }); if (k.r() > .55) clump(k, r * .7, x + r * .8, r * .4, z + 1.6, g[(k.r() * 5) | 0], { sy: .8, d: 4, w: .12 }); } for (let x = xa + 6; x < xb; x += k.r(13, 24)) palm(k, x, k.r(-20, -11), k.r(8, 10.5), k.r(-1.2, 1.2), '#4f9a5b', 0); }
export function poles(k, xs, z = -8.5) { const H = 10.4, arms = [[H - .5, 2.3], [H - 1.5, 1.7]]; xs.forEach((x, i) => { k.cyl(.12, .17, H, x, 0, z, '#8c7761', { seg: 8 }); for (const [y, w] of arms) { k.box(w, .11, .1, x, y, z + .12, '#7d6a56'); for (const s of [-1, -.35, .35, 1]) k.cyl(.035, .05, .16, x + s * (w / 2 - .1), y + .11, z + .12, '#d8e2e0', { seg: 6 }); } if (i % 2) k.cyl(.26, .26, .85, x + .42, H - 2.7, z, '#aeb6ba', { seg: 12 }); if (i) for (const [y, w] of arms) for (const s of [-1, 1]) { const xa = xs[i - 1] + s * (w / 2 - .1), xb = x + s * (w / 2 - .1), P = []; for (let t = 0; t <= 14; t++) { const u = t / 14; P.push([xa + (xb - xa) * u, y + .27 - 1.1 * 4 * u * (1 - u) * (.8 + .2 * s), z + .12]); } k.tube(P, .017, '#4c4f5a', { n: 20, seg: 4 }); } }); }
// sand, shallows and open water; kind 3 is lit as water
export function sea(k) {
  const xs = []; for (let x = SHORE - 6; x <= X1 + 260; x += 2) xs.push(x); const edge = (x, z) => z + 1.1 * Math.sin(x * .13) + .7 * Math.sin(x * .31 + 1);
  const rows = [[-5.5, '#f0e2c2', .02, 0], [-11, '#ead8b2', -.05, 0], [-13.4, '#d9e6cf', -.12, 3], [-17, '#8fd8d2', -.14, 3], [-30, '#58bfcb', -.14, 3], [-70, '#3d9cc4', -.14, 3], [-180, '#3c86bb', -.14, 3], [-640, '#3c7cb4', -.14, 3]];
  for (let r = 0; r + 1 < rows.length; r++) { const A = rows[r], B = rows[r + 1]; for (let i = 0; i + 1 < xs.length; i++) { const x = xs[i], X = xs[i + 1], b = k.v, e = (R, x) => R[0] > -40 ? edge(x, R[0]) : R[0]; const n = V(0, 1, 0); for (const [R, u] of [[A, x], [A, X], [B, X], [B, x]]) k.vert(V(u, R[2], e(R, u)), n, col(R[1]), 1, { k: r >= 2 ? 3 : 0 }); k.I.push(b, b + 1, b + 2, b, b + 2, b + 3); } }
}

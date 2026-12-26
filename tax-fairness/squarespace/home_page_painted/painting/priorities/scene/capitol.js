// The State Capitol, modelled from its plan and from looking at photographs: 8 by 6 columns, flared into the underside of a wide top floor; a dark louvred box set back behind them; open ground floor. Metres. The front row of columns stands on z = 0, the building runs back from there.
import { T, V, Kit, col } from '../c/kit.js';
export const B = 12.6, OV = 9.2, NX = 8, NZ = 6, W2 = 3.5 * B, D = 5 * B, YS = 18.6, YC = 17.2, YT = 23.0, DROP = 4.6, R0 = .66;
const CON = '#f0e7d6', CON2 = '#e6dcc9', LOUV = '#7b746c', BACK = '#4c4a4c', BAND = '#645f5a', GLASS = '#44566a', PANEL = '#a3745b', CONE = '#5f5a56', FLOOR = '#efe7d8', JOINT = '#e3dac8';
const smooth = (k, P, nu, nv, c, o = {}) => { const g = new T.BufferGeometry(), I = []; for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, b = a + nu + 1; I.push(a, b, a + 1, a + 1, b, b + 1); } g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); k.geo(g, 0, 0, 0, c, o); };
const out = (x, z) => Math.max(0, Math.abs(x) - W2, z, -D - z), under = (x, z) => YC + (YS - YC) * Math.min(1, out(x, z) / OV);
const sq = (a, e) => 1 / Math.pow(Math.pow(Math.abs(Math.cos(a)), e) + Math.pow(Math.abs(Math.sin(a)), e), 1 / e);
function column(k, i, j) {
  const cx = -W2 + i * B, cz = -j * B, l = i ? B / 2 : OV, r = i < NX - 1 ? B / 2 : OV, f = j ? B / 2 : OV, b = j < NZ - 1 ? B / 2 : OV, m = 9, E = [];
  for (let s = 0; s < m; s++) E.push([-l + (l + r) * s / m, f]); for (let s = 0; s < m; s++) E.push([r, f - (f + b) * s / m]); for (let s = 0; s < m; s++) E.push([r - (l + r) * s / m, -b]); for (let s = 0; s <= m; s++) E.push([-l, -b + (f + b) * s / m]);
  const nu = E.length - 1, nv = 20, P = [], R = 6.1, n = 1.55;
  for (let v = 0; v <= nv; v++) for (const [ex, ez] of E) { const Rb = Math.hypot(ex, ez), a = Math.atan2(ez, ex), u = Math.pow(v / nv, 1.9), r1 = R0 * sq(a, 6), q = r1 + (Rb - r1) * u, d = R0 + (Rb - R0) * u, s = Math.max(0, Math.min(1, (R - d) / (R - R0))), x = cx + Math.cos(a) * q, z = cz + Math.sin(a) * q; P.push(x, under(x, z) - DROP * (1 - Math.pow(1 - Math.pow(s, n), 1 / n)), z); }
  smooth(k, P, nu, nv, CON);
  const S = [], ns = 32; for (let v = 0; v <= 6; v++) for (let s = 0; s <= ns; s++) { const a = s / ns * 6.28319, y = (YC - DROP) * v / 6, rr = (R0 + .36 * Math.pow(1 - v / 6, 1.15)) * sq(a, 6); S.push(cx + Math.cos(a) * rr, y, cz + Math.sin(a) * rr); } smooth(k, S, ns, 6, CON);
}
// one side of the top floor, seen from outside: runs along x, faces +z
function gallery(k, L) {
  k.box(L, .62, 2.5, 0, YS, -1.25, CON); k.box(L + .5, .5, 2.9, 0, YT - .5, -1.2, CON); const h = YT - YS - 1.12, y = YS + .62; k.box(L - 3, h, .1, 0, y, -2.55, GLASS, { k: 1, e: .4 });
  const n = Math.round(L / 1.78); for (let i = 0; i <= n; i++) { const x = -L / 2 + .22 + (L - .44) * i / n; k.box(.42, h, 1.5, x, y, -.82, CON); if (i < n) k.box(.12, h, .14, x + L / n / 2, y, -2.42, '#8a8f98'); } k.box(L - 4, .07, .07, 0, y + 1.0, -1.72, '#5a616c'); k.box(L - 4, .07, .07, 0, y + .55, -1.72, '#5a616c');
}
function louvres(k, L, H) { k.box(L, H, .3, 0, 0, -.35, BACK); const n = Math.round(L / .66), t = [0, H * .36, H * .68, H]; for (let j = 0; j < 3; j++) for (let i = 0; i <= n; i++) { if (j === 1 && i % 5 === 2) continue; k.box(.2, t[j + 1] - t[j] - .16, .5, -L / 2 + L * i / n, t[j] + .08, 0, LOUV, { j: .07 }); } for (const y of t) k.box(L + .2, .2, .62, 0, Math.min(H - .2, Math.max(0, y - .1)), 0, BAND); }
export function capitol(k, o = {}) {
  for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) if (!i || !j || i === NX - 1 || j === NZ - 1) column(k, i, j);
  // joints in the underside, halfway between the columns, out to the edge
  for (let i = 0; i < NX - 1; i++) for (const s of [0, 1]) { const x = -W2 + (i + .5) * B, a = s ? -D : 0, d = s ? -1 : 1; k.quad(V(x - .09, YC - .03, a), V(x + .09, YC - .03, a), V(x + .09, YS - .03, a + d * OV), V(x - .09, YS - .03, a + d * OV), '#8d8578'); }
  for (let j = 0; j < NZ - 1; j++) for (const s of [-1, 1]) { const z = -(j + .5) * B; k.quad(V(s * W2, YC - .03, z - .09), V(s * W2, YC - .03, z + .09), V(s * (W2 + OV), YS - .03, z + .09), V(s * (W2 + OV), YS - .03, z - .09), '#8d8578'); }
  const LX = 2 * (W2 + OV), LZ = D + 2 * OV; k.at(0, 0, OV, k => gallery(k, LX)); k.at(0, 0, -D - OV, k => gallery(k, LX), Math.PI); k.at(W2 + OV, 0, -D / 2, k => gallery(k, LZ), Math.PI / 2); k.at(-W2 - OV, 0, -D / 2, k => gallery(k, LZ), -Math.PI / 2);
  // roof, open to the sky over the courtyard, with its low raised rim
  const hx = 15, hz = 11, X = W2 + OV, zf = OV, zb = -D - OV, zm = -D / 2; k.box(2 * X, .3, zf - (zm + hz), 0, YT - .3, (zf + zm + hz) / 2, CON2); k.box(2 * X, .3, zm - hz - zb, 0, YT - .3, (zm - hz + zb) / 2, CON2); for (const s of [-1, 1]) k.box(X - hx, .3, 2 * hz, s * (X + hx) / 2, YT - .3, zm, CON2);
  { const a = 13, b = 19, y0 = YT, y1 = YT + 3.1, q = (i, y) => [V(-X + i, y, zf - i), V(X - i, y, zf - i), V(X - i, y, zb + i), V(-X + i, y, zb + i)], p = q(a, y0), r = q(b, y1); for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; k.quad(p[i], p[j], r[j], r[i], CON2); } const h = [V(-hx, y1, zm + hz), V(hx, y1, zm + hz), V(hx, y1, zm - hz), V(-hx, y1, zm - hz)]; for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; k.quad(r[i], r[j], h[j], h[i], CON2); } }
  // the louvred box
  const S = 5.2, XB = W2 - S, z0 = -S, z1 = -D + S, yb = 8.2, H = YC + .1 - yb; k.at(0, yb, z0, k => louvres(k, 2 * XB, H)); k.at(0, yb, z1, k => louvres(k, 2 * XB, H), Math.PI); k.at(XB, yb, zm, k => louvres(k, z0 - z1, H), Math.PI / 2); k.at(-XB, yb, zm, k => louvres(k, z0 - z1, H), -Math.PI / 2);
  { const c = 1.7, y = yb - 1.15, a = [V(-XB, yb, z0), V(XB, yb, z0), V(XB, yb, z1), V(-XB, yb, z1)], b = [V(-XB + c, y, z0 - c), V(XB - c, y, z0 - c), V(XB - c, y, z1 + c), V(-XB + c, y, z1 + c)]; for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; k.quad(b[i], b[j], a[j], a[i], '#7d766d'); } const X2 = XB - c, u = z0 - c, w = z1 + c; k.box(2 * X2, .3, u - (zm + hz), 0, y, (u + zm + hz) / 2, '#a79d8e', { under: 1 }); k.box(2 * X2, .3, zm - hz - w, 0, y, (zm - hz + w) / 2, '#a79d8e', { under: 1 }); for (const s of [-1, 1]) k.box(X2 - hx, .3, 2 * hz, s * (X2 + hx) / 2, y, zm, '#a79d8e', { under: 1 });
    // courtyard walls above, lit from the open roof
    k.box(2 * hx, YC - y, .3, 0, y, zm - hz, CON2, { back: 1 }); k.box(2 * hx, YC - y, .3, 0, y, zm + hz, CON2, { back: 1 }); }
  // the chambers' sloping walls at either end, and the panelled rooms between
  for (const s of [-1, 1]) { const P = [], ns = 56, cx = s * (W2 - 18.5); for (let v = 0; v <= 5; v++) for (let i = 0; i <= ns; i++) { const a = i / ns * 6.28319, t = v / 5, q = Math.pow(1 - t, 1.7); P.push(cx + Math.cos(a) * (12.2 + 3.2 * q), 7.3 * t, zm + Math.sin(a) * (18.5 + 4.2 * q)); } smooth(k, P, ns, 5, CONE); }
  for (const z of [-B, -2 * B, -3 * B, -4 * B]) for (const x of [-B / 2, B / 2]) k.box(1.1, yb - 1.1, 1.1, x, 0, z, CON);
  for (const s of [-1, 1]) for (const z of [-2 * B, -3 * B]) k.box(1.1, yb - 1.1, 1.1, s * (W2 - S - .8), 0, z, CON2);
}
// the panelled rooms either side of the way in
export function panels(k) { const z0 = -5.2; for (const s of [-1, 1]) { k.box(14.6, 7.2, .5, s * 16.4, 0, z0 - 3.4, PANEL); for (let i = 0; i <= 6; i++) k.box(.09, 7.2, .1, s * (9.1 + i * 2.43), 0, z0 - 3.12, '#7c5443'); k.box(.5, 7.2, 13, s * 9.2, 0, z0 - 9.8, PANEL); } }
// low round planters by the way in
export function planter(k, x, z, s = 1) { const P = [[.0, .0], [1.05, 0], [1.42, .34], [1.52, .72], [1.44, .86], [1.3, .86], [1.24, .72]]; k.geo(new T.LatheGeometry(P.map(p => new T.Vector2(p[0] * s, p[1] * s)), 30), x, 0, z, '#d9c7a8'); }
export function shrub(k, x, z, s = 1) { for (let i = 0; i < 26; i++) { const a = k.r(0, 6.283), q = Math.sqrt(k.r(0, 1)) * 1.12 * s; k.ball(k.r(.26, .44) * s, x + Math.cos(a) * q, (.82 + k.r(.0, .52) * (1.2 - q / 1.5)) * s, z + Math.sin(a) * q, ['#7fa565', '#93b873', '#6d9560', '#a9c583'][(k.r() * 4) | 0], { seg: 7, seg2: 5 }); } }
// the paved ground, laid square to the building, with darker bands; holes: the two pools
export const POOL = [W2 - 3.4, W2 + 27, 4.6, -D - 6];
const PAVE = '#d3ccbe';
export function plaza(k) { const Y = 0, far = 240, [a, b, zf, zb] = POOL, st = B / 2, g = (x0, x1, z1, z0) => k.box(x1 - x0, .02, z1 - z0, (x0 + x1) / 2, Y - .02, (z0 + z1) / 2, PAVE);
  g(-far, far, 220, zf + 14 * st); g(-far, far, zb, -far); for (const s of [-1, 1]) g(s > 0 ? b : -far, s > 0 ? far : -b, zf, zb); g(-a, a, zf, zb);
  for (let i = -24; i < 24; i++) for (let j = 0; j < 14; j++) k.box(st, .02, st, (i + .5) * st, Y - .02, zf + (j + .5) * st, PAVE, { j: .035 }); }
export function joints(k) { const far = 240, [a, b, zf, zb] = POOL, st = B / 2, c = '#8f8a80'; for (let i = -24; i <= 24; i++) { const x = i * st; k.box(.26, .012, 215 - zf, x, 0, (215 + zf) / 2, c); if (Math.abs(x) < a - 1) k.box(.26, .012, zf - zb, x, 0, (zf + zb) / 2, c); } for (let j = 1; j < 30; j++) k.box(2 * far, .012, .26, 0, .001, zf + j * st, c); }
export function kerbs(k) { const [a, b, zf, zb] = POOL; for (const s of [-1, 1]) { k.box(b - a + 1.2, .34, .6, s * (a + b) / 2, 0, zf, CON); k.box(b - a + 1.2, .34, .6, s * (a + b) / 2, 0, zb, CON); k.box(.6, .34, zf - zb, s * b, 0, (zf + zb) / 2, CON); } }
export function pools(k) { const [a, b, zf, zb] = POOL; for (const s of [-1, 1]) k.box(b - a, .02, zf - zb, s * (a + b) / 2, -.06, (zf + zb) / 2, '#9fc0d8'); }

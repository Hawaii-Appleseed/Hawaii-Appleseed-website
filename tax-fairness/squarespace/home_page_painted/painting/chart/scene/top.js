// Rough ideas for the two bars, drawn with a camera that keeps lengths true (no perspective).  #hash = JSON { w, h, view, ppm, el, pass, ... }
import { Town } from '../../c/stage.js'; import { Kit, T, V } from '../../c/kit.js'; import * as F from '../../c/folk.js';
const q = JSON.parse(decodeURIComponent(location.hash.slice(1))), stage = document.querySelector('#stage'); stage.style.cssText = `position:relative;width:${q.w}px;height:${q.h}px`;
const town = new Town(stage, {}); town.cap = 4; town.disc.visible = false; const el = (q.el ?? 32) * Math.PI / 180, S = Math.sin(el), C = Math.cos(el);
const root = new T.Group(); town.scene.add(root); const add = (f, seed = 11, to = root) => { const k = new Kit(seed); f(k); const m = k.mesh(town.mat); to.add(m); town.fresh = true; return m; };
const unseen = new T.MeshBasicMaterial({ colorWrite: false, depthWrite: false, side: T.DoubleSide }), ghost = f => { const k = new Kit(3); f(k); const m = k.mesh(unseen); town.scene.add(m); m.userData.ghost = 1; return m; };
/* ---------------------------------------------------------------- boats. Bow toward -x, y = 0 is the water */
function hull(k, L, B, H, o = {}) {
  const n = 26, m = o.mid ?? .52, P = [], sheer = o.sheer ?? .4, rake = o.rake ?? .09, tuck = o.tuck ?? .74, aft = o.aft ?? .12;
  for (let i = 0; i <= n; i++) { const s = i / n, b = B / 2 * (s < m ? Math.pow(1 - Math.pow(1 - s / m, 2), .66) : 1 - aft * ((s - m) / (1 - m)) ** 2), y = H * (1 + sheer * (1 - s) ** 2.1), x = -L / 2 + s * L, xw = x + rake * L * (1 - s) ** 2.4; P.push({ x, y, b, xw, bw: b * (tuck + (1 - tuck) * s * .6) }); }
  const band = (a, b, c) => { for (let i = 0; i < n; i++) for (const g of [1, -1]) { const p = P[i], r = P[i + 1], at = (p, f) => V(p.xw + (p.x - p.xw) * f, p.y * f, g * (p.bw + (p.b - p.bw) * Math.pow(f, .7))), A = at(p, a), D = at(p, b), R = at(r, a), E = at(r, b); g > 0 ? k.quad(A, R, E, D, c) : k.quad(R, A, D, E, c); } };
  for (const [a, b, c] of o.bands || [[0, .16, '#2b3a55'], [.16, 1, '#ffffff']]) band(a, b, c);
  const e = P[n]; for (const [a, b, c] of o.bands || [[0, .16, '#2b3a55'], [.16, 1, '#ffffff']]) { const w = f => e.bw + (e.b - e.bw) * Math.pow(f, .7); k.quad(V(e.x, e.y * a, w(a)), V(e.x, e.y * a, -w(a)), V(e.x, e.y * b, -w(b)), V(e.x, e.y * b, w(b)), c); }
  const fl = o.floor ?? .9, in_ = o.wall ?? .1; for (let i = 0; i < n; i++) { const p = P[i], r = P[i + 1], pb = Math.max(0, p.b - in_), rb = Math.max(0, r.b - in_), fy = p => o.flat ? o.flat : p.y * fl; k.quad(V(p.x, fy(p), pb), V(r.x, fy(r), rb), V(r.x, fy(r), -rb), V(p.x, fy(p), -pb), o.deck || '#e9e4d8'); for (const g of [1, -1]) { k.quad(V(p.x, p.y, g * p.b), V(r.x, r.y, g * r.b), V(r.x, r.y, g * rb), V(p.x, p.y, g * pb), o.rim || '#ffffff'); k.quad(V(p.x, fy(p), g * pb), V(r.x, fy(r), g * rb), V(r.x, r.y, g * rb), V(p.x, p.y, g * pb), o.inside || '#dfe5e8'); } }
  return P;
}
function skiff(k, o = {}) { // a small open boat: a parent at the wheel, a child up front
  const L = 5.8, c = o.color || '#ffffff'; hull(k, L, 2.25, .82, { bands: [[0, .20, '#3f6f7e'], [.20, .74, c], [.74, .86, '#6fa7ae'], [.86, 1, c]], flat: .34, wall: .13, deck: '#cfd9d6', inside: '#b9c8c8', sheer: .5, rake: .10 });
  k.box(.62, .98, .82, .35, .34, 0, '#f4f2ea'); k.at(.10, 1.30, 0, k => k.box(.05, .46, .80, 0, 0, 0, '#5b7f95', { k: 1, e: .3 }), 0, 1, -.35); k.box(.9, .42, 1.15, 1.75, .34, 0, '#e3dccb'); k.box(.7, .45, .9, -1.25, .34, 0, '#f4f2ea');
  k.box(.30, .62, .34, L / 2 + .12, .12, 0, '#39414f'); k.box(.52, .46, .44, L / 2 + .10, .74, 0, '#2f3746');
  F.person(k, 1.02, .02, { y: .36, ry: -Math.PI / 2, top: '#3c73b9', low: '#46536b', hat: 'cap', band: '#fbfaf6', arms: ['hold', 'hold'], skin: F.SKIN[3], s: 1.12 }); F.person(k, -1.25, 0, { y: .30, ry: -Math.PI / 2 + .5, top: '#e9d9a8', low: '#5a6f86', skin: F.SKIN[3], s: .86, sit: 1, style: 'pony' });
  for (const g of [-1, 1]) k.tube([[2.2, .8, g * .8], [3.0, 2.9, g * 1.15]], .022, '#46536b', { n: 2, seg: 5 });
}
function yacht(k) { // a big white one, three decks
  const L = 17, W = '#ffffff', N = '#26344f', gl = { k: 1, e: .2 };
  hull(k, L, 4.9, 1.95, { bands: [[0, .13, '#26344f'], [.13, .20, '#ffffff'], [.20, .24, '#7d93b0'], [.24, 1, W]], floor: .93, deck: '#e6dcc8', sheer: .42, rake: .13, wall: .12, aft: .06 });
  for (let i = 0; i < 4; i++) k.box(1.25, .36, .06, -3.0 + i * 1.75, 1.02, 2.27, N, gl);
  F.slab(k, [[-4.4, 2.0, .1], [-2.3, 4.05, .5], [5.6, 4.05, .2], [5.6, 2.0, .1]], 3.7, 0, W, { bevel: .16 }); F.slab(k, [[-3.55, 2.72, .05], [-2.55, 3.62, .15], [5.1, 3.62, .1], [5.1, 2.72, .1]], 3.78, 0, N, { bevel: .05, ...gl });
  F.slab(k, [[-1.9, 4.05, .1], [-.5, 5.75, .4], [4.4, 5.75, .2], [4.4, 4.05, .1]], 2.9, .0, W, { bevel: .14 }); F.slab(k, [[-1.25, 4.62, .05], [-.55, 5.4, .12], [3.9, 5.4, .1], [3.9, 4.62, .1]], 2.98, 0, N, { bevel: .05, ...gl });
  k.box(8.2, .16, 4.2, 2.3, 4.02, 0, W, { under: 1 }); k.box(6.6, .16, 3.3, 2.2, 5.74, 0, W, { under: 1 }); F.slab(k, [[1.2, 5.9, .1], [2.3, 7.2, .2], [3.0, 7.2, .2], [2.7, 5.9, .1]], .3, .95, W, { bevel: .05 }); F.slab(k, [[1.2, 5.9, .1], [2.3, 7.2, .2], [3.0, 7.2, .2], [2.7, 5.9, .1]], .3, -.95, W, { bevel: .05 }); k.box(1.0, .16, 2.3, 2.62, 7.12, 0, W, { under: 1 }); k.ball(.42, 2.6, 7.6, 0, W, { sc: [1, .8, 1] });
  k.box(2.3, .3, 2.0, -5.2, 2.18, 0, '#c9d6e2'); k.box(1.5, .5, 2.9, 7.3, 1.85, 0, '#c9d6e2'); k.box(1.3, .18, 4.2, L / 2 + .5, .42, 0, '#d9c7a4', { under: 1 });
  for (const g of [1, -1]) { k.tube([[-8.0, 3.35, g * .35], [-6.2, 3.15, g * 1.75], [-4.4, 2.95, g * 2.2]], .035, '#c7d0d8', { n: 8, seg: 5 }); for (const [x, y, z] of [[-7.2, 2.6, 1.1], [-6.0, 2.45, 1.8], [-4.8, 2.3, 2.15]]) k.cyl(.03, .03, .7, x, y, g * z, '#c7d0d8', { seg: 5 }); }
}
// one long flat barge: pct units long, three metres to the unit, one crate for each whole percent
function barge(k, pct, o) {
  const L = pct * 3, D = o.depth ?? 3.7, H = 1.15, n = Math.floor(pct), g = .30, w = (L - 2 * g) / n;
  F.slab(k, [[0, H, .02], [.95, 0, .02], [L - .95, 0, .02], [L, H, .02]], D, 0, o.hull, { bevel: .02 }); k.box(L, .20, D + .16, L / 2, H - .16, 0, o.rim, { under: 1 }); k.box(L - .5, .03, D - .3, L / 2, H + .04, 0, o.deck);
  for (let i = 0; i < n; i++) { const x = g + (i + .5) * w, W = w - .24, d = D - .66, h = 2.55, c = o.crates[Math.floor(k.r(0, o.crates.length))], f = o.frame, y0 = H + .06, top = y0 + h, zf = d / 2; k.box(W, h, d, x, y0, 0, c, { j: .02 }); for (const y of [.27, .51, .75]) k.box(W - .04, .075, .02, x, y0 + h * y, zf + .005, f, { under: 1 }); for (const z of [-.25, 0, .25]) k.box(W - .04, .015, .085, x, top, z * d, f, { under: 1 }); for (const s of [-1, 1]) k.box(.26, h, .07, x + s * (W / 2 - .13), y0, zf + .02, c, { j: .03 }); }
}
const LOW = { hull: '#6f8798', rim: '#f1ede2', deck: '#b9b3a4', frame: '#a79f8d', crates: ['#e3ddcd', '#dcd6c6', '#e8e3d6', '#d9d6cb'] }, TOP = { hull: '#2a3853', rim: '#5d7190', deck: '#46587a', frame: '#18223a', crates: ['#2c3b5b', '#31416a', '#293755', '#34466c'] };
const info = {}; const rope = (k, a, b, sag = .5) => k.tube([a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - sag, (a[2] + b[2]) / 2], b], .055, '#f3efe4', { n: 14, seg: 6 });
/* ---------------------------------------------------------------- paper on a table. One unit = 1%; the visible length of each strip, tip to tip, is exact */
function strip(k, x, z0, pct, o = {}) {
  const w = o.w ?? 5.2, n = 150, curl = o.curl ?? 1.9, rise = o.rise ?? .8, path = N => { const P = []; let z = 0, y = 0; const ds = N / n; for (let i = 0; i <= n; i++) { const s = i * ds, e = N - s; let a = 0; a -= .55 * Math.exp(-s / .55); a += .11 * Math.sin(s * 1.25 + x) * Math.min(1, e / 3) * .9; if (e < curl) a += Math.pow(1 - e / curl, 1.25) * rise * 1.9; P.push([z, y, a]); z += Math.cos(a) * ds; y += Math.sin(a) * ds; } const lo = Math.min(...P.map(p => p[1])); return P.map(p => [p[0], p[1] - lo + .03, p[2]]); };
  const seen = P => { const s = P.map(p => p[0] * S - p[1] * C); return [Math.min(...s), Math.max(...s)]; }; let N = pct; for (let i = 0; i < 8; i++) { const [a, b] = seen(path(N)); N *= pct * S / (b - a); } const P = path(N), [a] = seen(P), off = -a / S; // shift so that the strip's visible top is at z0
  const at = (s, u, up = 0) => { const f = Math.min(n - 1e-6, Math.max(0, s / N * n)), i = Math.floor(f), t = f - i, p = P[i], r = P[i + 1], an = p[2]; return V(x + u, p[1] + (r[1] - p[1]) * t + up * Math.cos(an), z0 + off + p[0] + (r[0] - p[0]) * t - up * Math.sin(an)); };
  const c = o.c || '#ffffff', th = .17, nt = Math.round(w / .26), tw = w / nt; for (let i = 0; i < n; i++) { const s0 = i / n * N, s1 = (i + 1) / n * N; if (s1 < th || s0 > N - th) continue; k.quad(at(Math.min(s1, N - th), -w / 2), at(Math.min(s1, N - th), w / 2), at(Math.max(s0, th), w / 2), at(Math.max(s0, th), -w / 2), c); }
  for (let j = 0; j < nt; j++) { const u = -w / 2 + j * tw; k.tri(at(th, u), at(th, u + tw), at(0, u + tw / 2), c); k.tri(at(N - th, u + tw), at(N - th, u), at(N, u + tw / 2), c); }
  const line = (s, u0, u1, h, cl) => k.quad(at(s + h, u0, .02), at(s + h, u1, .02), at(s, u1, .02), at(s, u0, .02), cl), m = .62; const s0 = o.head ?? 3.5, s1 = N - (o.foot ?? 3.4); let i = 0; for (let s = s0; s < s1; s += .50, i++) { let u = -w / 2 + m; const e = u + k.r(.9, 2.5); while (u < e) { const g = Math.min(e - u, k.r(.35, .8)); line(s, u, u + g, .13, '#a9b4c3'); u += g + .13; } line(s, w / 2 - m - k.r(.55, .82), w / 2 - m, .13, '#a9b4c3'); } line(s1 + .1, -w / 2 + m, w / 2 - m, .06, '#7f8ca0');
  return { N, top: z0, len: pct };
}
const V_ = {
  tow() { const pct = q.pct, lo = q.kind === 'low', s = q.vs ?? (lo ? 1.25 : .74), gap = q.gap ?? (lo ? 5.0 : 2.2), Lv = lo ? 5.8 : 17, xs = -gap, cx = xs - Lv / 2 * s; add(k => barge(k, pct, lo ? LOW : TOP), 5); add(k => k.at(cx, 0, 0, k => lo ? skiff(k) : yacht(k), 0, s), 7);
    const ys = lo ? .72 * s : 1.7 * s, zb = 1.35; add(k => { const e = [xs - .02, ys, 0], j = [-1.15, .86, 0]; rope(k, e, j, lo ? .28 : .3); for (const g of [-1, 1]) k.tube([j, [.12, 1.1, g * zb]], .055, '#f3efe4', { n: 3, seg: 6 }); }, 9); Object.assign(info, { bow: cx - Lv / 2 * s, stern: xs, len: pct * 3 }); },
  bill() { const B = q.boards || ['#5f97c9', '#5a92c5', '#649bcc', '#578ec1']; window.boards = add(k => { const w = 3.3; for (let i = -12; i < 14; i++) { k.box(90, .5, w - .07, 0, -.5, i * w, B[((i % 4) + 4) % 4], { j: .03 }); } k.box(90, .1, 90, 0, -.7, 0, '#2c4d74'); }, 5); add(k => { for (const r of q.strips) k.at(r.x, 0, r.z, k => { info[r.pct] = strip(k, 0, 0, r.pct, r); }, r.rot || 0); }, 8);
    if (q.window) ghost(k => { const d = town.sd, { x, z, w, h, nx = 2, ny = 2, bar = .5 } = q.window, X = -34, t = p => { const f = (p[0] - X) / -d.x; return [p[1] + d.z * f, d.y * f]; }; // the lit patch on the table starts at x and runs w to the right, z to z + h along its left side; carried back up to the wall
      const lo = t([x, z]), hi = t([x + w, z]), y0 = lo[1], y1 = hi[1], z0 = lo[0], R = 90, r = (za, zb, ya, yb) => k.quad(V(X, ya, za), V(X, ya, zb), V(X, yb, zb), V(X, yb, za), '#fff'), zs = y => z0; r(-R, z0, -5, R); r(z0 + h, R, -5, R); r(z0, z0 + h, -5, y0); r(z0, z0 + h, y1, R); for (const vf of q.window.vcuts || Array.from({ length: nx - 1 }, (_, i) => (i + 1) / nx)) { const y = y0 + (y1 - y0) * vf; r(z0, z0 + h, y - bar / 2, y + bar / 2); } for (const f of q.window.cuts || Array.from({ length: ny - 1 }, (_, i) => (i + 1) / ny)) { const c = z0 + h * f; r(c - bar / 2, c + bar / 2, y0, y1); } }); },
};
town.size(); town.hour(q.t ?? 1.6); if (q.sun) town.sd.set(...q.sun).normalize(); town.scene.fog.near = 1e5; town.scene.fog.far = 2e5; V_[q.view]();
// the camera: no perspective; q.x, q.y = the world point (on the water or table) at the picture's left edge / top edge plus offsets, in css px
const cam = town.cam = new T.OrthographicCamera(0, 1, 0, 1, 1, 400), W = q.w / q.ppm, H = q.h / q.ppm, x0 = -q.ox / q.ppm, y0 = q.oy / q.ppm; cam.left = x0; cam.right = x0 + W; cam.top = y0; cam.bottom = y0 - H; const D = 160; cam.position.set(0, S * D, C * D); cam.up.set(0, 1, 0); cam.lookAt(0, 0, 0); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
town.v = { x: x0 + W / 2, d: 60 }; town.ppm = () => q.ppm; const sh = town.sun.shadow.camera; sh.top = q.shadow || 24; sh.bottom = -(q.shadow || 24); if (q.view === 'bill') for (const l of town.sky) { l.shadow.camera.top = 40; l.shadow.camera.bottom = -40; }
if (q.sunI) town.sun.intensity *= q.sunI; if (q.amb) { for (const l of town.sky) l.intensity *= q.amb; town.hemi.intensity *= q.amb; }
if (q.nb) for (const l of [town.sun, ...town.sky]) { l.shadow.normalBias = q.nb; l.shadow.bias = -.0012; }
if (q.pass === 'shade') { if (window.boards) window.boards.visible = false; for (const l of town.sky) l.visible = false; const p = new T.Mesh(new T.PlaneGeometry(400, 400), new T.ShadowMaterial({ opacity: 1, color: '#000' })); p.rotation.x = -Math.PI / 2; p.receiveShadow = true; town.scene.add(p); root.traverse(o => { if (o.isMesh) o.material = unseen; }); }
if (q.pass === 'mirror') root.scale.y = -1;
if (q.pass === 'paper') window.boards.visible = false;   // the papers alone, see-through round them, the window's light still on them
if (q.pass === 'fine') { root.traverse(o => { if (o.isMesh) o.material = new T.MeshBasicMaterial({ vertexColors: true, side: T.DoubleSide }); }); }
window.shot = () => { town.fresh = true; town.render(0); return town.canvas.toDataURL('image/png'); }; window.info = () => info; window.ok = 1;

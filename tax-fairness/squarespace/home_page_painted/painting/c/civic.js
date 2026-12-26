// What the taxes pay for, and the two staircases
import { T, V, col } from './kit.js';
import { W, boards, rail, railZ, louver, pane, door, lamp, steps, hip, gable, palm, clump, plumeria, ti, hedge, rock, leaf } from './parts.js';
import { person, slab, SKIN, ambulance } from './folk.js';
const GLASS = '#5f93a6';
const plus = (k, s, x, y, z, c, d = .16) => { k.box(s * .32, s, d, x, y - s / 2, z, c, { under: 1 }); k.box(s, s * .32, d - .002, x, y - s * .16, z, c, { under: 1 }); };
export { plus };
export const bench = (k, x, z, w = 1.7, c = '#b78b5b') => { for (const d of [0, .14, .28]) k.box(w, .05, .11, x, .45, z + d, c, { j: .04, under: 1 }); for (const d of [.62, .78]) k.box(w, .1, .04, x, d, z - .08, c, { j: .04, under: 1 }); for (const s of [-1, 1]) { k.box(.07, .46, .42, x + s * (w / 2 - .15), 0, z + .14, '#5b6472'); k.box(.07, .5, .06, x + s * (w / 2 - .15), .42, z - .1, '#5b6472'); } };
export const pot = (k, x, z, y = 0, h = 1, c = '#c96f4a', g = '#4d9a63') => { k.cyl(.2 * h, .14 * h, .34 * h, x, y, z, c, { seg: 14 }); for (let i = 0; i < 11; i++) leaf(k, x, y + .3 * h, z, i * 2.399, 1.15 - i * .03, .62 * h, .1, g, k.r(.82, 1.12)); };

// Health center: one low hall, a two-storey wing behind sun fins, a canopy to drive under
export function clinic(k) {
  const A = '#7cc7c9', B = '#3c73b9', Wt = '#fbf7ef', S = '#d9d2c6', zf = 3.4;
  k.box(24.5, .2, 12.5, .6, 0, 2.2, S); k.box(15, 3.75, 8, -3.2, .2, -.6, Wt); boards(k, 15, .95, -3.2, .2, zf + .03, A, 0, .28);
  for (let i = 0; i < 7; i++) pane(k, 1.86, .74, -9.4 + i * 2.06, 3.02, zf, Wt, { nx: 2, glass: GLASS });
  k.box(5.5, 2.75, .12, -5.6, .2, zf + .02, Wt); for (let i = 0; i < 4; i++) pane(k, 1.24, 2.5, -7.55 + i * 1.3, .24, zf + .09, '#e9e4da', { glass: '#7fb1be', ny: 1, e: .1 }); k.box(.05, .7, .05, -5.72, 1.0, zf + .28, '#5b6472', { under: 1 }); k.box(.05, .7, .05, -5.48, 1.0, zf + .28, '#5b6472', { under: 1 });
  for (const x of [-1.2, 1.5]) louver(k, 2.1, 1.3, x, 1.3, zf, Wt, { mid: 2 });
  k.box(16.7, .36, 10.4, -3.4, 3.95, .3, Wt); k.box(16.76, .13, 10.46, -3.4, 4.05, .3, B);
  k.box(8.4, .3, 6.2, -5.6, 2.98, 6.4, Wt); k.box(8.46, .1, 6.26, -5.6, 3.07, 6.4, A); for (const x of [-9.3, -1.9]) for (const z of [5, 9]) k.cyl(.1, .1, 2.8, x, .2, z, Wt, { seg: 14 });
  // wing
  k.box(8.2, 7.5, 7.4, 7.9, .2, -.7, Wt); for (let i = 0; i < 3; i++) { pane(k, 2.2, 1.8, 5.5 + i * 2.4, 4.9, 3.0, Wt, { nx: 3, glass: GLASS }); louver(k, 2.1, 1.5, 5.5 + i * 2.4, 1.2, 3.0, Wt, { mid: 2 }); }
  k.box(8.3, .22, 1.25, 8.17, 4.2, 3.6, Wt, { under: 1 }); k.box(8.3, .22, 1.25, 8.17, 7.1, 3.6, Wt, { under: 1 }); for (let i = 0; i <= 17; i++) k.box(.09, 2.7, .72, 4.2 + i * .465, 4.42, 3.75, [A, '#a9dcd9', B, A, '#dff1ee'][i % 5]);
  k.box(8.6, .32, 8.6, 8.32, 7.7, -.4, Wt); k.box(8.62, .12, 8.66, 8.33, 7.78, -.4, B);
  // sign pier
  k.box(2.5, 9.4, .8, 2.75, .2, 3.4, Wt); plus(k, 1.7, 2.75, 7.6, 3.86, B, .2);
  // ramp rail, planting
  rail(k, 4.3, 12, .2, 8.0, .95, '#e9e4da', .3, .035); hedge(k, 4.2, 12.4, 9.3, .8, '#5c9f5f', '#f6f0e0'); for (const x of [4.6, 6.6, 9.4, 11.6]) ti(k, x, 5.4, 1.5, x > 7 ? '#b8456a' : '#4d9a63', .2); pot(k, -2.3, 4.1, .2, 1.1, B); pot(k, -8.8, 4.1, .2, 1.1, B); bench(k, .6, 5.0, 2);
}

// The health center on the page's street, condensed: the sign pier and a wing two windows wide.
// The ambulance stands beside it, nose to the street, under an overhang of its own
export function clinicSmall(k) {
  const A = '#7cc7c9', B = '#3c73b9', Wt = '#fbf7ef', S = '#d9d2c6', w = 5.7, x0 = 3.8, x1 = x0 + w, c = x0 + w / 2, r = 13.5;
  const cover = (a, b, z0, z1, h, posts) => { k.box(b - a, .3, z1 - z0, (a + b) / 2, h, (z0 + z1) / 2, Wt, { under: 1 }); k.box(b - a + .06, .1, z1 - z0 + .06, (a + b) / 2, h + .09, (z0 + z1) / 2, A); for (const [x, z] of posts) k.cyl(.1, .1, h - .18, x, .2, z, Wt, { seg: 14 }); };
  k.box(r - .9, .2, 12.5, (r + .9) / 2, 0, 2.2, S); k.box(3.4, .06, 3.2, 11.6, 0, 9.4, '#cfc8bc');
  k.box(w, 7.5, 7.4, c, .2, -.7, Wt); for (let i = 0; i < 2; i++) pane(k, 2.4, 1.8, c + (i - .5) * 2.7, 4.9, 3.0, Wt, { nx: 3, glass: GLASS });
  for (const y of [4.2, 7.1]) k.box(w + .1, .22, 1.25, c + .05, y, 3.6, Wt, { under: 1 }); for (let i = 0; i <= 12; i++) k.box(.09, 2.7, .72, x0 + .15 + i * .455, 4.42, 3.75, [A, '#a9dcd9', B, A, '#dff1ee'][i % 5]);
  k.box(w + .5, .32, 8.6, c + .3, 7.7, -.4, Wt); k.box(w + .52, .12, 8.66, c + .3, 7.78, -.4, B);
  k.box(2.5, 9.4, .8, 2.75, .2, 3.4, Wt); plus(k, 1.7, 2.75, 7.6, 3.86, B, .2);
  for (const s of [-1, 1]) { pane(k, 1.3, 2.5, 5.5 + s * .66, .24, 3.1, '#e9e4da', { glass: '#7fb1be', ny: 1, e: .1 }); k.box(.05, .7, .05, 5.5 + s * .12, 1.0, 3.3, '#5b6472', { under: 1 }); } louver(k, 1.7, 1.5, 8.35, 1.2, 3.0, Wt, { mid: 2 });
  cover(4.05, 7.1, 3, 4.5, 3.05, []); cover(9.5, 13.3, -2.2, 5.0, 3.2, [[13.05, 4.7], [13.05, -1.9]]);
  hedge(k, 7.4, 9.5, 5.2, .75, '#5c9f5f', '#f6f0e0'); hedge(k, 1.4, 3.1, 6.6, .75, '#5c9f5f', '#f6f0e0'); ti(k, 2.3, 5.2, 1.5, '#b8456a', .2);
  k.at(11.45, .2, 1.7, k => ambulance(k, 0, 0), -Math.PI / 2, .9);
}

const FINE = { e: .9 };                                                                                // signs, carts: painted with the finest brush (scenes.py)

// Public elementary school as they are built here now: cream walls with blue bands, sunshades over the classroom windows, a covered walk along the front that carries the sign, a tall glass entrance under a slanted roof
export function school(k, n = 4, o = {}) {
  const b = 2.6, E = 5.25, w = n * b + E, x0 = -w / 2, xe = x0 + n * b, x1 = w / 2, zw = 1.5, ze = 2.3, zc = 5.6, wall = '#fbf0da', Wt = '#fdf9f0', B = '#3c73b9', G = '#3f8f86', Y = '#efc15c', dc = [B, G, '#c9583a'], cx = (x0 + xe) / 2;
  k.box(w + 1.6, .22, 14, 0, 0, -1.6, '#d9d2c6');
  // classrooms, two floors
  k.box(n * b, 6.95, 8.8, cx, .22, zw - 4.4, wall); k.box(n * b + .5, .3, 9.4, cx - .1, 7.15, zw - 4.3, Wt); k.box(n * b + .56, .1, 9.46, cx - .1, 7.23, zw - 4.3, G);
  for (let i = 0; i <= n; i++) k.box(.44, 6.95, .22, i === n ? xe - .22 : i ? x0 + i * b : .22 + x0, .22, zw + .08, B);
  for (let i = 0; i < n; i++) { const x = x0 + (i + .5) * b;
    pane(k, 1.92, 1.36, x, 5.02, zw + .02, Wt, { nx: 3, glass: GLASS }); k.box(1.92, .34, .06, x, 4.66, zw + .03, ['#9fcfc6', '#f3d48a', '#a9c6e6'][i % 3]); k.box(2.2, .1, .9, x, 6.47, zw + .45, G, { under: 1 });
    door(k, x - b * .29, .24, zw + .02, .95, 2.15, dc[i % 3], Wt); louver(k, 1.3, 1.25, x + b * .15, 1.12, zw + .02, Wt, { mid: 2 }); }
  // entrance hall: a slanted top, cream on the low side, glass on the high side
  const yL = 7.75, yR = 9.35, top = x => yL + (yR - yL) * (x - xe) / E, xg = xe + 1.75, xr = x1 - .5, zb = -6.8, face = (a, c, y0, z, cl, q = {}) => k.quad(V(a, y0, z), V(c, y0, z), V(c, top(c), z), V(a, top(a), z), cl, q);
  face(xe, x1, .22, ze - .3, wall); face(xe, xg, .22, ze, wall); face(xr, x1, .22, ze + .02, B); k.quad(V(xe, .22, zb), V(xe, .22, ze), V(xe, yL, ze), V(xe, yL, zb), wall); k.quad(V(x1, .22, ze), V(x1, .22, zb), V(x1, yR, zb), V(x1, yR, ze), wall);
  const nc = 3, cw = (xr - xg) / nc; for (let i = 0; i < nc; i++) { const a = xg + i * cw, e = k.r(.2, .8); for (const [y0, y1] of [[4.3, 5.7], [5.7, 7.1], [7.1, 99]]) { const l = Math.min(y1, top(a)), r = Math.min(y1, top(a + cw)); k.quad(V(a, y0, ze - .02), V(a + cw, y0, ze - .02), V(a + cw, r, ze - .02), V(a, l, ze - .02), i % 2 === (y0 > 5) ? '#6fa3b5' : GLASS, { k: 1, e }); } }
  for (let i = 0; i <= nc; i++) { const x = xg + i * cw; k.box(.13, top(x) - 4.2, .14, x, 4.2, ze + .04, Wt); } for (const y of [4.3, 5.7, 7.1]) k.box(xr - xg, .12, .13, (xg + xr) / 2, y - .06, ze + .04, Wt, { under: 1 });
  const an = Math.atan2(yR - yL, E), La = (E + 1.7) / Math.cos(an); k.at((xe + x1) / 2 + .25, (yL + yR) / 2 + .07 + .14, (ze + zb) / 2 + .7, k => { k.box(La, .12, ze - zb + 1.6, 0, -.1, 0, '#d2a878', { under: 1 }); k.box(La + .1, .27, ze - zb + 1.7, 0, .02, 0, Wt, { under: 1 }); k.box(La + .16, .11, ze - zb + 1.76, 0, .2, 0, G, { under: 1 }); }, 0, 1, an);
  // doors under the walk
  k.box(xr - xg + .1, 2.9, .06, (xg + xr) / 2, .22, ze - .02, '#dfeaea'); pane(k, xr - xg, 2.75, (xg + xr) / 2, .24, ze + .03, Wt, { nx: 4, glass: '#7fb1be', e: .2 }); for (const s of [-1, 1]) k.box(.05, .7, .06, (xg + xr) / 2 + s * .13, 1.0, ze + .2, '#4a5560', { under: 1 });
  // the covered walk and its sign
  const c0 = x0 - .2, c1 = x1 + .3, cm = (c0 + c1) / 2; k.box(c1 - c0, .14, zc - zw + .2, cm, 3.36, (zc + zw) / 2, Wt, { under: 1 }); k.box(c1 - c0, 1.10, .2, cm, 3.32, zc, B, { under: 1 }); k.box(c1 - c0 + .06, .1, .34, cm, 4.40, zc, Wt, { under: 1 });
  const m = n + 2; for (let i = 0; i < m; i++) k.cyl(.15, .15, 3.2, c0 + .5 + (c1 - c0 - 1) * i / (m - 1), .16, zc - .1, Y, { seg: 16 });
  letters(k, 'ELEMENTARY SCHOOL', o.sx ?? .5, 3.51, zc + .12, o.sh || .72, '#fffaf0', .19, .17);
  // planting by the door
  hedge(k, x1 - 1.0, x1 + (o.hedge ?? 1.6), 7.1, .75, 0, '#fff6e4');
}

// Breeze block: a square frame, a ring and four short arms
function breeze(k, nx, ny, x, y, z, s, c) { for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) k.at(x + (i - (nx - 1) / 2) * s, y + (j + .5) * s, z, k => { const t = s * .1, h = s / 2; k.box(s, t, .2, 0, h - t, 0, c, { under: 1 }); k.box(s, t, .2, 0, -h, 0, c, { under: 1 }); k.box(t, s - 2 * t, .2, h - t / 2, -h + t, 0, c); k.box(t, s - 2 * t, .2, -h + t / 2, -h + t, 0, c); k.cyl(s * .25, s * .25, .2, 0, 0, -.1, c, { rot: [Math.PI / 2, 0, 0], seg: 18, open: 1 }); k.geo(new T.RingGeometry(s * .19, s * .255, 20), 0, 0, .1, c); k.cyl(s * .19, s * .19, .2, 0, 0, -.1, c, { rot: [Math.PI / 2, 0, 0], seg: 18, open: 1 }); for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) k.box(dx ? s * .18 : t, dy ? s * .18 : t, .2, dx * s * .33, dy * s * .33 - (dy ? s * .09 : t / 2), 0, c, { under: 1 }); }); }
// a screen door in front of a front door: a metal frame with a bar across the middle, the door's own color dimmed behind the mesh. k.fine: the mesh itself, for the model one can turn
const screen = (k, x, y, z, w, h, c) => { const M = '#cfd4d6', f = .075, a = col(c), d = col('#59636a'), t = a.r + a.g + a.b > 2.2 ? .62 : .36, m = '#' + a.clone().lerp(d, t).getHexString(), zz = z + .2; k.box(w, h, .02, x, y, zz, m); for (const s of [-1, 1]) k.box(f, h, .06, x + s * (w - f) / 2, y, zz + .02, M); for (const [yy, hh] of [[0, .16], [h * .46, .1], [h - f, f]]) k.box(w, hh, .06, x, y + yy, zz + .02, M, { under: 1 }); k.box(.04, .16, .07, x + w * .5 - .13, y + h * .47, zz + .06, '#5b6472', { under: 1 });
  if (k.fine) { const L = '#' + col(m).clone().lerp(col('#20262b'), .45).getHexString(); for (let u = -w / 2 + f + .03; u < w / 2 - f; u += .045) k.box(.006, h - .2, .004, x + u, y + .14, zz + .014, L); for (let v = .19; v < h - f; v += .045) k.box(w - 2 * f, .006, .004, x, y + v, zz + .014, L); } };
// The three-storey walk-up every neighbourhood has
export function walkup(k, n = 4) {      // n: homes on each floor
  // A Hawaiʻi walk-up: every front door opens on one long open walkway a floor, and the walkways run straight into the stairs at the end. No private balconies, nothing dividing the walkway
  const b = 3.3, w = n * b, q = w / 13.2, H = 2.85, zw = 1.9, zc = 3.7, zf = 4.05, wall = '#f4b8a2', Wt = '#fdf8f0', dc = ['#3c73b9', '#fdf8f0', '#3f8f86', '#c2470f', '#8fd0cf', '#3c73b9', '#fdf8f0', '#d4541e', '#3f8f86', '#fdf8f0', '#3c73b9', '#c2470f'];
  const l = -w / 2, e = w / 2, bs = .63, pw = bs * 4, px = e + 1.3, pr = px + pw, R = pr + .42, TH = 9.75;      // e: where the homes end and the landing begins; px to pr: breeze blocks; R: the far side of the stairs
  k.box(R - l + 1.6, .2, 13, (R + l) / 2, 0, -1.6, '#d9d2c6'); k.box(w, H * 3 + .3, 8, 0, .2, zw - 4.05, wall);
  for (let f = 0; f < 3; f++) { const y = .2 + f * H; if (f) { k.box(pr - l + .15, .28, zf - zw + .15, (pr + l - .15) / 2, y - .26, (zf + zw - .15) / 2, Wt, { under: 1 }); rail(k, l + .02, px - .05, y, zc + .1, 1.0, Wt, .16, .035); }
    for (let i = 0; i < n; i++) { const x = l + (i + .5) * b; door(k, x - b * .3, y + .02, zw, .9, 2.06, dc[f * 4 + i], '#fdf8f0'); screen(k, x - b * .3, y + .02, zw, .96, 2.08, dc[f * 4 + i]); louver(k, 1.5, 1.2, x + b * .17, y + 1.0, zw, Wt, { mid: 2 }); lamp(k, x - b * .3 + .68, y + 2.0, zw + .14, .06); }
    // the stairs: a landing level with the walkway, a flight going up behind it, blocks from this floor to the next
    if (f) k.box(R - e, .2, 4, (R + e) / 2, y - .2, 1.9, '#d9d2c6', { under: 1 }); if (f < 2) for (let i = 0; i < 9; i++) k.box(.3, .5, 1.25, e + .2 + i * .29, y - .2 + i * H / 9, .9, '#d9d2c6', { under: 1 });
    k.box(pw, H - .28, .08, (px + pr) / 2, y, zf - .42, '#8fa5ad'); breeze(k, 4, 4, (px + pr) / 2, y + .02, zf - .2, bs, '#fffaf2'); k.box(.14, H - .24, .34, px - .02, y, zf - .22, Wt); }
  k.box(R - e, TH, 4.6, (R + e) / 2, .2, -2.4, wall); k.box(.42, TH, zf + .3, R - .21, .2, (zf - .3) / 2, wall);
  k.box(w + .5, .3, 11, -.2, H * 3 + .3, -.7, Wt); k.box(w + .56, .1, 11.06, -.2, H * 3 + .4, -.7, '#3c73b9');
  for (let i = 0; i < (n > 3 ? 5 : 4); i++) k.at(l + 1.5 + i * 2.1, H * 3 + .75, 1.2, k => { k.box(1.95, .06, 1.7, 0, 0, 0, '#34568c', { under: 1 }); for (let j = 1; j < 4; j++) k.box(.03, .07, 1.7, -.975 + j * .4875, 0, 0, '#9fb6d6'); k.box(1.95, .07, .03, 0, 0, 0, '#9fb6d6'); }, 0, 1, 0, .5);
  const y3 = .2 + 3 * H - .26; k.box(R - e, TH + .2 - y3, .5, (R + e) / 2, y3, zf - .25, wall, { under: 1 }); k.box(.3, TH + .2 - y3, zf, e + .15, y3, zf / 2, wall, { under: 1 }); k.box(R - e + .3, .3, 9.4, (R + e) / 2, TH + .2, -.3, Wt); k.box(R - e + .36, .1, 9.46, (R + e) / 2, TH + .3, -.3, '#3c73b9');
  pot(k, -.4, 4.4, .2, 1.1); pot(k, -5.8 * q, 4.4, .2, 1);
  hedge(k, l + .2, -1, 6.4, .8, '#5c9f5f', '#ffd3dc'); hedge(k, 1.4, e - .2, 6.4, .8, '#5c9f5f', '#ffd3dc'); hedge(k, px + .1, R + .1, 6.4, .8, '#5c9f5f', '#ffd3dc');
}

// Scalloped edge of an awning, and crates of fruit and greens
const scallop = (k, w, x, y, z, c1, c2, n) => { const s = w / n; for (let i = 0; i < n; i++) { const g = new T.CircleGeometry(s / 2, 10, Math.PI, Math.PI); k.geo(g, x - w / 2 + (i + .5) * s, y, z, i % 2 ? c2 : c1, { w: .12 }); k.quad(V(x - w / 2 + i * s, y - .001, z), V(x - w / 2 + (i + 1) * s, y - .001, z), V(x - w / 2 + (i + 1) * s, y + .16, z), V(x - w / 2 + i * s, y + .16, z), i % 2 ? c2 : c1, { w: .12 }); } };
const crate = (k, x, y, z, w, f) => k.at(x, y, z, k => { const c = '#c99c68'; k.box(w, .04, .56, 0, 0, 0, c, { under: 1 }); for (const s of [-1, 1]) k.box(.04, .2, .56, s * w / 2, 0, 0, c); for (const [yy, zz] of [[.02, .28], [.12, .28], [.06, -.28]]) k.box(w, .08, .03, 0, yy, zz, c, { j: .06 }); f(k, w); }, 0, 1, 0, .42);
const fruit = (c, r, o = {}) => (k, w) => { for (let zz = -.2; zz < .24; zz += r * 1.75) for (let xx = -w / 2 + r; xx < w / 2 - r * .5; xx += r * 1.9) k.ball(r, xx + k.r(-.01, .01), .16 + k.r(0, .05), zz, Array.isArray(c) ? c[(k.r() * c.length) | 0] : c, { seg: 9, seg2: 7, sc: o.sc, j: .06 }); };
const pine = (k, w) => { for (let xx = -w / 2 + .14; xx < w / 2; xx += .25) for (const zz of [-.12, .12]) { k.ball(.115, xx, .2, zz, '#d9a441', { seg: 9, seg2: 8, sc: [1, 1.45, 1] }); for (let i = 0; i < 8; i++) leaf(k, xx, .34, zz, i * 2.399, 1.5, .2, .035, '#4d9a63', k.r(.85, 1.1)); } };
const banana = (k, w) => { for (let xx = -w / 2 + .16; xx < w / 2; xx += .27) for (let i = 0; i < 7; i++) { const a = (i - 3) * .17; k.tube([[xx + a * .2, .34, .0], [xx + a * .75, .22, .1], [xx + a * .8, .08, .13]], .035, i % 3 ? '#f2cf57' : '#e8c04a', { n: 5, seg: 6 }); } };
const greens = (k, w) => { for (let xx = -w / 2 + .12; xx < w / 2; xx += .22) for (const zz of [-.12, .1]) clump(k, .15, xx, .2, zz, k.r() > .5 ? '#7fb868' : '#5c9f5f', { d: 2, w: 0, sy: .9 }); };
// Block letters for the store's sign, each a few strokes of a wide brush. A letter: how wide, then its strokes, in a box one unit high
const arc = (x, y, rx, ry, a, b, n = 16) => Array.from({ length: n + 1 }, (_, i) => { const t = (a + (b - a) * i / n) * Math.PI / 180; return [x + rx * Math.cos(t), y + ry * Math.sin(t)]; });
const ABC = { G: [.78, [arc(.38, .5, .31, .42, 50, 318), [[.70, .17], [.70, .48], [.44, .48]]]], R: [.72, [[[.09, 0], [.09, 1]], [[.09, .92], [.38, .92], ...arc(.38, .705, .24, .215, 90, -90), [.09, .49]], [[.36, .49], [.66, 0]]]], O: [.78, [arc(.38, .5, .31, .42, 0, 360)]], C: [.74, [arc(.38, .5, .31, .42, 48, 312)]], E: [.62, [[[.09, 0], [.09, 1]], [[.02, .92], [.57, .92]], [[.09, .5], [.5, .5]], [[.02, .08], [.57, .08]]]], Y: [.70, [[[.04, 1], [.35, .44]], [[.66, 1], [.35, .44]], [[.35, .48], [.35, 0]]]],
  A: [.78, [[[.06, 0], [.39, 1]], [[.72, 0], [.39, 1]], [[.18, .29], [.60, .29]]]], H: [.74, [[[.09, 0], [.09, 1]], [[.65, 0], [.65, 1]], [[.09, .5], [.65, .5]]]], L: [.56, [[[.09, 0], [.09, 1]], [[.02, .08], [.54, .08]]]], M: [.90, [[[.09, 0], [.09, 1]], [[.81, 0], [.81, 1]], [[.12, .97], [.45, .20]], [[.78, .97], [.45, .20]]]], N: [.76, [[[.09, 0], [.09, 1]], [[.67, 0], [.67, 1]], [[.11, .97], [.65, .03]]]],
  S: [.66, [[...arc(.33, .705, .235, .215, 32, 270), ...arc(.33, .285, .245, .205, 90, -148)]]], T: [.66, [[[.33, 0], [.33, 1]], [[.02, .92], [.64, .92]]]], ' ': [.30, []] };
const letters = (k, word, x, y, z, h, c, t = .17, gap = .15) => { let u = x - ([...word].reduce((s, l) => s + ABC[l][0] + gap, -gap) * h) / 2; for (const l of word) { for (const p of ABC[l][1]) for (let i = 1; i < p.length; i++) { const a = p[i - 1], b = p[i], L = Math.hypot(b[0] - a[0], b[1] - a[1]), ex = (b[0] - a[0]) / L, ey = (b[1] - a[1]) / L, m = p.length > 3 ? t * .12 : 0, P = (q, s, d) => V(u + (q[0] + ex * m * d - ey * s * t / 2) * h, y + (q[1] + ey * m * d + ex * s * t / 2) * h, z); k.quad(P(a, -1, -1), P(b, -1, 1), P(b, 1, 1), P(a, 1, -1), c, FINE); } u += (ABC[l][0] + gap) * h; } };
// Shopping carts pushed together, seen from the side
const carts = (k, x, y, z, n, d = .40) => { const F = '#66747f', S = '#dce3e8', bar = (k, x0, y0, x1, y1, t, c, z = .03) => k.at((x0 + x1) / 2, (y0 + y1) / 2, z, k => k.box(Math.hypot(x1 - x0, y1 - y0) + t * .6, t, .03, 0, -t / 2, 0, c, { ...FINE, under: 1 }), 0, 1, Math.atan2(y1 - y0, x1 - x0));
  for (let i = n - 1; i >= 0; i--) k.at(x + i * d, y, z - i * .05, k => { k.quad(V(-.38, .5, 0), V(.42, .62, 0), V(.54, 1.02, 0), V(-.5, 1.0, 0), S, FINE); for (const t of [.25, .5, .75]) bar(k, -.38 + .8 * t, .5 + .12 * t, -.5 + 1.04 * t, 1.0 + .02 * t, .032, F); bar(k, -.44, .75, .48, .82, .032, F); bar(k, -.5, 1.0, .54, 1.02, .06, F); bar(k, -.38, .5, .42, .62, .055, F); bar(k, -.5, 1.0, -.38, .5, .055, F); bar(k, .54, 1.02, .42, .62, .055, F); bar(k, -.38, .5, -.42, .14, .055, F); bar(k, -.42, .2, .44, .2, .055, F); bar(k, -.74, 1.08, -.46, 1.02, .085, '#2f7a6c', .05); for (const a of [-.42, .42]) k.cyl(.09, .09, .06, a, .09, 0, '#39424f', { rot: [Math.PI / 2, 0, 0], seg: 14, ...FINE }); }); };
// The neighborhood grocery store, new: a glass front with the shelves in view, a thin flat canopy, wood slats, plain letters, fruit and greens by the door
export function grocery(k, o = {}) {
  const w = 9.8, zf = 4.4, Wt = '#fdf9f0', wood = '#d9ae7c', dark = '#b98a58', frame = o.frame || '#40546e', band = o.band || '#2f7a6c', ink = o.ink || '#fffaf0', GOODS = ['#d4512e', '#3c73b9', '#f2cf57', '#3f8f86', '#fdf9f0', '#c8371f', '#8bbd6a', '#e8743a'];
  const xl = -w / 2, xs = w / 2 - 2.35, H = 4.95; k.box(w + 2, .18, 13.8, 0, 0, 1.7, '#d9d2c6'); k.box(w - .1, H - .2, 6, 0, .18, zf - 3.12, '#efe6d6');
  // roof: flat and thin, with a shadow under its edge
  k.box(w + .8, .1, 7.2, 0, H - .06, zf - 3.0, dark, { under: 1 }); k.box(w + .86, .2, 7.3, 0, H + .04, zf - 3.0, Wt, { under: 1 });
  // the wide band with the name, and the slatted wall
  k.box(xs - xl, H - 3.2, .16, (xl + xs) / 2, 3.2, zf + .02, band);
  k.box(w / 2 - xs, H - .2, .1, (w / 2 + xs) / 2, .18, zf - .02, dark); { const n = 11, s = (w / 2 - xs) / n; for (let i = 0; i < n; i++) k.box(s * .72, H - .22, .12, xs + (i + .5) * s, .2, zf + .08, wood, { j: .05 }); }
  // glass front: warm inside, full shelves, lamps
  const g0 = xl + .1, g1 = xs - .05, gw = g1 - g0; k.box(gw, 2.95, .04, (g0 + g1) / 2, .2, zf - .02, '#f7e6c4');
  const dx = o.door ?? 1.35, dw = 2.3; for (let r = 0; r < 4; r++) { const y = .5 + r * .56; for (const [a, c] of [[g0, dx - dw / 2 - .1], [dx + dw / 2 + .1, g1]]) { if (c - a < .5) continue; k.box(c - a, .05, .16, (a + c) / 2, y, zf + .06, dark, { under: 1 }); for (let u = a + .06; u < c - .28;) { const t = k.r(.17, .3), h = k.r(.24, .42); k.box(t, h, .1, u + t / 2, y + .05, zf + .07, GOODS[(k.r() * 8) | 0], { j: .05 }); u += t + .035; } } }
  for (let x = g0 + .7; x < g1; x += 1.38) if (Math.abs(x - dx) > dw / 2 + .2) { k.box(.03, .28, .03, x, 2.86, zf + .1, '#4a5560'); k.ball(.13, x, 2.78, zf + .12, '#fffaf0', { seg: 12, seg2: 9 }); }
  k.box(dw, 2.6, .05, dx, .2, zf + .03, '#cfe0e0'); for (const s of [-1, 1]) { pane(k, dw / 2, 2.6, dx + s * dw / 4, .2, zf + .08, frame, { f: .1, glass: '#9cc3cb', e: .1 }); k.box(.05, .55, .06, dx + s * .12, 1.0, zf + .24, '#fdf9f0', { under: 1 }); }
  const np = 6; for (let i = 0; i <= np; i++) { const x = g0 + gw * i / np; if (Math.abs(x - dx) > dw / 2 - .05) k.box(.09, 2.98, .16, x, .2, zf + .14, frame); } for (const s of [-1, 1]) k.box(.1, 2.98, .16, dx + s * dw / 2, .2, zf + .14, frame); k.box(gw, .1, .16, (g0 + g1) / 2, 2.8, zf + .14, frame, { under: 1 }); k.box(gw, .12, .18, (g0 + g1) / 2, .18, zf + .14, frame);
  // the canopy
  const ca = xl - .35, cb = xs + .5; k.box(cb - ca, .06, 2.7, (ca + cb) / 2, 3.12, zf + 1.3, wood, { under: 1 }); k.box(cb - ca + .06, .2, 2.76, (ca + cb) / 2, 3.17, zf + 1.3, Wt, { under: 1 }); for (const x of [ca + .25, cb - .25]) k.cyl(.055, .055, 2.98, x, .18, zf + 2.5, frame, { seg: 12 });
  letters(k, 'GROCERY', (ca + cb) / 2 + (o.lx || 0), 3.62, zf + 2.6, .90, ink, .2, .2);
  // stands of fruit and greens
  const S = [[-3.72, [greens, fruit('#c8371f', .085)], [fruit(['#f0913f', '#f5a94a'], .1, { sc: [1, 1.35, 1] }), banana]], [-1.30, [fruit('#6a3f70', .09, { sc: [.85, 1.5, .85] }), pine], [fruit(['#8bbd6a', '#9bc874'], .15), greens]]];
  for (const [x, back, frontRow] of S) { const W2 = 2.2; k.box(W2, .56, 1.45, x, .18, zf + 2.0, wood); k.box(W2 - .16, .4, .06, x, .26, zf + 2.75, o.stand || '#8fc1cf'); k.box(W2, .42, .6, x, .72, zf + 1.55, wood); frontRow.forEach((f, i) => crate(k, x + (i - .5) * 1.08, .84, zf + 2.36, 1.0, f)); back.forEach((f, i) => crate(k, x + (i - .5) * 1.08, 1.24, zf + 1.62, 1.0, f)); }
  carts(k, xs + .85, .18, zf + 1.5, 3);
  // a planter by the slats
  k.box(1.5, .5, .55, w / 2 + .55, .18, zf + 1.0, Wt); hedge(k, w / 2 - .15, w / 2 + 1.25, zf + 1.0, .5, 0, '#fff6e4', .66);
}

// Two homes above the street on lava-rock walls, one step for each 1% of income paid in tax
export const RISE = .33, RUN = .3;
export function terrace(k, x, w, share, o = {}) {
  const n = Math.floor(share), part = share - n, H = share * RISE, zf = 9.2, sw = o.sw || 3, z0 = zf - n * RUN + .25, g = sw / 2 + .34, L = x - w / 2, R = x + w / 2, G = '#8cc06f';
  // earth to either side of the stair and behind it
  for (const [a, b] of [[L, x - g + .1], [x + g - .1, R]]) { k.box(b - a, H - .06, zf + 13.4, (a + b) / 2, 0, (zf - .6 - 14) / 2, '#4f535f'); k.box(b - a, .06, zf + 13.6, (a + b) / 2, H - .06, (zf - .4 - 14) / 2, G); lava(k, a, b, zf - .5, H); }
  k.box(g * 2, H - .06, z0 + 13.6, x, 0, (z0 - .4 - 14) / 2, '#4f535f'); k.box(g * 2, .06, z0 + 13.6, x, H - .06, (z0 - .4 - 14) / 2, G);
  for (const s of [-1, 1]) { k.box(.34, H + .02, zf - z0 + .4, x + s * (sw / 2 + .17), 0, (zf + z0) / 2 - .1, '#8d8f98'); k.box(.44, .1, zf - z0 + .5, x + s * (sw / 2 + .17), H, (zf + z0) / 2 - .1, '#ece5d9'); }
  steps(k, x, z0, sw, n, RISE, RUN, '#fffaf0', '#dd5a20'); k.box(sw, part * RISE, .5, x, n * RISE, z0 - .2, '#dd5a20'); k.box(sw, .05, 1.4, x, H - .04, z0 - .8, '#fffaf0'); return { H, z0 };
}
// fitted lava rock
function lava(k, x0, x1, z, H) { const cs = ['#565a67', '#666a76', '#4b4f5c', '#747680', '#5d5a63']; const rows = Math.round(H / .36), rh = H / rows; for (let j = 0; j < rows; j++) { let x = x0; while (x < x1 - .05) { let w = k.r(.34, .66); if (x1 - x - w < .22) w = x1 - x; k.ball(.5, x + w / 2, j * rh + rh / 2, z + k.r(-.02, .05), cs[(k.r() * 5) | 0], { seg: 9, seg2: 7, sc: [w * 1.06, rh * 1.12, .34], j: .06 }); x += w; } } k.box(x1 - x0, H - .08, .1, (x0 + x1) / 2, 0, z - .03, '#3f424d'); k.box(x1 - x0, .1, .5, (x0 + x1) / 2, H - .04, z, '#e2dbcf'); }
export function mansion(k) {
  const Wt = '#fcf9f3', wd = '#b9875a', w = 10.4; k.box(w + .5, .18, 9, 0, 0, -.6, '#e9e4da');
  k.box(w, 3.0, 6.5, 0, .1, -1.2, '#efe9de'); for (let i = 0; i < 4; i++) pane(k, 1.86, 2.75, -4.05 + i * 1.92, .16, 2.05, '#3f4a5c', { f: .06, glass: '#6d9fb2', e: .1 + i * .05 }); boards(k, 2.5, 2.95, 3.95, .12, 2.07, wd, 0, .2); door(k, 3.95, .14, 2.14, 1.15, 2.35, '#33405a', '#33405a');
  k.box(w + 1.5, .3, 8.2, -.2, 3.08, -.3, Wt, { under: 1 }); k.box(w + 1.3, .02, 8, -.2, 3.05, -.3, wd, { under: 1 });
  k.box(7.4, 2.75, 6, -1.6, 3.38, -1.2, '#efe9de'); for (let i = 0; i < 3; i++) pane(k, 2.1, 2.45, -4.0 + i * 2.2, 3.5, 1.82, '#3f4a5c', { f: .06, glass: '#6d9fb2', e: .15 + i * .08 }); k.box(1.0, 2.75, .3, 1.75, 3.38, 1.75, Wt); k.box(8.9, .28, 7.6, -1.6, 6.13, -.6, Wt, { under: 1 }); k.box(8.7, .02, 7.4, -1.6, 6.1, -.6, wd, { under: 1 });
  for (let i = 0; i < 6; i++) k.box(.05, .92, .05, -4.7 + i * 1.32, 3.38, 3.55, '#3f4a5c'); k.box(6.7, .05, .07, -1.4, 4.28, 3.55, '#3f4a5c'); for (const y of [3.6, 3.8, 4.0]) k.box(6.6, .018, .018, -1.4, y, 3.55, '#7d8796', { under: 1 }); k.box(2.9, .3, .3, 3.7, 3.38, 1.6, Wt); for (let i = 0; i < 3; i++) clump(k, .42, 2.9 + i * .8, 3.7, 1.7, '#5aa25c', { d: 3 });
}

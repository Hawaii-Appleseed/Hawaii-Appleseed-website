// A small model-making kit: painted parts are collected into one mesh per building. Units are metres; z points at the viewer.
import * as T from 'three';
const CC = {}; export const col = h => CC[h] ||= new T.Color(h); const V = (x, y, z) => new T.Vector3(x, y, z);
export class Kit {
  constructor(seed = 7) { this.P = []; this.N = []; this.C = []; this.A = []; this.I = []; this.v = 0; this.S = [new T.Matrix4()]; this.s = seed; this.gl = []; }
  // a soft halo that comes on at night: size in metres, e as for windows
  glow(x, y, z, s, e = 0) { const q = V(x, y, z).applyMatrix4(this.m); this.gl.push([q.x, q.y, q.z, s, e]); }
  r(a = 0, b = 1) { this.s = (this.s * 16807) % 2147483647; return a + (b - a) * ((this.s - 1) / 2147483646); }
  get m() { return this.S[this.S.length - 1]; }
  at(x, y, z, f, ry = 0, s = 1, rz = 0, rx = 0) { const m = new T.Matrix4().compose(V(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz)), V(s, s, s)); this.S.push(this.m.clone().multiply(m)); f(this); this.S.pop(); return this; }
  // o: k kind (0 paint, 1 window, 2 lamp), j brightness jitter, w sway
  vert(p, n, c, f, o) { const q = p.clone().applyMatrix4(this.m), t = n.clone().transformDirection(this.m); this.P.push(q.x, q.y, q.z); this.N.push(t.x, t.y, t.z); this.C.push(c.r * f, c.g * f, c.b * f); this.A.push(o.k || 0, o.e ?? .5, o.w || 0); return this.v++; }
  quad(a, b, c, d, cl, o = {}, f = 1) { const n = V().subVectors(b, a).cross(V().subVectors(d, a)).normalize(), k = col(cl), i = [a, b, c, d].map(p => this.vert(p, n, k, f, o)); this.I.push(i[0], i[1], i[2], i[0], i[2], i[3]); }
  tri(a, b, c, cl, o = {}, f = 1) { const n = V().subVectors(b, a).cross(V().subVectors(c, a)).normalize(), k = col(cl), i = [a, b, c].map(p => this.vert(p, n, k, f, o)); this.I.push(...i); }
  // x, z centre; y underside
  box(w, h, d, x, y, z, cl, o = {}) { const f = 1 + (o.j ? this.r(-o.j, o.j) : 0), X = w / 2, Z = d / 2, a = V(x - X, y, z + Z), b = V(x + X, y, z + Z), c = V(x + X, y + h, z + Z), e = V(x - X, y + h, z + Z), a2 = V(x - X, y, z - Z), b2 = V(x + X, y, z - Z), c2 = V(x + X, y + h, z - Z), e2 = V(x - X, y + h, z - Z); this.quad(a, b, c, e, cl, o, f); this.quad(b, b2, c2, c, cl, o, f); this.quad(a2, a, e, e2, cl, o, f); this.quad(e, c, c2, e2, cl, o, f); if (y > .02 || o.under) this.quad(a2, b2, b, a, cl, o, f); if (o.back) this.quad(b2, a2, e2, c2, cl, o, f); return this; }
  geo(g, x, y, z, cl, o = {}) { const G = g.index ? g : g, p = G.attributes.position, n = G.attributes.normal, k = col(cl), m = new T.Matrix4().compose(V(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(...(o.rot || [0, 0, 0]))), V(...(o.sc || [1, 1, 1]))), nm = new T.Matrix3().getNormalMatrix(m), b = this.v, f = 1 + (o.j ? this.r(-o.j, o.j) : 0); for (let i = 0; i < p.count; i++) this.vert(V().fromBufferAttribute(p, i).applyMatrix4(m), V().fromBufferAttribute(n, i).applyMatrix3(nm).normalize(), k, o.shade ? f * o.shade(p.getX(i), p.getY(i), p.getZ(i)) : f, o); if (G.index) for (const i of G.index.array) this.I.push(b + i); else for (let i = 0; i < p.count; i++) this.I.push(b + i); return this; }
  cyl(r1, r2, h, x, y, z, cl, o = {}) { const g = new T.CylinderGeometry(r1, r2, h, o.seg || 10, 1, !!o.open); g.translate(0, h / 2, 0); return this.geo(g, x, y, z, cl, o); }
  ball(r, x, y, z, cl, o = {}) { return this.geo(new T.SphereGeometry(r, o.seg || 14, o.seg2 || 10), x, y, z, cl, o); }
  tube(pts, r, cl, o = {}) { const c = new T.CatmullRomCurve3(pts.map(p => V(...p))), n = o.n || 12, g = new T.TubeGeometry(c, n, r, o.seg || 5, false); if (o.taper) { const p = g.attributes.position, S = (o.seg || 5) + 1, q = V(); for (let i = 0; i <= n; i++) { const cc = c.getPointAt(i / n), k = 1 - o.taper * i / n; for (let j = 0; j < S; j++) { const a = i * S + j; q.fromBufferAttribute(p, a).sub(cc).multiplyScalar(k).add(cc); p.setXYZ(a, q.x, q.y, q.z); } } } return this.geo(g, 0, 0, 0, cl, o); }
  mesh(mat) { const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(this.P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(this.N, 3)); g.setAttribute('color', new T.Float32BufferAttribute(this.C, 3)); g.setAttribute('aux', new T.Float32BufferAttribute(this.A, 3)); g.setIndex(this.I); const m = new T.Mesh(g, mat); m.castShadow = m.receiveShadow = true; this.P = this.N = this.C = this.A = this.I = null; return m; }
}
export { T, V };

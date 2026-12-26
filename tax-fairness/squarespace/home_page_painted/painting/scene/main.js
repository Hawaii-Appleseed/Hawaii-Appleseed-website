// Views of the round-one street, used as references for the paintings. #hash = JSON {w,h,view,show,pass,...}
//   show: hills | front | all      pass: color | id (front: red leaves in clumps, magenta single long leaves, green lawn, blue everything built, half blue what needs the finest brush (signs, flags, carts); hills: red near, green middle, blue far)
import { Town, T } from './town.js'; import { Kit } from '../c/kit.js'; import * as P from '../c/parts.js'; import * as G from '../c/land.js'; import * as F from '../c/folk.js'; import * as C from '../c/civic.js'; import { houses, yard } from './row.js';
const q = JSON.parse(decodeURIComponent(location.hash.slice(1))), stage = document.querySelector('#stage'); stage.style.cssText = `position:relative;width:${q.w}px;height:${q.h}px`;
const town = new Town(stage, {}); town.cap = 4; const front = q.show !== 'hills', back = q.show !== 'front';
const ghosts = [], unseen = new T.MeshBasicMaterial({ colorWrite: false, depthWrite: false }), ghost = g => { const m = g.mesh(unseen); town.scene.add(m); ghosts.push(m); };
const add = (f, seed = 11) => { if (!front) return; const k = new Kit(seed); f(k); if (k.ghost) ghost(k.ghost); return town.add(k); };
// far ridge fluted and steep like the Koʻolau, two lower ones in front of it
const hills = (o = {}) => { if (!back) return; const s = o.seed || 0; town.hill(G.pali(-62, 5.6, 6.5, '#ffffff', '#5a5a5a', 3.1 + s, { dx: .8, tex: .42, fold: 1.1 })); town.hill(G.pali(-108, 9, 13, '#ffffff', '#4a4a4a', 8.4 + s, { depth: 36, dx: 1, tex: .26, fold: 1.7 })); town.hill(G.pali(-175, 20, 36, '#ffffff', '#3c3c3c', 5.7 + s, { depth: 62, dx: 1.2, fold: 2.5, tex: .15 })); };
// trees: [model, x, z, height, turn] from the job. They are painted afterwards (flora.py); here they only cast a broken shadow
const shade = (k, [, x, z, h, , o = {}]) => { const R = h * .42 * (o.wide || 1); k.cyl(h * .02, h * .03, h * .5, x, 0, z, '#777'); for (let i = 0; i < 520; i++) { const a = k.r(0, 6.283), v = k.r(-1, 1), q = Math.cbrt(k.r(.15, 1)), s = Math.sqrt(1 - v * v) * q, e = h * .032; k.box(e * 2, e * .3, e * 2, x + Math.cos(a) * s * R, h * .66 + v * q * h * .30, z + Math.sin(a) * s * R, '#777'); } };
// a building at the far end of the street, drawn as if one stood nearly in front of it: what is closer moves over, so an overhang sits square on its wall
const lean = (k, s, z0) => { for (const g of [k, k.ghost]) if (g) for (let i = 0; i < g.P.length; i += 3) g.P[i] += s * (g.P[i + 2] - z0); for (const b of P.PLANTS) { const d = s * (b.z - z0); b.x0 += d; b.x1 += d; } };
const V = {
  homes() { hills(); add(k => G.ground(k, [[-14.9, 1.6, 8], [.45, 1.6, 8], [14.9, 1.6, 8]])); add(q.solo ? k => P.house(k, { w: 8.2, wall: '#f6d88f', roof: '#3f8f86', form: 'gable', dc: '#2f6fb5', side: 1 }) : houses);
    add(k => yard(k, q), 23); },
  clinic(x = 0) { if (q.small) return void add(k => { k.at(x, 0, 0, k => C.clinicSmall(k)); lean(k, q.small.lean || 0, 3.4); }); add(k => k.at(x, 0, 0, k => { C.clinic(k); k.at(0, .2, 0, k => F.ambulance(k, -9.6, 7.2)); })); },
  walkup(x = 0) { add(k => { k.at(x, 0, 0, k => C.walkup(k, q.homes || 4), 0, q.ws || 1); lean(k, q.wl || 0, 3.6); }); },
  school(x = 0, bus = -3) { add(k => k.at(x, 0, 0, k => { k.at(0, 0, 0, k => C.school(k, q.bays || 4, q.sign || {}), 0, q.ss || 1); k.at(bus, 0, 8.6, k => F.bus(k, 0, 0), 0, q.bs || 1); if (q.cross != null) for (let i = 0; i < 6; i++) k.box(3.4, .012, 1.12, q.cross, .016, 13.95 + i * 2.18, '#f1efe8'); })); },
  grocery(x = 0) { add(k => k.at(x, 0, -1, k => C.grocery(k, q.store || {}), 0, q.gs ?? 1)); },
  street() { hills({ seed: 4 }); add(k => G.ground(k, [...(q.small ? [] : [[-32, 8, 3]]), [12, 9, 4], [25, 17, 5]])); V.clinic(q.cx ?? -28.5); V.walkup(q.wx ?? -9.0); V.school(q.sx ?? 18.4, q.bus ?? -9.2); V.grocery(q.gx ?? 22.0); if (!q.small) add(k => P.hedge(k, -21, -16.4, 9.6, .8, 0, '#e79c90'), 23); },
  one() { hills({ seed: { clinic: 1, walkup: 4, school: 7, grocery: 11 }[q.b] }); add(k => G.ground(k, [])); V[q.b](0, q.bus); },
};
town.disc.visible = false; V[q.view](); if (front && q.trees) { const g = new Kit(41); for (const t of q.trees) shade(g, t); if (q.trees.length) ghost(g); } town.size(); town.hour(q.t ?? 2); town.look({ x: q.x || 0, y: q.y ?? 5.4, d: q.d || 70, hz: q.hz ?? .8, up: q.up ?? 1 });
if (q.pass === 'id') { // flat marks, moved by the same breeze as the painted parts so they line up
  const c = s => { const k = new T.Color(s); return `vec3(${k.r.toFixed(5)},${k.g.toFixed(5)},${k.b.toFixed(5)})`; };
  town.scene.traverse(o => { if (o.isPoints || o === town.disc || ghosts.includes(o)) o.visible = false; }); town.scene.fog = null;
  town.scene.overrideMaterial = new T.ShaderMaterial({ side: T.DoubleSide, vertexShader: 'attribute vec3 aux; attribute vec3 color; varying vec3 vA, vC; void main(){ vA = aux; vC = color; vec3 p = position; p.x += aux.z * (sin(position.x * .5 + position.y * .35) + .4 * sin(position.x * 1.7)) * .09; p.y += aux.z * sin(position.x * .8) * .05; gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.); }',
    fragmentShader: `varying vec3 vA, vC; void main(){ vec3 o = vec3(0., 0., 1.); if (vA.x > 4.5) o = vA.y > .35 ? vec3(1., 0., 0.) : vA.y > .2 ? vec3(0., 1., 0.) : vec3(0., 0., 1.); else { bool leaf = (vA.x > 3.5 && vA.x < 4.5) || (vA.x < .5 && (abs(vA.z - .25) < .012 || (vA.z > .001 && vC.g > vC.r * 1.25 && vC.g > vC.b * 1.25))); if (leaf) o = vec3(1., 0., vA.x > 3.5 ? 0. : 1.); else if (distance(vC, ${c('#8cc06f')}) < .05 || distance(vC, ${c('#86b96c')}) < .05) o = vec3(0., 1., 0.); else if (vA.x < .5 && vA.y > .8) o = vec3(0., 0., .5); } gl_FragColor = vec4(o, 1.); }` }); }
if (q.pass === 'far') { // how far away each point is, in 1/16000 of 400 m: red coarse, green fine
  town.scene.traverse(o => { if (o.isPoints || o === town.disc || ghosts.includes(o)) o.visible = false; }); town.scene.fog = null;
  town.scene.overrideMaterial = new T.ShaderMaterial({ side: T.DoubleSide, vertexShader: 'varying float d; void main(){ vec4 p = modelViewMatrix * vec4(position, 1.); d = -p.z; gl_Position = projectionMatrix * p; }', fragmentShader: 'varying float d; void main(){ float v = clamp(d / 400., 0., .999) * 125., i = floor(v); gl_FragColor = vec4(i * 2. / 255., (v - i) * 250. / 255., 0., 1.); }' }); }
window.shot = () => { town.fresh = true; town.render(0); return town.canvas.toDataURL('image/png'); }; window.plants = P.PLANTS; window.info = () => ({ w: town.w, h: town.h, ppm: +town.ppm(0).toFixed(2) }); window.ok = 1;

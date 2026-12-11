// Technical figures in three.js, in centimetres. Runs only in the headless browser started by
// render.mjs: visitors receive the rendered images, never this file or the library.
import * as T from '/three/three.module.js';

const C = { ink: 0x071a31, navy: 0x0a294b, green: 0x2d6f2d, lime: 0xced62a, concrete: 0xc9ced3, concreteDark: 0xa9b1b8, eps: 0xfbfcfd, steel: 0x8fa0b0, form: 0x9fb4c6 };
const mat = (color, o = {}) => new T.MeshStandardMaterial({ color, roughness: 0.75, metalness: 0, ...o });
const V = (...a) => new T.Vector3(...a);

class Scene {
  constructor(root, edge, edgeOpacity) { Object.assign(this, { root, edge, edgeOpacity }); }
  mesh(geo, m, edges = false) {
    const o = new T.Mesh(geo, m); o.castShadow = !m.transparent; o.receiveShadow = true; this.root.add(o);
    if (edges) o.add(new T.LineSegments(new T.EdgesGeometry(geo, 30), new T.LineBasicMaterial({ color: this.edge, transparent: true, opacity: this.edgeOpacity })));
    return o;
  }
  box(x0, x1, y0, y1, z0, z1, m, edges = true) {
    const g = new T.BoxGeometry(x1 - x0, y1 - y0, z1 - z0); g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
    return this.mesh(g, m, edges);
  }
  // Profile in (z, y), extruded along x.
  extrude(pts, x0, x1, m) {
    const g = new T.ExtrudeGeometry(new T.Shape(pts.map(([z, y]) => new T.Vector2(-z, y))), { depth: x1 - x0, bevelEnabled: false });
    g.rotateY(Math.PI / 2); g.translate(x0, 0, 0); return this.mesh(g, m, true);
  }
  bar(a, b, d, m) {
    a = V(...a); b = V(...b); const dir = b.clone().sub(a), L = dir.length();
    const g = new T.CylinderGeometry(d / 2, d / 2, L, 16); const o = this.mesh(g, m);
    o.position.copy(a).addScaledVector(dir, 0.5); o.quaternion.setFromUnitVectors(V(0, 1, 0), dir.divideScalar(L)); return o;
  }
  path(pts, d, m, closed = false) {
    const p = new T.CurvePath(); const q = pts.map((v) => V(...v));
    for (let i = 0; i < q.length - (closed ? 0 : 1); i++) p.add(new T.LineCurve3(q[i], q[(i + 1) % q.length]));
    const curve = { getPointAt: (t) => p.getPointAt(Math.min(t, 1)) };
    const c = new T.CatmullRomCurve3(Array.from({ length: 121 }, (_, i) => curve.getPointAt(i / 121)), closed, 'catmullrom', 0.5);
    return this.mesh(new T.TubeGeometry(c, 160, d / 2, 10, closed), m);
  }
}

// Lattice-joist slab (laje treliçada), cut back in steps along x.
function slab(s) {
  const L = 250, pitch = 50, joists = 4, capEnd = 92, meshEnd = 142, epsEnd = 190;
  const conc = mat(C.concrete), base = mat(C.concreteDark), eps = mat(C.eps, { roughness: 0.95 }), lime = mat(C.lime, { roughness: 0.5 }), green = mat(C.green, { roughness: 0.5 });
  const z = (i) => (i - (joists - 1) / 2) * pitch;
  for (let i = 0; i < joists; i++) {
    const c = z(i);
    s.box(0, L, 0, 3, c - 6.5, c + 6.5, base);
    // TR12 truss: two bottom bars, one top bar, 20 cm diagonals.
    for (const k of [-3.2, 3.2]) s.bar([-4, 1.9, c + k], [L + 7, 1.9, c + k], 1.3, green);
    s.bar([-4, 13, c], [L + 4, 13, c], 1.3, green);
    for (let x = 0; x < L; x += 20) for (const k of [-3.2, 3.2]) { s.bar([x, 2, c + k], [x + 10, 13, c], 0.8, green); s.bar([x + 10, 13, c], [x + 20, 2, c + k], 0.8, green); }
    s.box(0, capEnd, 3, 15, c - 5, c + 5, conc, false);
  }
  for (let i = 0; i < joists - 1; i++) {
    const m = (z(i) + z(i + 1)) / 2, n = 4, w = epsEnd / n;
    for (let j = 0; j < n; j++) s.extrude([[m - 20, 3], [m + 20, 3], [m + 20, 11], [m + 17, 15], [m - 17, 15], [m - 20, 11]], j * w + 0.3, (j + 1) * w - 0.3, eps);
  }
  const z0 = z(0) - 6.5, z1 = z(joists - 1) + 6.5;
  s.box(0, capEnd, 15.02, 19, z0, z1, conc);
  for (let a = z0 + 5; a < z1; a += 15) s.bar([capEnd - 2, 17, a], [meshEnd, 17, a], 0.9, lime);
  for (let x = capEnd + 8; x < meshEnd; x += 15) s.bar([x, 17.8, z0 + 1], [x, 17.8, z1 - 1], 0.9, lime);
  return { target: [130, 0, 8], from: [0.74, 0.47, 1], span: 302, up: 0 };
}

// Beam-column joint: concrete on the left, the same reinforcement exposed on the right.
function beam(s) {
  const b = 20, h = 45, L = 205, cut = 62, cover = 3, hb = b / 2;
  const conc = mat(C.concrete), lime = mat(C.lime, { roughness: 0.45 }), steel = mat(C.steel, { roughness: 0.4, metalness: 0.35 });
  const ghost = mat(C.form, { transparent: true, opacity: 0.13, depthWrite: false });
  s.box(-34, 0, -62, h, -hb, hb, conc); // column 20 x 34
  s.box(0.02, cut, 0, h, -hb, hb, conc);
  const g = s.box(cut + 0.1, L, 0, h, -hb, hb, ghost); g.castShadow = g.receiveShadow = false;
  const zi = hb - cover - 1.1, y0 = cover + 1.1, y1 = h - cover - 1.1;
  for (const k of [-zi, 0, zi]) s.bar([cut - 1, y0, k], [L + 10, y0, k], 1.9, lime); // bottom
  for (const k of [-zi, zi]) s.bar([cut - 1, y1, k], [L + 10, y1, k], 1.5, lime);   // top
  s.bar([cut - 1, y1, 0], [cut + 58, y1, 0], 1.9, lime);                              // support reinforcement
  // Stirrups: closer near the support.
  const r = 1.2, e = zi + 1.2, ys = y0 - 1.2, yt = y1 + 1.2;
  const xs = []; for (let x = cut + 5; x < cut + 45; x += 8) xs.push(x); for (let x = cut + 47; x < L - 2; x += 15) xs.push(x);
  for (const x of xs) {
    s.path([[x, ys + r, -e], [x, ys, -e + r], [x, ys, e - r], [x, ys + r, e], [x, yt - r, e], [x, yt, e - r], [x, yt, -e + r], [x, yt - r, -e]], 0.9, steel, true);
    s.bar([x, yt - 0.6, -e + 0.6], [x + 0.9, yt - 6.5, -e + 5], 0.8, steel); s.bar([x + 0.9, yt - 0.6, -e + 1.4], [x + 1.6, yt - 5.2, -e + 6.4], 0.8, steel); // hooks
  }
  for (const x of [-30, -17, -4]) for (const k of [-zi, zi]) s.bar([x, h - 1, k], [x, h + 26, k], 1.7, lime); // column starters
  for (const y of [h + 7, h + 19]) s.path([[-31.5, y, -e], [-2.5, y, -e], [-2.5, y, e], [-31.5, y, e]], 0.9, steel, true);
  return { target: [88, 9, 0], from: [0.62, 0.36, 1], span: 262, up: 0 };
}

const defs = { 'laje-trelicada': { build: slab, ratio: 2.8, bg: '#f7f9f8', edge: 0x071a31, edgeOpacity: 0.38, floor: -0.05, shade: 0.2 }, 'viga-armada': { build: beam, ratio: 2.1, bg: '#081b2e', edge: 0xdfeaf3, edgeOpacity: 0.5, floor: -62, shade: 0.34 } };
window.names = Object.keys(defs);
window.background = (name) => defs[name].bg;

window.draw = (name, width) => {
  const d = defs[name], height = Math.round(width / d.ratio);
  const R = new T.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
  R.setPixelRatio(1); R.setSize(width, height, false); R.setClearColor(0, 0); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap; R.toneMapping = T.NeutralToneMapping;
  const world = new T.Scene(), s = new Scene(world, d.edge, d.edgeOpacity), v = d.build(s);
  world.add(new T.HemisphereLight(0xffffff, 0xaab6c2, 1.5));
  const t = V(...v.target), sun = new T.DirectionalLight(0xffffff, 2.3); sun.position.copy(t).add(V(90, 260, 150)); sun.target.position.copy(t); sun.castShadow = true;
  Object.assign(sun.shadow.camera, { left: -230, right: 230, top: 230, bottom: -230, near: 1, far: 700 }); sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.25; sun.shadow.radius = 4; world.add(sun, sun.target);
  const fill = new T.DirectionalLight(0xdfeaff, 0.7); fill.position.copy(t).add(V(220, 60, 60)); world.add(fill);
  const floor = new T.Mesh(new T.PlaneGeometry(3000, 3000), new T.ShadowMaterial({ opacity: d.shade })); floor.rotation.x = -Math.PI / 2; floor.position.y = d.floor; floor.receiveShadow = true; world.add(floor);
  const cam = new T.PerspectiveCamera(20, d.ratio, 10, 5000); const dir = V(...v.from).normalize();
  cam.position.copy(t).addScaledVector(dir, v.span / 2 / Math.tan((20 * Math.PI) / 360) / d.ratio * 1.12); cam.lookAt(t);
  R.render(world, cam); const url = R.domElement.toDataURL('image/png'); R.dispose(); R.forceContextLoss(); return url.split(',')[1];
};
window.ready = true;

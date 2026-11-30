// The crane as a three.js object, built from crane.json (written by tools/build.py from crane/design.py, the one place
// every dimension lives). Frame axes there: x along the beam, y along the feet, z up. Here y is up: (x, y, z) -> (x, z, -y).
import * as THREE from "three";
import { ink, makeMaterials } from "./look.js";

const E = { x: new THREE.Vector3(1, 0, 0), y: new THREE.Vector3(0, 0, -1), z: new THREE.Vector3(0, 1, 0) };
const at = ([x, y, z]) => new THREE.Vector3(x, z, -y);
const AXES = ["x", "y", "z"];
const crossAxis = (a, b) => AXES.find((c) => c !== a && c !== b);

function crossSign(a, b) {
  // sign of e_a x e_b along the remaining axis (right-handed x, y, z)
  const i = AXES.indexOf(a), j = AXES.indexOf(b);
  return (j - i + 3) % 3 === 1 ? 1 : -1;
}

export function craneMaterials() {
  const m = makeMaterials();
  const std = (color, roughness, metalness, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness, metalness, ...extra });
  return {
    alu: std(0x232428, 0.42, 0.9),                      // black-anodised extrusion
    plate: std(0x8c8883, 0.34, 1.0),                    // bead-blasted aluminium plate: the joints read as one family
    steel: m.steel,
    steel_dark: std(0x2b2c30, 0.38, 0.85),
    printed: std(0xe6dfd1, 0.62, 0.0),                  // every printed part is ivory
    wheel: std(0xd9d1c1, 0.5, 0.0),                     // urethane skate wheels
    wheel_dark: std(0x121315, 0.72, 0.0),
    caster: std(0x3a3b3f, 0.45, 0.7),
    hole: new THREE.MeshBasicMaterial({ color: 0x050505 }),
    hoist: std(0x1c1d20, 0.5, 0.6),
    chain: std(0xa4a7ab, 0.32, 1.0),
  };
}

/** The outline of a 40-series T-slot section, w x h (metres), cells of 40 mm, an 8 mm slot in every cell face. */
function slotSection(w, h) {
  const mm = 0.001, open = 8.2 * mm / 2, lip = 2.2 * mm, cav = 8 * mm, depth = 6.2 * mm, r = 1.2 * mm;
  const pts = [];
  // walk the outline counter-clockwise, one face at a time; on each face, a notch at every cell centre
  const faces = [
    { from: [-w / 2, -h / 2], dir: [1, 0], n: [0, 1], len: w },
    { from: [w / 2, -h / 2], dir: [0, 1], n: [-1, 0], len: h },
    { from: [w / 2, h / 2], dir: [-1, 0], n: [0, -1], len: w },
    { from: [-w / 2, h / 2], dir: [0, -1], n: [1, 0], len: h },
  ];
  const P = (f, s, d) => [f.from[0] + f.dir[0] * s + f.n[0] * d, f.from[1] + f.dir[1] * s + f.n[1] * d];
  for (const f of faces) {
    pts.push(P(f, r, 0));
    const cells = Math.round(f.len / 0.04);
    for (let c = 0; c < cells; c++) {
      const m = (c + 0.5) * 0.04;
      pts.push(P(f, m - open, 0), P(f, m - open, lip), P(f, m - cav, lip), P(f, m - cav, lip + 2.6 * mm), P(f, m - 3.2 * mm, depth),
        P(f, m + 3.2 * mm, depth), P(f, m + cav, lip + 2.6 * mm), P(f, m + cav, lip), P(f, m + open, lip), P(f, m + open, 0));
    }
    pts.push(P(f, f.len - r, 0), P(f, f.len, r));
  }
  const shape = new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y)));
  const nu = Math.round(w / 0.04), nv = Math.round(h / 0.04);
  for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) {
    const hole = new THREE.Path();
    hole.absarc(-w / 2 + (i + 0.5) * 0.04, -h / 2 + (j + 0.5) * 0.04, 3.4 * mm, 0, Math.PI * 2, true);
    shape.holes.push(hole);
  }
  return shape;
}

const sectionCache = new Map();
function sectionFor(w, h) {
  const k = `${w}x${h}`;
  if (!sectionCache.has(k)) sectionCache.set(k, slotSection(w, h));
  return sectionCache.get(k);
}

function profileMesh(p, mats) {
  const [w, h] = p.section;
  const g = new THREE.ExtrudeGeometry(sectionFor(w, h), { depth: p.length, bevelEnabled: false, curveSegments: 6 });
  const v = crossAxis(p.axis, p.u);
  const vSign = crossSign(p.axis, p.u);   // v = axis x u keeps the basis right-handed
  const basis = new THREE.Matrix4().makeBasis(E[p.u].clone(), E[v].clone().multiplyScalar(vSign), E[p.axis].clone());
  basis.setPosition(at(p.start));
  const mesh = new THREE.Mesh(g, mats.alu);
  mesh.applyMatrix4(basis);
  const group = new THREE.Group();
  group.add(mesh);
  for (const end of p.caps) {   // printed end caps
    const cap = new THREE.Mesh(new THREE.BoxGeometry(w + 0.001, h + 0.001, 0.004), mats.printed);
    cap.applyMatrix4(basis);
    cap.position.add(E[p.axis].clone().multiplyScalar(end === "start" ? -0.002 : p.length + 0.002));
    group.add(cap);
  }
  return group;
}

function plateMesh(p, mats) {
  const [a, b] = AXES.filter((c) => c !== p.normal);
  const shape = new THREE.Shape(p.points.map(([u, v]) => new THREE.Vector2(u, v)));
  const g = new THREE.ExtrudeGeometry(shape, { depth: p.t, bevelEnabled: false });
  const sign = crossSign(a, b);   // e_a x e_b = sign * e_normal
  const basis = new THREE.Matrix4().makeBasis(E[a].clone(), E[b].clone(), E[p.normal].clone().multiplyScalar(sign));
  const origin = { x: 0, y: 0, z: 0 };
  origin[p.normal] = sign > 0 ? p.at - p.t / 2 : p.at + p.t / 2;
  basis.setPosition(at([origin.x, origin.y, origin.z]));
  const mesh = new THREE.Mesh(g, mats[p.material] ?? mats.plate);
  mesh.applyMatrix4(basis);
  return mesh;
}

function cylMesh(p, mats) {
  const g = new THREE.CylinderGeometry(p.r, p.r, p.length, p.r > 0.02 ? 40 : 18);
  const mesh = new THREE.Mesh(g, mats[p.material] ?? mats.steel);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), E[p.axis]);
  mesh.position.copy(at(p.center));
  return mesh;
}

function boxMesh(p, mats) {
  const [sx, sy, sz] = p.size;
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(sx, sz, sy), mats[p.material] ?? mats.steel);
  mesh.position.copy(at(p.center));
  return mesh;
}

function numberTexture(text) {
  const c = Object.assign(document.createElement("canvas"), { width: 128, height: 128 });
  const x = c.getContext("2d");
  x.fillStyle = "#e6dfd1";
  x.font = "600 88px Satoshi, system-ui, sans-serif";
  x.textAlign = "center";
  x.textBaseline = "middle";
  x.fillText(text, 64, 70);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

export class Crane extends THREE.Group {
  constructor(model) {
    super();
    this.model = model;
    this.mats = craneMaterials();
    this.base = new THREE.Group();
    this.upper = new THREE.Group();
    this.trolley = new THREE.Group();
    this.upper.add(this.trolley);
    this.add(this.base, this.upper);
    this.byFt = [];        // parts shown only at some settings
    this.holes = [];
    const build = { profile: profileMesh, plate: plateMesh, cyl: cylMesh, box: boxMesh };
    for (const p of model.parts) {
      const mesh = build[p.kind](p, this.mats);
      ({ base: this.base, upper: this.upper, trolley: this.trolley })[p.group].add(mesh);
      if (p.hide_ft) this.byFt.push({ mesh, hide: p.hide_ft });
      if (p.name === "pin hole") this.holes.push({ mesh, ft: p.ft });
    }
    // the height numbers on each mast's front face: the one beside the pin is the setting
    for (const s of [-1, 1]) {
      const mast = model.parts.find((p) => p.name === (s < 0 ? "mast left" : "mast right"));
      for (const m of model.marks) {
        const plane = new THREE.Mesh(new THREE.PlaneGeometry(0.03, 0.03),
          new THREE.MeshBasicMaterial({ map: numberTexture(String(m.ft)), transparent: true, toneMapped: false }));
        plane.position.copy(at([mast.start[0], mast.section[1] / 2 + 0.0006, m.z]));
        plane.rotation.y = Math.PI;   // faces the front (frame +y)
        this.upper.add(plane);
      }
    }
    this.hoist = this.makeHoist();
    this.trolley.add(this.hoist.group);
    this.setHeight(model.settings.at(-1).ft);
  }

  makeHoist() {
    const m = this.mats, g = new THREE.Group();
    const hookZ = this.model.parts.find((p) => p.name === "hook bar").center[2];
    const top = new THREE.Mesh(new THREE.TorusGeometry(0.018, 0.005, 10, 24), m.steel);
    top.position.set(0, hookZ - 0.012, 0);
    const body = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.17, 0.12), m.hoist);
    body.position.set(0, hookZ - 0.12, 0);
    const wheel = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, 0.02, 40), m.hoist);
    wheel.rotation.z = Math.PI / 2;
    wheel.position.set(0.085, hookZ - 0.11, 0);
    const chain = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 1, 8), m.chain);
    const hook = new THREE.Mesh(new THREE.TorusGeometry(0.02, 0.006, 10, 24, Math.PI * 1.5), m.steel);
    const handChain = new THREE.Group();
    for (const dz of [-0.05, 0.05]) {
      const c = new THREE.Mesh(new THREE.CylinderGeometry(0.0025, 0.0025, 1, 6), m.chain);
      c.position.set(0.096, 0, dz);
      handChain.add(c);
    }
    g.add(top, body, wheel, chain, hook, handChain);
    return { group: g, chain, hook, handChain, bodyBottom: hookZ - 0.205, hookZ };
  }

  /** Lay the hoist's chains: the load chain down to `eyeY` (frame height of the robot's lift eye, or null when there is no
   *  robot on the hook), the hand chain down to about a metre off the floor. */
  layChains(eyeY) {
    const h = this.hoist, H = this.H;
    const bottom = H + h.bodyBottom;
    const lowest = H + this.model.settings[0].hook - this.model.settings[0].H - this.model.hoist.headroom;
    const end = eyeY ?? Math.max(bottom - 0.25, lowest);
    const len = Math.max(bottom - end, 0.01);
    h.chain.scale.y = len;
    h.chain.position.set(0, h.bodyBottom - len / 2, 0);
    h.hook.position.set(0, h.bodyBottom - len - 0.01, 0);
    h.hook.rotation.set(0, 0, Math.PI / 4);
    const hand = Math.max(bottom + 0.03 - 1.0, 0.2);
    for (const c of h.handChain.children) { c.scale.y = hand; c.position.y = h.hookZ - 0.11 - hand / 2; }
  }

  setHeight(ft) {
    const s = this.model.settings.find((x) => x.ft === ft);
    this.setting = s;
    this.H = s.H;
    this.upper.position.y = s.H;
    for (const { mesh, hide } of this.byFt) mesh.visible = !hide.includes(ft);
    for (const { mesh, ft: f } of this.holes) mesh.visible = f !== ft;   // the hole in use has the pin in it
  }

  setTrolley(x) {
    const t = this.model.trolley_travel;
    this.trolleyX = Math.max(-t, Math.min(t, x));
    this.trolley.position.x = this.trolleyX;
  }
}

export const palette = ink;

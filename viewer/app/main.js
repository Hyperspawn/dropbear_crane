// The crane viewer: the frame at each height setting with Dropbear on the hook. In a Quest browser, "Enter passthrough"
// puts it on your floor at full size, so you can see whether it fits your room before buying anything.
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { createStage } from "./stage.js";
import { DropbearModel } from "./robot.js";
import { Crane } from "./crane.js";

const el = (id) => document.getElementById(id);
const stage = createStage(el("view"));
const { renderer, scene } = stage;
const camera = new THREE.PerspectiveCamera(30, innerWidth / innerHeight, 0.05, 60);
camera.position.set(4.1, 2.15, -6.4);
const orbit = new OrbitControls(camera, renderer.domElement);
orbit.target.set(0.55, 1.3, 0);
orbit.enableDamping = true;
orbit.maxPolarAngle = Math.PI * 0.495;
orbit.minDistance = 1.0;
orbit.maxDistance = 14;

const model = await fetch("crane.json").then((r) => r.json());
const world = new THREE.Group();
scene.add(world);
const crane = new Crane(model);
world.add(crane);

// ------------------------------------------------------------------- Dropbear, standing pose, with a lift yoke over its head
const stand = await fetch("models/stand.json").then((r) => r.json());
const robot = await new DropbearModel().load("models/");
stand.names.forEach((name, i) => robot.setPose(name, new THREE.Vector3().fromArray(stand.p[i]),
  new THREE.Quaternion(stand.q[i][1], stand.q[i][2], stand.q[i][3], stand.q[i][0])));
const armY = (prefix) => { const ys = stand.names.flatMap((n, i) => (n.startsWith(prefix) ? [stand.p[i][1]] : [])); return ys.reduce((s, y) => s + y, 0) / ys.length; };
robot.centre(0.5 * (armY("LH_") + armY("RH_")));
robot.freeze(new Set());
const holder = new THREE.Group();
holder.add(robot);
world.add(holder);
const box = new THREE.Box3().setFromObject(robot);
const robotTop = box.max.y;
const cx = (box.min.x + box.max.x) / 2, cz = (box.min.z + box.max.z) / 2;
robot.position.set(-cx, 0, -cz);   // the hook's line through the robot's middle

const yoke = new THREE.Group();   // indicative: a halo from the shoulder frame up over the head, the eye on top
{
  const m = crane.mats, eyeY = robotTop + model.yoke_above_head;
  for (const s of [-1, 1]) {
    const bar = new THREE.Mesh(new THREE.BoxGeometry(0.02, eyeY - 1.5, 0.02), m.plate);
    bar.position.set(s * 0.17, (eyeY + 1.5) / 2 - 0.012, 0.045);
    yoke.add(bar);
  }
  const topBar = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.02, 0.02), m.plate);
  topBar.position.set(0, eyeY - 0.012, 0.045);
  const eye = new THREE.Mesh(new THREE.TorusGeometry(0.016, 0.0045, 10, 28), m.steel);
  eye.position.set(0, eyeY + 0.012, 0.045);
  yoke.add(topBar, eye);
  holder.add(yoke);
}
const ROBOT_H = robotTop;

// ------------------------------------------------------------------- state
const state = { ft: 9, x: 0, lift: false, robot: true, carapace: true };

function fmt(m) { return `${m.toFixed(2)} m`; }

function update() {
  crane.setHeight(state.ft);
  crane.setTrolley(state.x);
  const s = crane.setting;
  const room = s.lowest_hook - model.yoke_above_head;          // tallest robot that hangs with its feet on the floor
  const fits = room >= ROBOT_H;
  const canLift = s.fits_robot >= ROBOT_H;
  holder.visible = state.robot;
  if (fits) {
    holder.position.set(crane.trolleyX, state.lift && canLift ? model.lift : 0, 0);
    crane.layChains(state.robot ? holder.position.y + ROBOT_H + model.yoke_above_head + 0.012 : null);
  } else {
    holder.position.set(1.95, 0, 0.35);   // beside the frame: too tall for this setting
    crane.layChains(null);
  }
  yoke.visible = fits;
  robot.showCarapace(state.carapace);

  for (const b of document.querySelectorAll("#heights button")) b.setAttribute("aria-pressed", String(Number(b.dataset.ft) === state.ft));
  el("lift").disabled = !(fits && canLift);
  el("lift").setAttribute("aria-pressed", String(state.lift && canLift && fits));
  el("robot").setAttribute("aria-pressed", String(state.robot));
  el("carapace").setAttribute("aria-pressed", String(state.carapace));

  el("state").textContent = fits
    ? (canLift ? `Dropbear lifts ${(model.lift * 100).toFixed(0)} cm clear with ${((s.fits_robot - ROBOT_H) * 100).toFixed(0)} cm to spare`
      : `Dropbear hangs with its feet down; it needs 9 ft to lift`)
    : `Too low for Dropbear (${ROBOT_H.toFixed(2)} m); robots up to ${fmt(s.fits_robot)} lift here`;
  const tip = model.checks;
  const rows = [
    ["Under the beam", `${fmt(s.H)}`],
    ["Overall height", fmt(s.top)],
    ["Lifts robots up to", `${fmt(s.fits_robot)} tall`],
    ["Rated", `${model.rating.wll_kg.toFixed(0)} kg`],
    ["Footprint", `${model.footprint.x.toFixed(2)} × ${model.footprint.y.toFixed(2)} m`],
    ["Walk-through width", fmt(model.footprint.corridor)],
    ["Frame", `${model.mass.frame.toFixed(0)} kg on four 125 mm casters`],
    ["Height pins", `${fmt(model.z_pin)}, at every setting`],
    ["Tips over", `at ${tip.tip_fall_locked[state.ft].toFixed(0)}° rope lean, caught fall`],
  ];
  el("spec").replaceChildren(...rows.flatMap(([k, v]) => {
    const dt = document.createElement("dt"); dt.textContent = k;
    const dd = document.createElement("dd"); dd.textContent = v;
    return [dt, dd];
  }));
}

for (const ft of model.settings.map((s) => s.ft)) {
  const b = document.createElement("button");
  b.dataset.ft = ft;
  b.textContent = `${ft} ft`;
  b.addEventListener("click", () => { state.ft = ft; update(); });
  el("heights").append(b);
}
const slider = el("trolley");
slider.min = String(-model.trolley_travel);
slider.max = String(model.trolley_travel);
slider.addEventListener("input", () => { state.x = Number(slider.value); update(); });
el("lift").addEventListener("click", () => { state.lift = !state.lift; update(); });
el("robot").addEventListener("click", () => { state.robot = !state.robot; update(); });
el("carapace").addEventListener("click", () => { state.carapace = !state.carapace; update(); });
update();

// ------------------------------------------------------------------- the headset: full size on your floor
const enter = el("enter");
const ar = navigator.xr && (await navigator.xr.isSessionSupported("immersive-ar").catch(() => false));
if (ar) {
  enter.disabled = false;
  enter.textContent = "See it in your room";
  enter.addEventListener("click", async () => {
    const session = await navigator.xr.requestSession("immersive-ar", { requiredFeatures: ["local-floor"] });
    world.position.set(0, 0, -2.4);
    stage.setPassthrough(true);
    session.addEventListener("end", () => { world.position.set(0, 0, 0); stage.setPassthrough(false); });
    await renderer.xr.setSession(session);
  });
} else {
  enter.remove();
}

addEventListener("resize", () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
renderer.setAnimationLoop(() => {
  orbit.update();
  renderer.render(scene, camera);
});
window.view = { THREE, crane, robot, holder, camera, orbit, state, update, renderer, scene };

import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { Car, TUNES } from './physics.js';

const $ = id => document.getElementById(id);
const PREFIX = 'SM_GolQ_';
const UNLOCK_LAPS = [0, 1, 3, 6];              // voltas acumuladas para liberar cada estagio
const PAINTS = [null, '#b3141a', '#101216', '#e8e8e4', '#27708a', '#0d5c30', '#5a2338', '#d8b21a'];
const free = new URLSearchParams(location.search).has('livre');
const save = Object.assign({ laps: 0, best: {}, stage: 0, paint: 0 }, readSave());
function readSave() { try { return JSON.parse(localStorage.getItem('streetbrasil')) || {}; } catch { return {}; } }
function persist() { try { localStorage.setItem('streetbrasil', JSON.stringify(save)); } catch { /* sem armazenamento */ } }
const unlocked = n => free || save.laps >= UNLOCK_LAPS[n];

// ---------- cena ----------
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));
renderer.setSize(innerWidth, innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.shadowMap.enabled = true;
document.body.prepend(renderer.domElement);
const scene = new THREE.Scene();
scene.background = new THREE.Color('#9fc4e8');
scene.fog = new THREE.Fog('#9fc4e8', 150, 520);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.6;
const camera = new THREE.PerspectiveCamera(58, innerWidth / innerHeight, 0.1, 900);
const sun = new THREE.DirectionalLight('#fff2d8', 2.2);
sun.castShadow = true;
sun.shadow.mapSize.set(1024, 1024);
Object.assign(sun.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12, far: 80 });
scene.add(sun, sun.target, new THREE.HemisphereLight('#cfe4ff', '#4a5a30', 0.7));
addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

// ---------- pista (plano X,Y da fisica -> mundo x,-z) ----------
const V = (x, y, h = 0) => new THREE.Vector3(x, h, -y);
const curve = new THREE.CatmullRomCurve3([[0, 0], [110, 0], [190, 15], [228, 85], [195, 140], [125, 128],
  [82, 170], [95, 240], [35, 285], [-60, 265], [-95, 195], [-60, 135], [-125, 95], [-140, 30], [-85, 0]]
  .map(([x, y]) => new THREE.Vector3(x, y, 0)), true, 'centripetal');
const N = 900, HALF = 6, WALL = 15;
const track = Array.from({ length: N }, (_, i) => {
  const p = curve.getPointAt(i / N), t = curve.getTangentAt(i / N);
  return { x: p.x, y: p.y, tx: t.x, ty: t.y, nx: -t.y, ny: t.x };
});
function nearest(x, y) {
  let best = 0, d = Infinity;
  for (let i = 0; i < N; i++) {
    const q = (track[i].x - x) ** 2 + (track[i].y - y) ** 2;
    if (q < d) { d = q; best = i; }
  }
  return { i: best, dist: Math.sqrt(d) };
}
function ribbon(inner, outer, height, color, stripes) {
  const pos = [], col = [], c = new THREE.Color();
  for (let i = 0; i < N; i++) {
    const a = track[i], b = track[(i + 1) % N];
    const p = (s, o) => [s.x + s.nx * o, height, -(s.y + s.ny * o)];
    pos.push(...p(a, inner), ...p(b, inner), ...p(b, outer), ...p(a, inner), ...p(b, outer), ...p(a, outer));
    c.set(stripes ? stripes[Math.floor(i / 3) % 2] : color);
    for (let k = 0; k < 6; k++) col.push(c.r, c.g, c.b);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95,
    side: THREE.DoubleSide, envMapIntensity: 0.2 }));
  m.receiveShadow = true;
  scene.add(m);
}
const flat = (color, rough = 1) => new THREE.MeshStandardMaterial({ color, roughness: rough, envMapIntensity: 0.2 });
const ground = new THREE.Mesh(new THREE.PlaneGeometry(1400, 1400), flat('#4f7a35'));
ground.rotation.x = -Math.PI / 2;
ground.position.y = -0.02;
ground.receiveShadow = true;
scene.add(ground);
ribbon(-HALF, HALF, 0.005, '#3b3d42');
ribbon(HALF, HALF + 0.8, 0.012, null, ['#d92b2b', '#eeeeee']);
ribbon(-HALF - 0.8, -HALF, 0.012, null, ['#d92b2b', '#eeeeee']);
ribbon(-0.07, 0.07, 0.014, null, ['#e8c53a', '#3b3d42']);
ribbon(WALL + 1, WALL + 2.2, 0.01, '#9b9b93');
ribbon(-WALL - 2.2, -WALL - 1, 0.01, '#9b9b93');
for (let k = 0; k < 24; k++) {                              // linha de largada quadriculada
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.5), flat(k % 2 ^ (k >= 12) ? '#111' : '#eee'));
  m.rotation.x = -Math.PI / 2;
  m.position.copy(V(3 + (k >= 12 ? 0.5 : 0), -5.75 + (k % 12) * 1.04, 0.02));
  scene.add(m);
}
// casas, arvores e postes, sempre fora da area de escape (sorteio com semente fixa)
let seed = 7;
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const houses = ['#e9b44c', '#d96c4f', '#6fa8b8', '#e8e1d0', '#8fb573', '#c48ab0'];
const trunk = new THREE.CylinderGeometry(0.22, 0.3, 2.4, 6), leaves = new THREE.IcosahedronGeometry(1.8, 0);
const boxGeo = new THREE.BoxGeometry(1, 1, 1);
function add(geo, mat, x, y, h, sx = 1, sy = 1, sz = 1, yaw = 0) {
  const m = new THREE.Mesh(geo, mat);
  m.position.copy(V(x, y, h));
  m.scale.set(sx, sy, sz);
  m.rotation.y = yaw;
  scene.add(m);
}
const trunkMat = flat('#6b4a2b'), leafMat = flat('#2f6b2a'), roofMat = flat('#9a4a32'), poleMat = flat('#888'),
  doorMat = flat('#4a2e22'), houseMats = houses.map(c => flat(c));
for (let n = 0, placed = 0; n < 900 && placed < 190; n++) {
  const x = -200 + rnd() * 500, y = -70 + rnd() * 420;
  const near = nearest(x, y);
  if (near.dist < WALL + 8 || near.dist > 75) continue;
  placed++;
  if (placed % 3) {
    add(trunk, trunkMat, x, y, 1.2);
    add(leaves, leafMat, x, y, 3.4, 1, 0.8 + rnd() * 0.5, 1);
  } else {
    const t = track[near.i], yaw = Math.atan2(t.ty, t.tx), w = 6 + rnd() * 4, h = 3 + rnd() * 3;
    add(boxGeo, houseMats[placed % houses.length], x, y, h / 2, w, h, 6, yaw);
    add(boxGeo, roofMat, x, y, h + 0.25, w + 0.5, 0.5, 6.5, yaw);
    const s = Math.sign((x - t.x) * t.nx + (y - t.y) * t.ny);
    add(boxGeo, doorMat, x - s * t.nx * 3.02, y - s * t.ny * 3.02, 1.1, 1.2, 2.2, 0.08, yaw);
  }
}
for (let i = 0; i < N; i += 30) {
  const t = track[i];
  add(boxGeo, poleMat, t.x + t.nx * (WALL + 3), t.y + t.ny * (WALL + 3), 3.5, 0.18, 7, 0.18);
}

// ---------- marcas de pneu ----------
const skids = [], skidGeo = new THREE.PlaneGeometry(0.55, 0.19).rotateX(-Math.PI / 2);
const skidMat = new THREE.MeshBasicMaterial({ color: '#111', transparent: true, opacity: 0.45, depthWrite: false });
let skidNext = 0;
function skid(x, y, yaw) {
  let m = skids[skidNext];
  if (!m) { m = skids[skidNext] = new THREE.Mesh(skidGeo, skidMat); scene.add(m); }
  m.position.copy(V(x, y, 0.018));
  m.rotation.y = yaw;
  skidNext = (skidNext + 1) % 500;
}

// ---------- carro ----------
const car = new Car(0);
const root = new THREE.Group(), body = new THREE.Group(), lean = new THREE.Group();
lean.add(body);
root.add(lean);
scene.add(root);
let model, data, wheels = [], paintMat, brakeMat, radius = 0.289;

async function load() {
  const [gltf, json] = await Promise.all([new GLTFLoader().loadAsync('./assets/gol.glb'),
    fetch('./assets/gol.json').then(r => r.json())]);
  data = json;
  model = gltf.scene;
  const glass = new THREE.MeshStandardMaterial({ color: '#1d2b30', transparent: true, opacity: 0.74,
    roughness: 0.05, metalness: 0.4, depthWrite: false });
  model.traverse(o => {
    if (!o.isMesh) return;
    o.castShadow = true;
    if (o.material.name === 'M_SB_Glass') o.material = glass;
    if (o.material.name === 'M_SB_Paint') paintMat = o.material;
    if (o.material.name === 'M_SB_LensRed') brakeMat = o.material;
  });
  const isWheel = /^SM_GolQ_(Rim_|Tire_|Hub|Brake(Disc|Drum)|Caliper)/;
  for (const o of [...model.children]) if (!isWheel.test(o.name)) body.add(o);
  setStage(unlocked(save.stage) ? save.stage : 0);
  buildGarage();
  place(0);
  $('msg').textContent = '';
  setMode('garage');
  renderer.setAnimationLoop(frame);
}

const part = name => model.getObjectByName(PREFIX + name) || body.getObjectByName(PREFIX + name);

function setStage(n) {
  save.stage = n;
  const cfg = data.stages[n], [style, tireSize, rimIn] = cfg.wheel;
  car.setStage(n);
  const [w, rest] = tireSize.split('_'), aspect = +rest.split('R')[0];
  radius = rimIn * 0.0254 / 2 + w * aspect / 100000;
  body.position.y = cfg.ride_height_mm / 1000;
  for (const o of body.children) {
    const short = o.name.replace(PREFIX, '');
    if (short.startsWith('Part_')) o.visible = cfg.parts.includes(short);
    if (short === 'Exhaust_Stock') o.visible = !cfg.hide.includes(short);
  }
  wheels.forEach(wh => root.remove(wh.pivot));
  wheels = [];
  for (const [tag, front, side] of [['FL', 1, 1], ['FR', 1, -1], ['RL', 0, 1], ['RR', 0, -1]]) {
    const pivot = new THREE.Group(), spin = new THREE.Group(), flip = new THREE.Group(), fixed = new THREE.Group();
    const track_ = data.spec[front ? 'track_front' : 'track_rear'] + cfg.track_extra_mm / 1000;
    pivot.position.set(data.axles[front ? 'front' : 'rear'], radius, -side * track_ / 2);
    flip.rotation.y = fixed.rotation.y = side > 0 ? 0 : Math.PI;
    for (const name of [`Rim_${style}${rimIn}`, `Tire_${tireSize}`, 'Hub', front ? 'BrakeDisc' : 'BrakeDrum']) {
      const o = part(name).clone();
      o.position.set(0, 0, 0);
      flip.add(o);
    }
    if (front) { const o = part('Caliper').clone(); o.position.set(0, 0, 0); fixed.add(o); }
    spin.add(flip);
    pivot.add(spin, fixed);
    root.add(pivot);
    wheels.push({ tag, front, side, pivot, spin });
  }
  applyPaint();
  persist();
}

function applyPaint() {
  const chosen = PAINTS[save.paint];
  if (chosen) paintMat.color.set(chosen);
  else paintMat.color.setRGB(...data.stages[save.stage].paint);
}

function buildGarage() {
  $('stages').replaceChildren(...TUNES.map((t, n) => {
    const b = document.createElement('button');
    b.textContent = unlocked(n) ? t.name : `${t.name} (${UNLOCK_LAPS[n]} volta${UNLOCK_LAPS[n] > 1 ? 's' : ''})`;
    b.disabled = !unlocked(n);
    b.className = n === save.stage ? 'on' : '';
    b.onclick = () => { setStage(n); buildGarage(); b.blur(); };
    return b;
  }));
  $('paints').replaceChildren(...PAINTS.map((c, i) => {
    const b = document.createElement('button');
    b.className = 'sw' + (i === save.paint ? ' on' : '');
    b.style.background = c || 'conic-gradient(#b3141a,#27708a,#0d5c30,#b3141a)';
    b.title = c ? 'Pintura ' + c : 'Cor do estágio';
    b.onclick = () => { save.paint = i; applyPaint(); persist(); buildGarage(); };
    return b;
  }));
  const t = TUNES[save.stage];
  const best = save.best[save.stage];
  $('stats').textContent = `Potência ${Math.round(99 * t.power)} cv · ${t.mass} kg · voltas completas: ${save.laps}`
    + (best ? ` · melhor volta: ${fmt(best)}` : '');
}

// ---------- corrida ----------
const race = { lap: 1, time: 0, started: false, prog: 0, sectors: new Set(), last: null };
let mode = 'garage', cameraMode = 0, msgTimer = 0;
const fmt = s => `${Math.floor(s / 60)}:${(s % 60).toFixed(2).padStart(5, '0')}`;
function flash(text) { $('msg').textContent = text; msgTimer = 3; }

function place(i) {
  const t = track[i];
  car.reset(t.x, t.y, Math.atan2(t.ty, t.tx));
  race.prog = i / N;
}

function setMode(next) {
  mode = next;
  const racing = next === 'race';
  for (const id of ['times', 'map', 'dash', 'touch']) $(id).classList.toggle('hide', !racing);
  $('garage').classList.toggle('hide', racing);
  if (racing) {
    place(0);
    Object.assign(race, { lap: 1, time: 0, started: false, last: null });
    race.sectors.clear();
    camPos.set(0, 0, 0);
    document.activeElement?.blur();
    flash('Acelere para largar');
  } else { place(0); buildGarage(); }
}

function updateRace(dt) {
  if (!race.started && Math.hypot(car.vx, car.vy) > 0.5) race.started = true;
  if (race.started) race.time += dt;
  const near = nearest(car.x, car.y), t = track[near.i];
  if (near.dist > WALL) {                                   // barreira: segura o carro e tira velocidade
    const k = WALL / near.dist;
    car.x = t.x + (car.x - t.x) * k;
    car.y = t.y + (car.y - t.y) * k;
    car.vx *= 1 - 2.5 * dt; car.vy *= 0.5; car.r *= 0.8;
  }
  const prog = near.i / N;
  if (near.dist <= WALL + 0.5) race.sectors.add(Math.floor(prog * 8));
  if (race.prog > 0.9 && prog < 0.1) {
    if (race.sectors.size === 8) {                          // so vale a volta completa
      const before = TUNES.filter((_, n) => unlocked(n)).length;
      save.laps++;
      race.last = race.time;
      const record = !save.best[save.stage] || race.time < save.best[save.stage];
      if (record) save.best[save.stage] = race.time;
      persist();
      const now = TUNES.filter((_, n) => unlocked(n)).length;
      flash(now > before ? `Novo estágio liberado: ${TUNES[now - 1].name}! (G: garagem)` :
        record ? `Melhor volta: ${fmt(race.time)}` : `Volta: ${fmt(race.time)}`);
      race.lap++;
    }
    race.time = 0;
    race.sectors.clear();
  }
  race.prog = prog;
  return near.dist > HALF + 0.8 ? 0.6 : 1;                  // grama tem menos aderencia
}

// ---------- entrada ----------
const keys = new Set();
addEventListener('keydown', e => {
  keys.add(e.code);
  if (e.code.startsWith('Arrow') || e.code === 'Space') e.preventDefault();
  if (e.repeat || !model) return;
  if (e.code === 'Enter' && mode === 'garage') setMode('race');
  else if (e.code === 'KeyG' || e.code === 'Escape') setMode('garage');
  else if (e.code === 'KeyC') cameraMode = (cameraMode + 1) % 3;
  else if (e.code === 'KeyR' && mode === 'race') { place(nearest(car.x, car.y).i); race.sectors.clear(); }
  else if (e.code === 'KeyM') toggleSound();
});
addEventListener('keyup', e => keys.delete(e.code));
addEventListener('blur', () => keys.clear());
for (const [id, code] of [['tl', 'ArrowLeft'], ['tr', 'ArrowRight'], ['tg', 'ArrowUp'], ['tb', 'ArrowDown'], ['th', 'Space']]) {
  const b = $(id), off = () => keys.delete(code);
  b.addEventListener('pointerdown', e => { e.preventDefault(); keys.add(code); startSound(); });
  for (const ev of ['pointerup', 'pointercancel', 'pointerleave']) b.addEventListener(ev, off);
}
$('tm').onclick = () => setMode('garage');
$('race').onclick = () => { startSound(); setMode('race'); };
const down = (...codes) => codes.some(c => keys.has(c));
const override = {};                                        // usado pelos testes automatizados
function input() {
  return { throttle: down('ArrowUp', 'KeyW') ? 1 : 0, brake: down('ArrowDown', 'KeyS') ? 1 : 0,
    steer: (down('ArrowLeft', 'KeyA') ? 1 : 0) - (down('ArrowRight', 'KeyD') ? 1 : 0),
    handbrake: down('Space'), ...override.input };
}

// ---------- som do motor (sintetizado) ----------
let audio, osc, gain, muted = false;
function startSound() {
  if (audio) { audio.resume(); return; }
  try {
    audio = new AudioContext();
    osc = audio.createOscillator();
    osc.type = 'sawtooth';
    const low = audio.createBiquadFilter();
    low.type = 'lowpass';
    low.frequency.value = 550;
    gain = audio.createGain();
    gain.gain.value = 0;
    osc.connect(low).connect(gain).connect(audio.destination);
    osc.start();
  } catch { audio = null; }
}
function toggleSound() { startSound(); muted = !muted; }
addEventListener('keydown', startSound, { once: true });

// ---------- minimapa ----------
const map = $('map').getContext('2d');
const mx = x => (x + 160) * 0.39 + 4, my = y => 152 - (y + 20) * 0.39 - 16;
function drawMap() {
  map.clearRect(0, 0, 160, 160);
  map.strokeStyle = '#ccc';
  map.lineWidth = 4;
  map.beginPath();
  track.forEach((t, i) => map[i ? 'lineTo' : 'moveTo'](mx(t.x), my(t.y)));
  map.closePath();
  map.stroke();
  map.fillStyle = '#ff3b3b';
  map.beginPath();
  map.arc(mx(car.x), my(car.y), 4, 0, 7);
  map.fill();
}

// ---------- laco principal ----------
const camPos = new THREE.Vector3(), clock = new THREE.Clock();
let acc = 0, orbit = 0.7;
function simulate(dt) {
  acc += dt;
  const i = input();
  while (acc >= 1 / 120) {
    const surface = updateRace(1 / 120);
    car.step(1 / 120, i, surface);
    acc -= 1 / 120;
  }
  return i;
}
function frame() {
  const dt = Math.min(clock.getDelta(), 0.1);
  let i = { throttle: 0, brake: 0 };
  if (mode === 'race') i = simulate(dt);

  root.position.copy(V(car.x, car.y));
  root.rotation.y = car.yaw;
  lean.rotation.x += (THREE.MathUtils.clamp(car.ay * 0.006, -0.06, 0.06) - lean.rotation.x) * Math.min(1, dt * 8);
  lean.rotation.z += (THREE.MathUtils.clamp(car.ax * 0.003, -0.03, 0.03) - lean.rotation.z) * Math.min(1, dt * 8);
  for (const w of wheels) {
    w.pivot.rotation.y = w.front ? car.steer : 0;
    const locked = !w.front && i.handbrake;
    const spinning = w.front && car.wheelSpin > 0 ? 1 + car.wheelSpin : 1;
    if (!locked) w.spin.rotation.z -= car.vx * spinning / radius * dt;
  }
  const braking = i.brake > 0 && car.gear > 0;
  brakeMat.emissive.set(braking ? '#ff1010' : '#300000');
  brakeMat.emissiveIntensity = braking ? 2.5 : 0.4;

  if (mode === 'race' && (car.slip > 0.14 || car.wheelSpin > 0.15)) {
    const c = Math.cos(car.yaw), s = Math.sin(car.yaw);
    for (const w of wheels) {
      if (w.front !== (car.wheelSpin > 0.15 ? 1 : 0)) continue;
      const lx = w.pivot.position.x, ly = -w.pivot.position.z;
      skid(car.x + lx * c - ly * s, car.y + lx * s + ly * c, car.yaw + Math.atan2(car.vy, Math.max(1, car.vx)));
    }
  }

  const forward = new THREE.Vector3(Math.cos(car.yaw), 0, -Math.sin(car.yaw));
  if (mode === 'garage') {
    orbit += dt * 0.25;
    const d = innerWidth < innerHeight ? 9.5 : 5.6;
    camera.position.set(root.position.x + Math.cos(orbit) * d, 1.9, root.position.z + Math.sin(orbit) * d);
    camera.lookAt(root.position.x, 0.2, root.position.z);
  } else if (cameraMode === 2) {                            // capo
    camera.position.copy(root.position).addScaledVector(forward, 0.75).setY(1.2);
    camera.lookAt(camera.position.clone().addScaledVector(forward, 10).setY(1.0));
  } else {
    const far = cameraMode === 1;
    const want = forward.clone().multiplyScalar(far ? -11 : -6).setY(far ? 4.2 : 2.2);
    if (camPos.lengthSq() === 0) camPos.copy(want);
    camPos.lerp(want, Math.min(1, dt * 5));
    camera.position.copy(root.position).add(camPos);
    camera.lookAt(root.position.clone().addScaledVector(forward, 2).setY(0.8));
  }
  sun.position.copy(root.position).add(new THREE.Vector3(12, 22, 8));
  sun.target.position.copy(root.position);

  if (msgTimer > 0 && (msgTimer -= dt) <= 0) $('msg').textContent = '';
  if (mode === 'race') {
    $('speed').textContent = Math.round(car.speedKmh);
    $('gear').textContent = car.gear < 0 ? 'R' : car.gear;
    $('rpm').firstChild.style.width = `${Math.min(100, car.rpm / 62)}%`;
    $('lap').textContent = race.lap;
    $('now').textContent = fmt(race.time);
    $('last').textContent = race.last ? fmt(race.last) : '--';
    $('best').textContent = save.best[save.stage] ? fmt(save.best[save.stage]) : '--';
    drawMap();
  }
  if (audio) {
    osc.frequency.value = car.rpm / 30;
    gain.gain.value = mode === 'race' && !muted ? 0.035 + (i.throttle || 0) * 0.045 : 0;
  }
  renderer.render(scene, camera);
}

window.__game = { car, race, save, track, nearest, override, simulate, setMode, setStage: n => { setStage(n); buildGarage(); } };
load().catch(e => { console.error(e); $('msg').textContent = 'Não foi possível carregar o jogo: ' + e.message; });

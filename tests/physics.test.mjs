// node tests/physics.test.mjs
import assert from 'node:assert';
import { Car } from '../docs/js/physics.js';

const DT = 1 / 120;
function run(car, seconds, input, stop) {
  for (let t = 0; t < seconds; t += DT) {
    car.step(DT, input);
    assert(Number.isFinite(car.x + car.y + car.vx + car.vy + car.r), 'estado invalido');
    if (stop && stop(car)) return t;
  }
  return seconds;
}
const results = [];
for (let stage = 0; stage < 4; stage++) {
  let car = new Car(stage);
  const t100 = run(car, 40, { throttle: 1 }, c => c.speedKmh >= 100);
  run(car, 60, { throttle: 1 });
  const top = car.speedKmh;

  car = new Car(stage);
  run(car, 40, { throttle: 1 }, c => c.speedKmh >= 100);
  const x0 = car.x;
  run(car, 20, { brake: 1 }, c => c.speedKmh < 1);
  const braking = car.x - x0;

  car = new Car(stage);
  run(car, 30, { throttle: 1 }, c => c.speedKmh >= 90);
  let g = 0, slide = 0;
  run(car, 6, { throttle: 0.35, steer: 1 }, c => { g = Math.max(g, Math.abs(c.ay) / 9.81); slide = Math.max(slide, Math.abs(Math.atan2(c.vy, c.vx))); });
  results.push({ stage, t100: +t100.toFixed(1), top: Math.round(top), braking: +braking.toFixed(1), g: +g.toFixed(2), deriva: +(slide * 180 / Math.PI).toFixed(0) });
}
console.table(results);
const [s0, , , s3] = results;
assert(s0.t100 > 8 && s0.t100 < 14, '0-100 do carro de fabrica');
assert(s0.top > 160 && s0.top < 190, 'velocidade maxima de fabrica');
assert(s0.braking > 34 && s0.braking < 55, 'frenagem 100-0');
assert(s0.g > 0.7 && s0.g < 1.05, 'aceleracao lateral');
assert(results.every(r => r.deriva < 16), 'sem freio de mao o carro nao roda');
assert(s3.t100 < s0.t100 && s3.top > s0.top && s3.braking < s0.braking && s3.g > s0.g, 'evolucao melhora');

const hb = new Car(0);
run(hb, 8, { throttle: 1 });
const normal = Object.assign(new Car(0), hb, { });
run(hb, 1, { steer: 0.6, handbrake: true });
run(normal, 1, { steer: 0.6 });
assert(Math.abs(hb.yaw) > Math.abs(normal.yaw), 'freio de mao solta a traseira');

const rev = new Car(0);
run(rev, 3, { brake: 1 });
assert(rev.vx < -2 && rev.gear === -1, 're');
run(rev, 6, { throttle: 1 });
assert(rev.vx > 2 && rev.gear >= 1, 'volta para frente');
console.log('fisica ok');

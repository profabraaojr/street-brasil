// Dinamica de veiculo no plano: pneus com angulo de deriva, circulo de atrito,
// transferencia de peso, motor com curva de torque e cambio de 5 marchas.
// Coordenadas: X, Y no solo (Y = esquerda quando yaw = 0), yaw anti-horario.
// Os valores de motor, massa e relacoes sao estimativas de um Gol 1.8 da epoca,
// nao dados de fabrica.
const G = 9.81;
const TORQUE = [[800, 95], [2000, 134], [3200, 146], [4500, 140], [5600, 124], [6300, 100]];
export const GEARS = [3.45, 1.94, 1.29, 0.97, 0.8];
const REVERSE = 3.17, FINAL = 4.11, WHEEL_R = 0.289, IDLE = 900, REDLINE = 6200, EFF = 0.9;

// ajustes por estagio de evolucao (decisao de jogo, nao engenharia)
export const TUNES = [
  { name: 'Original de fábrica', power: 1.00, mu: 0.92, mass: 960, drag: 0.45, brake: 1.00, cgH: 0.52, shift: 0.28 },
  { name: 'Rua', power: 1.08, mu: 0.99, mass: 955, drag: 0.45, brake: 1.05, cgH: 0.47, shift: 0.24 },
  { name: 'Preparação', power: 1.30, mu: 1.07, mass: 930, drag: 0.43, brake: 1.15, cgH: 0.45, shift: 0.18 },
  { name: 'Competição', power: 1.70, mu: 1.22, mass: 870, drag: 0.50, brake: 1.30, cgH: 0.42, shift: 0.10 },
];

export function torqueAt(rpm) {
  if (rpm <= TORQUE[0][0]) return TORQUE[0][1];
  for (let i = 1; i < TORQUE.length; i++) {
    const [r1, t1] = TORQUE[i];
    if (rpm <= r1) {
      const [r0, t0] = TORQUE[i - 1];
      return t0 + (t1 - t0) * (rpm - r0) / (r1 - r0);
    }
  }
  return 0;
}

const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

export class Car {
  constructor(stage = 0, wheelbase = 2.358) {
    this.L = wheelbase;
    this.a = wheelbase * 0.41;          // CG mais perto da frente (tracao dianteira)
    this.b = wheelbase - this.a;
    this.setStage(stage);
    this.reset(0, 0, 0);
  }

  setStage(stage) { this.tune = TUNES[stage]; }

  reset(x, y, yaw) {
    Object.assign(this, { x, y, yaw, vx: 0, vy: 0, r: 0, steer: 0, gear: 1, rpm: IDLE,
      ax: 0, ay: 0, shiftTime: 0, wheelSpin: 0, slip: 0 });
  }

  get speedKmh() { return Math.hypot(this.vx, this.vy) * 3.6; }

  // input: { throttle 0..1, brake 0..1, steer -1..1 (+ = esquerda), handbrake bool }
  step(dt, input, surface = 1) {
    const t = this.tune, m = t.mass, mu = t.mu * surface, speed = Math.hypot(this.vx, this.vy);
    let { throttle = 0, brake = 0, steer = 0, handbrake = false } = input;

    // re: parado e segurando o freio
    if (this.gear > 0 && brake > 0 && this.vx < 0.4 && throttle === 0) this.gear = -1;
    if (this.gear === -1) {
      if (throttle > 0 && this.vx > -0.4) this.gear = 1;
      else [throttle, brake] = [brake, throttle];
    }

    const lock = 0.07 + 0.54 / (1 + (speed / 16) ** 2);    // menos esterco em alta
    const target = steer * lock;
    this.steer += clamp(target - this.steer, -2.4 * dt, 2.4 * dt);

    // motor e cambio automatico
    const ratio = (this.gear < 0 ? REVERSE : GEARS[this.gear - 1]) * FINAL;
    const wheelRpm = Math.abs(this.vx) / WHEEL_R * ratio * 30 / Math.PI;
    const launch = IDLE + throttle * 2400;                 // embreagem patinando
    this.rpm += (Math.min(REDLINE + 100, Math.max(wheelRpm, launch)) - this.rpm) * Math.min(1, dt * 14);
    this.shiftTime = Math.max(0, this.shiftTime - dt);
    if (this.gear > 0 && this.shiftTime === 0) {
      if (wheelRpm > REDLINE - 300 && this.gear < 5) { this.gear++; this.shiftTime = t.shift; }
      else if (this.gear > 1) {
        const lower = wheelRpm * GEARS[this.gear - 2] / GEARS[this.gear - 1];
        if (lower < (throttle > 0.8 ? 5200 : 3300)) { this.gear--; this.shiftTime = t.shift; }
      }
    }

    // cargas por eixo com transferencia longitudinal
    const Fzf = clamp(m * G * this.b / this.L - m * this.ax * t.cgH / this.L, 0.15 * m * G, 0.85 * m * G);
    const Fzr = m * G - Fzf;

    const dir = this.vx >= 0 ? 1 : -1;
    const moving = Math.abs(this.vx) > 0.15;
    let drive = 0;
    if (throttle > 0 && this.shiftTime < 0.02 && wheelRpm < REDLINE) {
      drive = throttle * torqueAt(this.rpm) * t.power * ratio * EFF / WHEEL_R;
      if (this.gear < 0) drive = this.vx < -8 ? 0 : -drive;
    }
    this.wheelSpin = Math.max(0, Math.abs(drive) / Math.max(1, mu * Fzf) - 1);
    drive = clamp(drive, -mu * Fzf * 0.95, mu * Fzf * 0.95);      // destraciona na frente

    const braking = moving ? brake * t.brake * mu * m * G * dir : 0;
    let Fxf = drive - braking * 0.66;
    let Fxr = -braking * 0.34;
    if (handbrake && moving) Fxr = -dir * mu * Fzr * 0.55;
    Fxf = clamp(Fxf, -mu * Fzf, mu * Fzf);
    Fxr = clamp(Fxr, -mu * Fzr, mu * Fzr);

    // forcas laterais: curva tipo "magic formula" limitada pelo circulo de atrito
    const u = Math.max(Math.abs(this.vx), 3);
    const alphaF = this.steer * dir - Math.atan((this.vy + this.a * this.r) / u);
    const alphaR = -Math.atan((this.vy - this.b * this.r) / u);
    const lateral = (alpha, Fz, Fx, grip) => {
      const peak = mu * Fz * grip;
      const room = Math.sqrt(Math.max(0.04 * peak * peak, peak * peak - Fx * Fx));
      return room * Math.sin(1.45 * Math.atan(9 * alpha));
    };
    const Fyf = lateral(alphaF, Fzf, Fxf * 0.7, 0.94);
    const Fyr = lateral(alphaR, Fzr, Fxr, handbrake ? 0.42 : 1.18);
    this.slip = Math.max(Math.abs(alphaF), Math.abs(alphaR)) * Math.min(1, speed / 6);

    const drag = t.drag * this.vx * Math.abs(this.vx);
    const rolling = moving ? 0.014 * m * G * dir * (surface < 0.8 ? 6 : 1) : 0;
    const c = Math.cos(this.steer), s = Math.sin(this.steer);
    const ax = (Fxf * c - Fyf * s + Fxr - drag - rolling) / m;
    const ay = (Fyf * c + Fxf * s + Fyr) / m;
    const rDot = (this.a * (Fyf * c + Fxf * s) - this.b * Fyr) / (m * this.L * this.L * 0.245);

    const before = this.vx;
    this.vx += (ax + this.vy * this.r) * dt;
    this.vy += (ay - this.vx * this.r) * dt;
    this.r += rDot * dt;
    if (before * this.vx < 0 && throttle === 0) this.vx = 0;

    // em baixa velocidade, transicao para o modelo cinematico (estavel)
    const k = clamp((Math.abs(this.vx) - 1) / 4, 0, 1);
    const rKin = this.vx * Math.tan(this.steer) / this.L;
    this.r = this.r * k + rKin * (1 - k);
    this.vy = this.vy * k + rKin * this.b * (1 - k);
    if (throttle === 0 && Math.hypot(this.vx, this.vy) < 0.25) this.vx = this.vy = this.r = 0;

    this.ax += (ax - this.ax) * Math.min(1, dt * 8);
    this.ay += (ay - this.ay) * Math.min(1, dt * 8);
    this.yaw += this.r * dt;
    this.x += (this.vx * Math.cos(this.yaw) - this.vy * Math.sin(this.yaw)) * dt;
    this.y += (this.vx * Math.sin(this.yaw) + this.vy * Math.cos(this.yaw)) * dt;
  }
}

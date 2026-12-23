"""Para-choques, iluminacao, acabamentos, interior e pecas personalizadas."""
import math

import bpy
from mathutils import Matrix, Vector

import sb_common as sb
import gol_body as body

P = sb.PREFIX
HW = body.HALF_W
EXT, LUZ, INT, CUS = "GolQ/Carroceria", "GolQ/Iluminacao", "GolQ/Interior", "GolQ/Personalizados"
ROT = Matrix.Rotation


def bumper(name, front, path=EXT, mat="Plastic", z0=0.315, z1=0.540, lip=False):
    """Para-choque em U: varre um perfil ao redor do canto da carroceria."""
    s = 1 if front else -1
    end = 1.905
    plan = [(1.56, HW + 0.004), (1.70, HW - 0.004), (1.80, HW - 0.020), (1.862, HW - 0.070),
            (1.890, HW - 0.17), (end, 0.45), (end, 0.0)]
    plan += [(x, -y) for x, y in plan[-2::-1]]
    depth = 0.075
    prof = [(0.0, z0), (-0.012, z0 + 0.0), (0.0, z0 + 0.03), (0.0, z1 - 0.025),
            (-0.015, z1), (-depth, z1), (-depth, z0)]
    prof = [(-depth, z0), (-0.015, z0), (0.0, z0 + 0.025), (0.0, z1 - 0.025),
            (-0.018, z1), (-depth, z1)]
    verts, faces, n = [], [], len(prof)
    for x, y in plan:
        inward = Vector((-(x - 1.35), -y * 0.55, 0)).normalized()
        for d, z in prof:
            verts.append((s * (x + inward.x * -d), y + inward.y * -d, z))
    for i in range(len(plan) - 1):
        for j in range(n):
            k = (j + 1) % n
            faces.append([i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j])
    faces += [list(range(n)), [(len(plan) - 1) * n + j for j in range(n)]]
    obj = sb.mesh_object(name, verts, faces, path, mat, category="Para-choques")
    extras = [obj]
    if lip:                                  # spoiler inferior e entradas
        extras.append(sb.box("lip", (s * 1.855, 0, z0 - 0.045), (0.09, 1.20, 0.035), path,
                             "CarbonFiber", bevel=0.01))
        for y in (-0.36, 0, 0.36):
            extras.append(sb.box("in", (s * 1.903, y, z0 + 0.065), (0.012, 0.26, 0.075),
                                 path, "Rubber", bevel=0.004))
    else:
        extras.append(sb.box("strip", (s * 1.899, 0, (z0 + z1) / 2 + 0.015),
                             (0.012, 0.92, 0.03), path, "Rubber", bevel=0.004))
    obj = sb.join(extras, name)
    sb.set_origin(obj, (s * 1.83, 0, 0.43))
    return obj


def front_end():
    x = body.X_NOSE
    parts = [sb.box("gbase", (x + 0.006, 0, 0.650), (0.022, 1.30, 0.165), EXT, "Plastic",
                    bevel=0.008)]
    for i in range(5):
        parts.append(sb.box("slat", (x + 0.021, 0, 0.598 + i * 0.026), (0.014, 0.66, 0.008),
                            EXT, "Plastic", bevel=0.002))
    parts.append(sb.box("valance", (x + 0.004, 0, 0.556), (0.014, 1.38, 0.022), EXT, "Paint",
                        bevel=0.004))
    grille = sb.join(parts, P + "Grille")
    grille["sb_category"] = "Grade frontal"
    sb.set_origin(grille, (x, 0, 0.65))

    for side, s in ((1, "L"), (-1, "R")):
        lamps = [sb.box("bz", (x + 0.014, side * 0.503, 0.650), (0.022, 0.265, 0.140), LUZ,
                        "Plastic", bevel=0.008)]
        for cy in (0.437, 0.569):                       # farol duplo
            lamps.append(sb.box("rf", (x + 0.024, side * cy, 0.650), (0.008, 0.122, 0.118), LUZ,
                                "Chrome", bevel=0.003))
            lamps.append(sb.box("ln", (x + 0.031, side * cy, 0.650), (0.012, 0.114, 0.108), LUZ,
                                "LensClear", bevel=0.006))
        head = sb.join(lamps, P + f"Headlight_{s}")
        head["sb_category"] = "Farois"
        sig = sb.box(P + f"TurnSignal_F{s}", (x - 0.010, side * 0.690, 0.650),
                     (0.085, 0.095, 0.140), LUZ, "LensAmber", bevel=0.020, category="Setas")
        fog = sb.box(P + f"AuxLight_{s}", (1.908, side * 0.47, 0.375), (0.014, 0.17, 0.045), LUZ,
                     "LensAmber", bevel=0.005, category="Luzes auxiliares")
        for o in (head, sig, fog):
            lo, hi = sb.world_bounds([o])
            sb.set_origin(o, lo.lerp(hi, 0.5))


def rear_end():
    x = body.X_TAIL
    for side, s in ((1, "L"), (-1, "R")):
        specs = [(f"TailLight_{s}", 0.560, 0.793, 0.350, 0.074, "LensRed", "Lanternas"),
                 (f"BrakeLight_{s}", 0.605, 0.718, 0.260, 0.070, "LensRed", "Luzes de freio"),
                 (f"TurnSignal_R{s}", 0.685, 0.650, 0.100, 0.060, "LensAmber", "Setas"),
                 (f"ReverseLight_{s}", 0.430, 0.718, 0.085, 0.070, "LensClear",
                  "Luzes auxiliares"),
                 (f"TailLower_{s}", 0.510, 0.650, 0.245, 0.060, "LensRed", "Lanternas")]
        for name, cy, cz, w, h, mat, cat in specs:
            o = sb.box(P + name, (x - 0.014, side * cy, cz), (0.028, w, h - 0.004), LUZ, mat,
                       bevel=0.006, category=cat)
            sb.set_origin(o, (x - 0.014, side * cy, cz))
    trim = [sb.box("panel", (x - 0.006, 0, 0.722), (0.012, 0.74, 0.215), EXT, "Plastic",
                   bevel=0.004),
            sb.box("plate", (x - 0.014, 0, 0.695), (0.006, 0.40, 0.130), EXT, "Aluminium",
                   bevel=0.002)]
    o = sb.join(trim, P + "RearPlate")
    o["sb_category"] = "Carroceria"


def trim():
    for side, s in ((1, "L"), (-1, "R")):
        for part, x0, x1 in (("Door", body.DOOR_R + 0.008, body.DOOR_F - 0.008),
                             ("Fender", body.DOOR_F + 0.008, body.FRONT_AXLE - body.ARCH_R - 0.01)):
            m = sb.box(P + f"Moulding_{part}_{s}", ((x0 + x1) / 2, side * (HW + 0.006), 0.515),
                       (x1 - x0, 0.016, 0.055), EXT, "Rubber", bevel=0.005,
                       category="Acabamentos")
            sb.parent_keep(m, bpy.data.objects[P + f"{part}_{s}"])
        base = sb.box("mb", (0.66, side * (HW - 0.01), 0.925), (0.07, 0.06, 0.05), EXT, "Plastic",
                      bevel=0.012)
        cup = sb.box("mc", (0.645, side * (HW + 0.075), 0.968), (0.085, 0.150, 0.100), EXT,
                     "Plastic", bevel=0.026, segments=3)
        glass = sb.box("mg", (0.600, side * (HW + 0.078), 0.968), (0.006, 0.122, 0.074), EXT,
                       "Chrome", bevel=0.002)
        mirror = sb.join([base, cup, glass], P + f"Mirror_{s}")
        mirror["sb_category"] = "Retrovisores"
        sb.set_origin(mirror, (0.66, side * (HW - 0.02), 0.92))
        handle = sb.box(P + f"Handle_{s}", (-0.34, side * (HW + 0.004), 0.800),
                        (0.14, 0.022, 0.034), EXT, "Plastic", bevel=0.008, category="Portas")
        vent = sb.box(P + f"VentBar_{s}", (0.40, side * (HW - 0.128), 1.035),
                      (0.020, 0.012, 0.230), EXT, "Plastic", category="Portas",
                      rot=ROT(math.radians(side * 27), 4, "X") @ ROT(math.radians(-12), 4, "Y"))
        sb.parent_keep(vent, bpy.data.objects[P + f"Door_{s}"])
        for o in (mirror, handle):
            sb.parent_keep(o, bpy.data.objects[P + f"Door_{s}"])
    wipers = []
    for y in (0.30, -0.22):
        wipers.append(sb.box("w", (0.762, y - 0.13, 0.938), (0.018, 0.42, 0.012), EXT, "Rubber",
                             rot=ROT(math.radians(8), 4, "Z")))
    sb.join(wipers, P + "Wipers")["sb_category"] = "Acabamentos"
    pipe = sb.lathe("x", [(-0.11, 0.022), (0.11, 0.022), (0.11, 0.017), (-0.11, 0.017)], 20,
                    EXT, "Steel")
    pipe.data.transform(ROT(math.radians(90), 4, "Z"))
    pipe.location = (-1.80, -0.45, 0.30)
    pipe.name = pipe.data.name = P + "Exhaust_Stock"
    pipe["sb_category"] = "Escapamentos"


def seat(name, y):
    fabric = [sb.box("c", (0.00, y, 0.400), (0.46, 0.46, 0.13), INT, "Fabric", bevel=0.045),
              sb.box("b", (-0.245, y, 0.690), (0.13, 0.46, 0.55), INT, "Fabric", bevel=0.050,
                     rot=ROT(math.radians(-13), 4, "Y")),
              sb.box("h", (-0.325, y, 1.045), (0.085, 0.24, 0.15), INT, "Fabric", bevel=0.035)]
    for dy in (-0.215, 0.215):
        fabric.append(sb.box("k", (-0.205, y + dy, 0.66), (0.14, 0.07, 0.42), INT, "Leather",
                             bevel=0.028, rot=ROT(math.radians(-13), 4, "Y")))
        fabric.append(sb.box("r", (-0.30, y + dy * 0.36, 0.955), (0.016, 0.016, 0.07), INT,
                             "Chrome"))
    fabric.append(sb.box("base", (0.0, y, 0.295), (0.40, 0.40, 0.08), INT, "Plastic", bevel=0.01))
    o = sb.join(fabric, name)
    o["sb_category"] = "Bancos"
    sb.set_origin(o, (0.0, y, 0.26))
    return o


def interior():
    seat(P + "Seat_FL", 0.34)
    seat(P + "Seat_FR", -0.34)
    rear = [sb.box("c", (-0.72, 0, 0.475), (0.40, 0.98, 0.13), INT, "Fabric", bevel=0.045),
            sb.box("b", (-0.945, 0, 0.700), (0.12, 1.20, 0.44), INT, "Fabric", bevel=0.045,
                   rot=ROT(math.radians(-16), 4, "Y"))]
    sb.join(rear, P + "Seat_Rear")["sb_category"] = "Bancos"

    dash = sb.prism("d", [(0.79, 0.62), (0.56, 0.64), (0.50, 0.76), (0.51, 0.835),
                          (0.56, 0.875), (0.79, 0.865)], -0.70, 0.70, INT, "Plastic",
                    bevel=0.012)
    parts = [dash, sb.box("cl", (0.53, 0.34, 0.885), (0.13, 0.36, 0.075), INT, "Plastic",
                          bevel=0.024)]
    for dy, r in ((-0.085, 0.052), (0.085, 0.052), (0.0, 0.026)):
        g = sb.lathe("g", [(-0.004, 0.001), (-0.004, r), (0.004, r), (0.004, 0.001)], 24, INT,
                     "Chrome")
        g.data.transform(ROT(math.radians(90), 4, "Z"))
        g.location = (0.462, 0.34 + dy, 0.885)
        parts.append(g)
    for y in (-0.55, -0.06, 0.06, 0.62):
        parts.append(sb.box("v", (0.502, y, 0.800), (0.014, 0.095, 0.045), INT, "Rubber",
                            bevel=0.004))
    sb.join(parts, P + "Dashboard")["sb_category"] = "Painel"

    center, tilt = Vector((0.38, 0.34, 0.825)), ROT(math.radians(-22), 4, "Y")
    ring = [(0.0165 * math.sin(a), 0.180 + 0.0165 * math.cos(a))
            for a in [2 * math.pi * i / 10 for i in range(10)]]
    rim = sb.lathe("sw", ring, 40, INT, "Leather")
    rim.data.transform(tilt @ ROT(math.radians(90), 4, "Z"))
    rim.location = center
    wheel = [rim, sb.box("hub", center, (0.035, 0.12, 0.085), INT, "Plastic", bevel=0.016,
                         rot=tilt),
             sb.box("sp", center, (0.018, 0.35, 0.030), INT, "Plastic", bevel=0.006, rot=tilt),
             sb.box("col", center + tilt @ Vector((0.11, 0, 0)), (0.20, 0.055, 0.055), INT,
                    "Plastic", bevel=0.014, rot=tilt)]
    sw = sb.join(wheel, P + "SteeringWheel")
    sw["sb_category"] = "Volante"
    sb.set_origin(sw, center)

    con = [sb.box("t", (0.27, 0, 0.33), (0.62, 0.17, 0.15), INT, "Plastic", bevel=0.025),
           sb.box("s", (0.515, 0, 0.53), (0.09, 0.22, 0.26), INT, "Plastic", bevel=0.018),
           sb.box("radio", (0.466, 0, 0.575), (0.012, 0.18, 0.050), INT, "Aluminium",
                  bevel=0.003)]
    sb.join(con, P + "Console")["sb_category"] = "Console"

    lever = [sb.box("boot", (0.25, 0, 0.425), (0.11, 0.11, 0.05), INT, "Leather", bevel=0.02),
             sb.box("stick", (0.235, 0, 0.515), (0.018, 0.018, 0.17), INT, "Chrome",
                    rot=ROT(math.radians(-10), 4, "Y")),
             sb.box("knob", (0.220, 0, 0.605), (0.050, 0.050, 0.055), INT, "Plastic",
                    bevel=0.022, segments=3)]
    g = sb.join(lever, P + "GearLever")
    g["sb_category"] = "Alavanca de cambio"
    sb.set_origin(g, (0.25, 0, 0.42))


def door_cards():
    """Forracao interna das portas: acompanha a porta quando ela abre."""
    for side, s in ((1, "L"), (-1, "R")):
        x0, x1 = body.DOOR_R + 0.03, body.DOOR_F - 0.03
        card = [sb.box("c", ((x0 + x1) / 2, side * (HW - 0.030), 0.610), (x1 - x0, 0.020, 0.505),
                       INT, "Plastic", bevel=0.006),
                sb.box("f", ((x0 + x1) / 2, side * (HW - 0.045), 0.640), (0.80, 0.014, 0.18), INT,
                       "Fabric", bevel=0.004),
                sb.box("a", (0.02, side * (HW - 0.064), 0.565), (0.50, 0.056, 0.050), INT,
                       "Plastic", bevel=0.018)]
        o = sb.join(card, P + f"DoorCard_{s}")
        o["sb_category"] = "Portas"
        sb.set_origin(o, (body.DOOR_F, side * (HW - 0.02), 0.60))
        sb.parent_keep(o, bpy.data.objects[P + f"Door_{s}"])


def tube(a, b, r, path, mat="Steel"):
    a, b = Vector(a), Vector(b)
    d = b - a
    o = sb.lathe("t", [(-d.length / 2, 0.001), (-d.length / 2, r), (d.length / 2, r),
                       (d.length / 2, 0.001)], 12, path, mat)
    o.data.transform(d.to_track_quat("Y", "Z").to_matrix().to_4x4())
    o.data.transform(Matrix.Translation((a + b) / 2))
    return o


def evolution_parts():
    """Pecas dos estagios de evolucao (desenho proprio, sem marcas)."""
    lamps = []
    for y in (-0.22, 0.22):
        for prof, mat in (([(-0.03, 0.001), (-0.03, 0.083), (0.022, 0.083), (0.022, 0.001)],
                           "Plastic"),
                          ([(0.020, 0.001), (0.020, 0.072), (0.034, 0.060), (0.040, 0.001)],
                           "LensAmber")):
            o = sb.lathe("l", prof, 28, CUS, mat)
            o.data.transform(ROT(math.radians(-90), 4, "Z"))
            o.data.transform(Matrix.Translation((1.888, y, 0.615)))
            lamps.append(o)
    o = sb.join(lamps, P + "Part_AuxRound")
    sb.set_origin(o, (1.85, 0, 0.615))

    split = [sb.box("p", (1.850, 0, 0.292), (0.25, 1.50, 0.022), CUS, "CarbonFiber", bevel=0.008)]
    for y in (-0.74, 0.74):
        split.append(sb.box("e", (1.855, y, 0.325), (0.20, 0.018, 0.075), CUS, "CarbonFiber",
                            bevel=0.004))
    o = sb.join(split, P + "Part_FrontSplitter")
    sb.set_origin(o, (1.83, 0, 0.30))

    flares = []
    r0 = body.ARCH_R
    for axle in (body.FRONT_AXLE, body.REAR_AXLE):
        for side in (1, -1):
            prof = [(r0 - 0.006, HW - 0.02), (r0 - 0.006, HW + 0.085), (r0 + 0.022, HW + 0.092),
                    (r0 + 0.085, HW - 0.006)]
            verts, faces, n, steps = [], [], len(prof), 24
            for i in range(steps + 1):
                a = math.radians(-8 + 196 * i / steps)
                verts += [(axle + r * math.cos(a), side * y, body.WHEEL_R + r * math.sin(a))
                          for r, y in prof]
            for i in range(steps):
                for j in range(n):
                    k = (j + 1) % n
                    faces.append([i*n + j, i*n + k, (i+1)*n + k, (i+1)*n + j])
            faces += [list(range(n)), [steps*n + j for j in range(n)]]
            flares.append(sb.mesh_object("f", verts, faces, CUS, "Paint"))
    o = sb.join(flares, P + "Part_FenderFlares_Wide")
    sb.set_origin(o, (0, 0, body.WHEEL_R))

    tilt = ROT(math.radians(10), 4, "Y")
    wing = [sb.box("b", (-1.76, 0, 1.285), (0.32, 1.46, 0.030), CUS, "Paint", bevel=0.012,
                   rot=tilt)]
    for y in (-0.73, 0.73):
        wing.append(sb.box("e", (-1.75, y, 1.255), (0.34, 0.022, 0.17), CUS, "Paint", bevel=0.008))
    for y in (-0.45, 0.45):
        wing.append(tube((-1.64, y, 1.02), (-1.75, y, 1.28), 0.022, CUS, "Plastic"))
    o = sb.join(wing, P + "Part_Wing_Race")
    sb.set_origin(o, (-1.72, 0, 0.985))

    cage = []
    for y in (-0.56, 0.56):
        k = y * 0.80
        cage += [tube((-0.45, y, 0.27), (-0.45, k, 1.23), 0.024, CUS),
                 tube((-0.45, k, 1.23), (-1.25, k, 0.93), 0.022, CUS),
                 tube((-0.45, k, 1.23), (0.20, k, 1.22), 0.022, CUS),
                 tube((0.20, k, 1.22), (0.66, y * 0.98, 0.84), 0.022, CUS),
                 tube((0.66, y * 0.98, 0.84), (0.68, y, 0.27), 0.022, CUS)]
    cage += [tube((-0.45, -0.448, 1.23), (-0.45, 0.448, 1.23), 0.024, CUS),
             tube((-0.45, -0.55, 0.35), (-0.45, 0.448, 1.20), 0.020, CUS),
             tube((0.20, -0.448, 1.22), (0.20, 0.448, 1.22), 0.022, CUS)]
    o = sb.join(cage, P + "Part_RollCage")
    sb.set_origin(o, (-0.45, 0, 0.27))

    pipes = []
    for y in (-0.40, -0.52):
        pipes.append(tube((-1.62, y, 0.30), (-1.945, y, 0.30), 0.047, CUS, "Chrome"))
        pipes.append(tube((-1.90, y, 0.30), (-1.952, y, 0.30), 0.036, CUS, "Rubber"))
    o = sb.join(pipes, P + "Part_Exhaust_Dual")
    sb.set_origin(o, (-1.80, -0.45, 0.30))


def details():
    """Ressaltos das caixas de roda, frisos das lanternas, bocal e antena."""
    r0 = body.ARCH_R
    for tag, axle in (("F", body.FRONT_AXLE), ("R", body.REAR_AXLE)):
        for side, s in ((1, "L"), (-1, "R")):
            x = axle
            y = body.half_width(x)
            prof = [(r0 - 0.004, y - 0.030), (r0 - 0.004, y + 0.012), (r0 + 0.014, y + 0.015),
                    (r0 + 0.040, y - 0.006)]
            verts, faces, n, steps = [], [], len(prof), 32
            for i in range(steps + 1):
                a = math.radians(-4 + 188 * i / steps)
                verts += [(axle + r * math.cos(a), side * yy, body.WHEEL_R + r * math.sin(a))
                          for r, yy in prof]
            for i in range(steps):
                for j in range(n):
                    k = (j + 1) % n
                    faces.append([i*n + j, i*n + k, (i+1)*n + k, (i+1)*n + j])
            faces += [list(range(n)), [steps*n + j for j in range(n)]]
            sb.mesh_object(P + f"ArchLip_{tag}{s}", verts, faces, EXT, "Paint",
                           category="Para-lamas")
    ribs = []
    for side in (1, -1):
        for z in (0.650, 0.694, 0.718, 0.742, 0.770, 0.793, 0.816):
            ribs.append(sb.box("r", (body.X_TAIL - 0.0295, side * 0.565, z), (0.004, 0.330, 0.004),
                               LUZ, "Plastic"))
    sb.join(ribs, P + "TailRibs")["sb_category"] = "Lanternas"
    cap = sb.lathe(P + "FuelCap", [(-0.008, 0.001), (-0.008, 0.062), (0.006, 0.058),
                                   (0.009, 0.001)], 28, EXT, "Plastic", category="Carroceria")
    cap.location = (-1.58, -(body.half_width(-1.58) + 0.004), 0.80)
    cap.rotation_euler.z = math.pi
    antenna = tube((0.93, -0.66, 0.86), (0.74, -0.66, 1.34), 0.004, EXT, "Plastic")
    antenna.name = antenna.data.name = P + "Antenna"
    antenna["sb_category"] = "Acabamentos"


def custom_parts():
    """Alternativas intercambiaveis. Ficam ocultas na cena padrao."""
    spoiler = [sb.box("wing", (-1.75, 0, 1.055), (0.20, 1.30, 0.028), CUS, "Paint", bevel=0.01,
                      rot=ROT(math.radians(7), 4, "Y"))]
    for y in (-0.48, 0.48):
        spoiler.append(sb.box("leg", (-1.73, y, 1.012), (0.10, 0.035, 0.085), CUS, "Plastic",
                              bevel=0.008))
    o = sb.join(spoiler, P + "Part_Spoiler_Sport")
    sb.set_origin(o, (-1.72, 0, 0.985))

    skirts = []
    for side in (1, -1):
        skirts.append(sb.box("sk", (-0.013, side * (HW - 0.012), 0.235), (1.66, 0.075, 0.095), CUS,
                             "Paint", bevel=0.026))
    o = sb.join(skirts, P + "Part_SideSkirts_Sport")
    sb.set_origin(o, (0, 0, 0.23))

    bumper(P + "Part_BumperFront_Sport", True, CUS, "Paint", z0=0.30, lip=True)

    hood_src = bpy.data.objects[P + "Hood"]
    hood = hood_src.copy()
    hood.data = hood_src.data.copy()
    sb.link(hood, CUS)
    hood.name = hood.data.name = P + "Part_Hood_Scoop"
    zt = body.top(1.30)
    scoop = sb.prism("sc", [(1.10, zt - 0.015), (1.52, zt - 0.040), (1.50, zt + 0.015),
                            (1.20, zt + 0.045)], -0.17, 0.17, CUS, "Paint", bevel=0.012)
    mouth = sb.box("mo", (1.512, 0, zt - 0.010), (0.012, 0.29, 0.030), CUS, "Rubber",
                   rot=ROT(math.radians(8), 4, "Y"))
    sb.join([hood, scoop, mouth])

    ex = sb.lathe("e", [(-0.13, 0.042), (0.13, 0.042), (0.13, 0.034), (-0.13, 0.034)], 28, CUS,
                  "Chrome")
    ex.data.transform(ROT(math.radians(90), 4, "Z"))
    ex.location = (-1.83, -0.45, 0.30)
    ex.name = ex.data.name = P + "Part_Exhaust_Sport"
    sb.set_origin(ex, (-1.80, -0.45, 0.30))

    intake = [sb.box("i", (1.00, 0.0, body.top(1.00) + 0.012), (0.14, 0.42, 0.030), CUS,
                     "CarbonFiber", bevel=0.010)]
    for i in range(5):
        intake.append(sb.box("f", (0.95 + i * 0.026, 0, body.top(0.95 + i * 0.026) + 0.029),
                             (0.008, 0.38, 0.006), CUS, "Rubber"))
    o = sb.join(intake, P + "Part_AirIntake_Cowl")
    sb.set_origin(o, (1.00, 0, body.top(1.00)))

    evolution_parts()
    for o in bpy.data.collections["Personalizados"].objects:
        o["sb_category"] = "Personalizados"
        o.hide_set(True)
        o.hide_render = True


SOCKETS = {
    "Hood": ((body.X_COWL, 0, body.top(body.X_COWL)), "Hood"),
    "Tailgate": ((body.X_ROOF_END, 0, body.HEIGHT - 0.04), "Tailgate"),
    "Door_L": ((body.DOOR_F, HW - 0.02, 0.60), "Door"),
    "Door_R": ((body.DOOR_F, -(HW - 0.02), 0.60), "Door"),
    "Bumper_F": ((1.83, 0, 0.43), "BumperFront"),
    "Bumper_R": ((-1.83, 0, 0.43), "BumperRear"),
    "Grille": ((1.83, 0, 0.65), "Grille"),
    "Spoiler": ((-1.72, 0, 0.985), "Spoiler"),
    "SideSkirts": ((0, 0, 0.23), "SideSkirts"),
    "Exhaust": ((-1.80, -0.45, 0.30), "Exhaust"),
    "AuxLamps": ((1.85, 0, 0.615), "AuxLamps"),
    "Splitter": ((1.83, 0, 0.30), "Splitter"),
    "FenderFlares": ((0, 0, body.WHEEL_R), "FenderFlares"),
    "RollCage": ((-0.45, 0, 0.27), "RollCage"),
    "AirIntake": ((1.00, 0, body.top(1.00)), "AirIntake"),
    "Seat_FL": ((0.0, 0.34, 0.26), "Seat"),
    "Seat_FR": ((0.0, -0.34, 0.26), "Seat"),
    "SteeringWheel": ((0.38, 0.34, 0.825), "SteeringWheel"),
    "GearLever": ((0.25, 0, 0.42), "GearLever"),
}


def build_sockets():
    for name, (loc, accepts) in SOCKETS.items():
        sb.socket(name, loc, accepts=accepts)


def build_all():
    bumper(P + "Bumper_F", True)
    bumper(P + "Bumper_R", False)
    front_end()
    rear_end()
    trim()
    interior()
    door_cards()
    details()
    custom_parts()
    build_sockets()

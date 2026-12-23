"""Carroceria do Gol Quadrado: superficie unica por estacoes, dividida em paineis.

Cada estacao X define uma secao transversal com 10 linhas (soleira -> centro do
teto). Os limites entre paineis caem exatamente sobre estacoes e linhas, o que
mantem as folgas alinhadas entre pecas vizinhas.
"""
import math

import bpy
from mathutils import Vector
import bmesh

import sb_common as sb

SPEC = sb.SPEC
HALF_W = SPEC["width"]["value"] / 2 - 0.012       # os frisos completam a largura
HEIGHT = SPEC["height"]["value"]
WB = SPEC["wheelbase"]["value"]
TIRE = SPEC["tire"]
WHEEL_R = TIRE["rim_in"] * 0.0254 / 2 + TIRE["width_mm"] * TIRE["aspect"] / 100000
FRONT_AXLE = 1.165
REAR_AXLE = FRONT_AXLE - WB
ARCH_R = 0.338

X_NOSE, X_TAIL = 1.83, -1.83
X_COWL, X_WS_TOP, X_ROOF_END, X_DECK = 0.80, 0.22, -1.15, -1.76
DOOR_F, DOOR_R = 0.74, -0.48
QWIN_F, QWIN_R = -0.57, -1.17


def interp(x, table):
    """Curva suave e monotona (Hermite) por [(x, valor)], x decrescente."""
    if x >= table[0][0]:
        return table[0][1]
    if x <= table[-1][0]:
        return table[-1][1]
    d = [(v1 - v0) / (x1 - x0) for (x0, v0), (x1, v1) in zip(table, table[1:])]
    m = [d[0]] + [0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(d, d[1:])] + [d[-1]]
    for i, ((x0, v0), (x1, v1)) in enumerate(zip(table, table[1:])):
        if x >= x1:
            h = x1 - x0
            t = (x - x0) / h
            return ((2*t**3 - 3*t**2 + 1) * v0 + (t**3 - 2*t**2 + t) * h * m[i]
                    + (-2*t**3 + 3*t**2) * v1 + (t**3 - t**2) * h * m[i + 1])


def lean(x, j):
    """Desloca para tras a base do vidro lateral: borda traseira inclinada."""
    if j not in (4, 5):
        return x
    if QWIN_R <= x < -0.75:
        return x - 0.24 * (-0.75 - x) / (-0.75 - QWIN_R)
    if -1.79 < x < QWIN_R:
        return x - 0.24 * (x + 1.79) / (QWIN_R + 1.79)
    return x


def half_width(x):
    return interp(x, [(1.83, HALF_W - 0.050), (1.70, HALF_W - 0.022), (1.45, HALF_W - 0.006),
                      (0.9, HALF_W), (-1.3, HALF_W), (-1.65, HALF_W - 0.012),
                      (-1.83, HALF_W - 0.040)])


def belt(x):
    return interp(x, [(1.83, 0.755), (1.60, 0.790), (X_COWL, 0.875), (-1.2, 0.915),
                      (-1.83, 0.912)])


def top(x):
    """Altura da linha central (silhueta lateral)."""
    if x > X_COWL:
        return belt(x) + 0.045
    return interp(x, [(X_COWL, belt(X_COWL) + 0.045), (X_WS_TOP, HEIGHT - 0.040),
                      (-0.20, HEIGHT), (-0.90, HEIGHT - 0.008),
                      (X_ROOF_END, HEIGHT - 0.045), (-1.45, 1.165), (X_DECK, 0.978), (-1.83, 0.938)])


def bottom(x):
    z = interp(x, [(1.83, 0.34), (1.55, 0.30), (1.45, 0.215), (-1.55, 0.215),
                   (-1.65, 0.31), (-1.83, 0.36)])
    for axle in (FRONT_AXLE, REAR_AXLE):
        dx = x - axle
        if abs(dx) < ARCH_R:
            z = max(z, WHEEL_R + math.sqrt(ARCH_R ** 2 - dx ** 2))
    return z


def section(x):
    """Meia secao: 10 pontos (y, z) da soleira ao centro."""
    w, b, zb, h = half_width(x), belt(x), bottom(x), top(x) - belt(x)
    k = max(0.0, min(1.0, h / 0.45))
    y5 = w - 0.055 - max(0.040, 0.155 * k)
    z5 = b + 0.018 + max(0.006, h - 0.090)
    z6 = b + 0.018 + max(0.014, h - 0.042)
    z1 = max(0.300, zb + 0.012)
    z2 = max(0.500, z1 + 0.014)
    z3 = max(0.690, z2 + 0.020)
    base = [(w - 0.030, zb), (w - 0.004, z1), (w, z2), (w + 0.005, min(z3 + 0.09, b - 0.055)),
            (w - 0.018, b), (w - 0.055, b + 0.018), (y5, z5), (y5 - 0.048, z6),
            (min(0.36, y5 - 0.12), b + 0.018 + max(0.022, h - 0.020)), (0.0, top(x))]
    r7, r8, r9 = base[7], base[8], base[9]
    crown = lambda p, q, lift: ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + lift * min(1.0, h / 0.3))
    return base[:8] + [crown(r7, r8, 0.009), r8, crown(r8, r9, 0.006), r9]


def stations():
    xs = {X_NOSE, 1.79, 1.70, 1.55, DOOR_F, X_COWL, 0.66, 0.51, 0.36, X_WS_TOP, 0.0,
          -0.20, DOOR_R, DOOR_R + 0.04, QWIN_F, -0.75, -0.90, QWIN_R, X_ROOF_END,
          -1.25, -1.30, -1.40, -1.53, -1.66, X_DECK, 1.62, 1.42, 1.0, -0.36, -0.12, 0.12, -1.79, X_TAIL}
    for axle in (FRONT_AXLE, REAR_AXLE):
        for i in range(13):
            xs.add(round(axle + ARCH_R * math.cos(math.pi * i / 12), 4))
    out = []
    for x in sorted(xs, reverse=True):
        if not out or out[-1] - x > 0.008:
            out.append(x)
    dense = [out[0]]
    for x in out[1:]:
        n = int((dense[-1] - x) / 0.08) + 1
        start = dense[-1]
        dense += [round(start + (x - start) * k / n, 4) for k in range(1, n + 1)]
    return dense


def classify(xm, j, side):
    """Devolve (painel, material) para a face da faixa j na posicao xm."""
    s = "L" if side > 0 else "R"
    in_door = DOOR_R < xm < DOOR_F
    if j <= 3:
        if xm > DOOR_F:
            return f"Fender_{s}", "Paint"
        if in_door and j >= 1:
            return f"Door_{s}", "Paint"
        return "Structure", "Paint"
    if xm > X_COWL:                                   # frente
        return (f"Fender_{s}", "Paint") if j == 4 else ("Hood", "Paint")
    if j == 4:                                        # peitoril
        if in_door:
            return f"Door_{s}", "Paint"
        return "Structure", "Paint"
    if j == 5:                                        # vidros laterais
        if in_door:
            return f"Glass_Door_{s}", "Glass"
        if QWIN_R < xm < QWIN_F:
            return f"Glass_Quarter_{s}", "Glass"
        if xm > DOOR_F:
            return "Structure", "Paint"
        return "Structure", "Plastic" if xm > QWIN_R else "Paint"
    if j == 6:                                        # moldura / colunas
        if in_door:
            return f"Door_{s}", "Plastic"
        return "Structure", "Paint"
    if xm > X_WS_TOP:
        return "Glass_Windshield", "Glass"
    if xm > X_ROOF_END:
        return "Structure", "Paint"
    if -1.68 < xm < -1.22:
        return "Glass_Rear", "Glass"
    return "Tailgate", "Paint"


def build_shell():
    xs = stations()
    rows = [section(x) for x in xs]
    panels = {}

    def add(panel, mat, pts):
        data = panels.setdefault(panel, {"verts": [], "index": {}, "faces": [], "mats": []})
        face = []
        for p in pts:
            key = tuple(round(c, 5) for c in p)
            if key not in data["index"]:
                data["index"][key] = len(data["verts"])
                data["verts"].append(key)
            if data["index"][key] not in face:
                face.append(data["index"][key])
        if len(face) >= 3:
            data["faces"].append(face)
            data["mats"].append(mat)

    for i in range(len(xs) - 1):
        xm = (xs[i] + xs[i + 1]) / 2
        for side in (1, -1):
            for j in range(len(rows[i]) - 1):
                panel, mat = classify(xm, j, side)
                quad = [(lean(xs[i], j), side * rows[i][j][0], rows[i][j][1]),
                        (lean(xs[i + 1], j), side * rows[i + 1][j][0], rows[i + 1][j][1]),
                        (lean(xs[i + 1], j + 1), side * rows[i + 1][j + 1][0], rows[i + 1][j + 1][1]),
                        (lean(xs[i], j + 1), side * rows[i][j + 1][0], rows[i][j + 1][1])]
                add(panel, mat, quad if side > 0 else quad[::-1])

    # tampas dianteira e traseira, fechadas em faixas horizontais
    for idx, x in ((0, X_NOSE), (-1, X_TAIL)):
        ring = rows[idx]
        for j in range(len(ring) - 1):
            (y0, z0), (y1, z1) = ring[j], ring[j + 1]
            if idx == 0:
                add("Structure", "Paint", [(x, -y0, z0), (x, y0, z0), (x, y1, z1), (x, -y1, z1)])
            else:
                add("Structure", "Paint", [(x, y0, z0), (x, -y0, z0), (x, -y1, z1), (x, y1, z1)])
    return panels


def make_panel(name, data, gap=0.0025, thickness=0.012):
    mats = sorted(set(data["mats"]), key=data["mats"].index)
    folder = "GolQ/Vidros" if name.startswith("Glass") else "GolQ/Carroceria"
    obj = sb.mesh_object(sb.PREFIX + name, data["verts"], data["faces"], folder, mats[0],
                         category="Vidros" if name.startswith("Glass") else "Carroceria")
    for m in mats[1:]:
        obj.data.materials.append(sb.material(m))
    for poly, m in zip(obj.data.polygons, data["mats"]):
        poly.material_index = mats.index(m)

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.normal_update()
    # normais para fora: o enrolamento ja e coerente, basta conferir o sentido
    outward = sum(f.normal.dot(f.calc_center_median() - _core(f.calc_center_median()))
                  * f.calc_area() for f in bm.faces)
    if outward < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.normal_update()
    if name != "Structure" and gap:
        moves = {}
        for v in bm.verts:
            if v.is_boundary:
                neigh = [f.calc_center_median() for f in v.link_faces]
                target = sum(neigh, v.co * 0) / len(neigh)
                moves[v] = (target - v.co).normalized() * gap
        for v, d in moves.items():
            v.co += d
    # espessura para dentro (casca fechada)
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=thickness if not
                       name.startswith("Glass") else 0.005)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    sb.finish_mesh(obj, recalc=False)
    return obj


def _core(p):
    """Ponto interno de referencia para orientar normais."""
    from mathutils import Vector
    return Vector((max(-1.4, min(1.4, p.x)), 0.0, 0.55))


def seal(name, data, radius=0.0085):
    """Borracha: tubo ao longo do contorno de cada vidro."""
    count = {}
    for face in data["faces"]:
        for a, b in zip(face, face[1:] + face[:1]):
            key = (min(a, b), max(a, b))
            count[key] = count.get(key, 0) + 1
    verts, faces, sides = [], [], 8
    for (a, b), n in count.items():
        if n != 1:
            continue
        p, q = Vector(data["verts"][a]), Vector(data["verts"][b])
        axis = (q - p).normalized()
        u = axis.orthogonal().normalized()
        v = axis.cross(u)
        p, q = p - axis * radius * 0.6, q + axis * radius * 0.6      # cobre as juntas
        base = len(verts)
        for end in (p, q):
            verts += [end + (u * math.cos(2 * math.pi * k / sides)
                             + v * math.sin(2 * math.pi * k / sides)) * radius for k in range(sides)]
        faces += [[base + k, base + (k + 1) % sides, base + sides + (k + 1) % sides,
                   base + sides + k] for k in range(sides)]
        faces += [[base + k for k in range(sides)][::-1], [base + sides + k for k in range(sides)]]
    return sb.mesh_object(sb.PREFIX + name, verts, faces, "GolQ/Vidros", "Rubber",
                          category="Vidros")


def build_liners():
    """Caixas de roda, assoalho e parede corta-fogo (fazem parte da estrutura)."""
    out = []
    for n, axle in (("F", FRONT_AXLE), ("R", REAR_AXLE)):
        for side, s in ((1, "L"), (-1, "R")):
            verts, faces = [], []
            r = ARCH_R + 0.002
            for i in range(17):
                a = math.radians(2 + 176 * i / 16)
                for y in (0.50, HALF_W - 0.035):
                    verts.append((axle + r * math.cos(a), side * y, WHEEL_R + r * math.sin(a)))
            for i in range(16):
                a = i * 2
                faces.append([a, a + 1, a + 3, a + 2])
            faces.append([i * 2 for i in range(17)])          # fundo da caixa
            out.append(sb.mesh_object(f"liner_{n}{s}", verts, faces, "GolQ/Carroceria",
                                      "Plastic"))
    floor_x = [(X_COWL, REAR_AXLE + ARCH_R + 0.01)]
    for x1, x0 in floor_x:
        out.append(sb.box("floor", ((x0 + x1) / 2, 0, 0.245), (x1 - x0, 1.46, 0.02),
                          "GolQ/Carroceria", "Plastic"))
    out.append(sb.box("floor_rear", (-1.20, 0, 0.42), (0.75, 0.96, 0.02),
                      "GolQ/Carroceria", "Plastic"))
    out.append(sb.box("firewall", (X_COWL + 0.02, 0, 0.55), (0.02, 0.98, 0.60),
                      "GolQ/Carroceria", "Plastic"))
    return out


def build_body():
    panels = build_shell()
    objs = {name: make_panel(name, data) for name, data in panels.items()}
    sb.join([objs["Structure"]] + build_liners(), sb.PREFIX + "Structure")

    pivots = {
        "Hood": (X_COWL, 0, belt(X_COWL) + 0.045),
        "Tailgate": (X_ROOF_END, 0, HEIGHT - 0.04),
        "Door_L": (DOOR_F, HALF_W - 0.02, 0.60),
        "Door_R": (DOOR_F, -(HALF_W - 0.02), 0.60),
    }
    for name, p in pivots.items():
        sb.set_origin(objs[name], p)
    for child, parent in (("Glass_Door_L", "Door_L"), ("Glass_Door_R", "Door_R"),
                          ("Glass_Rear", "Tailgate")):
        sb.parent_keep(objs[child], objs[parent])
    for name, data in panels.items():
        if not name.startswith("Glass"):
            continue
        ring = seal(name.replace("Glass", "Seal"), data)
        parent = {"Glass_Door_L": "Door_L", "Glass_Door_R": "Door_R", "Glass_Rear": "Tailgate"}
        if name in parent:
            sb.parent_keep(ring, objs[parent[name]])
    return objs

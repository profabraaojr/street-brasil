"""Rodas parametricas: aro, pneu, cubo, freio e pinca. Eixo de rotacao = Y,
face externa em +Y. Parametros: diametro (pol), largura (mm) e perfil (%)."""
import math

import bpy

import sb_common as sb
import gol_body as body

# estilos com medida propria: (aro, largura, perfil); os demais usam 13"
FIT = {"Snowflake": (14, 185, 60), "Mesh": (17, 195, 40), "SixSpoke": (17, 195, 40),
       "Disc": (15, 195, 45), "DeepDish": (16, 215, 40)}


def fit(style):
    return FIT.get(style, (13, 175, 70))


# estilo: raios, largura no cubo, largura na borda (rad), profundidade do cubo, material
STYLES = {
    "Snowflake":   {"n": 18, "w0": 0.50, "w1": 0.46, "dish": -0.006, "mat": "Aluminium"},
    "Mesh":        {"n": 12, "w0": 0.16, "w1": 0.14, "dish": -0.020, "mat": "Aluminium",
                    "twist": 0.42},
    "SixSpoke":    {"n": 6,  "w0": 0.42, "w1": 0.46, "dish": -0.016, "mat": "Aluminium"},
    "Disc":        {"n": 3,  "w0": 1.00, "w1": 1.00, "dish": -0.006, "mat": "PaintPearl"},
    "DeepDish":    {"n": 10, "w0": 0.30, "w1": 0.24, "dish": -0.014, "mat": "Steel",
                    "face": 0.02},
    "Classic":     {"n": 8,  "w0": 0.52, "w1": 0.50, "dish": -0.004, "mat": "Steel"},
    "Sport5":      {"n": 5,  "w0": 0.42, "w1": 0.34, "dish": -0.012, "mat": "Aluminium"},
    "Multispoke":  {"n": 16, "w0": 0.16, "w1": 0.12, "dish": -0.010, "mat": "Aluminium"},
    "Concave":     {"n": 6,  "w0": 0.34, "w1": 0.28, "dish": -0.055, "mat": "Aluminium"},
    "Competition": {"n": 12, "w0": 0.20, "w1": 0.14, "dish": -0.028, "mat": "CarbonFiber"},
    "Retro":       {"n": 4,  "w0": 0.95, "w1": 0.55, "dish": -0.030, "mat": "Aluminium"},
}


def sizes(rim_in, width_mm, aspect):
    rim_r = rim_in * 0.0254 / 2
    width = width_mm / 1000
    return rim_r, width, rim_r + width * aspect / 100


def tire(name, rim_in=13, width_mm=175, aspect=70, path="Rodas", seg=56):
    rim_r, w, r = sizes(rim_in, width_mm, aspect)
    h, hw = r - rim_r, w / 2
    prof = [(-hw * 0.82, rim_r), (-hw * 0.97, rim_r + h * 0.25), (-hw, rim_r + h * 0.55),
            (-hw * 0.93, r - h * 0.14), (-hw * 0.78, r - 0.004), (-hw * 0.66, r)]
    for c in (-0.36, 0.0, 0.36):                     # tres sulcos
        prof += [(hw * (c - 0.07), r), (hw * (c - 0.045), r - 0.007),
                 (hw * (c + 0.045), r - 0.007), (hw * (c + 0.07), r)]
    prof += [(hw * 0.66, r), (hw * 0.78, r - 0.004), (hw * 0.93, r - h * 0.14),
             (hw, rim_r + h * 0.55), (hw * 0.97, rim_r + h * 0.25), (hw * 0.82, rim_r)]
    return sb.lathe(name, prof, seg, path, "Rubber", category="Pneus")


def rim(name, style, rim_in=13, width_mm=175, path="Rodas", seg=56):
    st = STYLES[style]
    rim_r, w, _ = sizes(rim_in, width_mm, 0)
    face = w * st.get("face", 0.36)
    barrel = [(-w * 0.42, rim_r + 0.008), (-w * 0.38, rim_r - 0.004), (face, rim_r - 0.004),
              (w * 0.42, rim_r + 0.010), (w * 0.44, rim_r - 0.002), (face, rim_r - 0.022),
              (-w * 0.38, rim_r - 0.022), (-w * 0.44, rim_r - 0.004)]
    parts = [sb.lathe("barrel", barrel, seg, path, st["mat"])]
    hub_r, out_r = 0.062, rim_r - 0.016
    dish = st["dish"]
    twist = st.get("twist", 0)
    spokes = [(k, s) for k in range(st["n"]) for s in ((1, -1) if twist else (0,))]
    for k, sense in spokes:
        a = 2 * math.pi * k / st["n"]
        verts, faces = [], []
        steps = 6
        for i in range(steps + 1):
            t = i / steps
            r = hub_r - 0.012 + (out_r - hub_r + 0.012) * t
            half = (st["w0"] + (st["w1"] - st["w0"]) * t) * math.pi / st["n"]
            y = face + dish * (1 - t) ** 1.5 - 0.008 * t
            for da, dy in ((-half, 0), (half, 0), (half, -0.018), (-half, -0.018)):
                b = a + da + sense * twist * t
                verts.append((r * math.cos(b), y + dy - 0.004 * (sense < 0),
                              r * math.sin(b)))
        for i in range(steps):
            for j in range(4):
                p, q = i * 4 + j, i * 4 + (j + 1) % 4
                faces.append([p, q, q + 4, p + 4])
        faces += [[0, 1, 2, 3], [steps * 4 + j for j in range(4)]]
        parts.append(sb.mesh_object("spoke", verts, faces, path, st["mat"], smooth=True))
    cy = face + dish
    parts.append(sb.lathe("center", [(cy - 0.024, 0.022), (cy - 0.024, 0.066),
                                     (cy, 0.066), (cy, 0.022)], seg, path, st["mat"]))
    cap = "Chrome" if style in ("Classic", "Disc") else "Plastic"
    parts.append(sb.lathe("cap", [(cy - 0.006, 0.001), (cy - 0.006, 0.034), (cy + 0.008, 0.030),
                                  (cy + 0.014, 0.001)], 32, path, cap))
    for k in range(4):                                  # 4 porcas (furacao 4x100)
        a = math.pi / 4 + math.pi / 2 * k
        nut = sb.lathe("nut", [(-0.006, 0.001), (-0.006, 0.009), (0.008, 0.008),
                               (0.008, 0.001)], 6, path, "Chrome",
                       center=(0.049 * math.cos(a), cy + 0.002, 0.049 * math.sin(a)))
        parts.append(nut)
    obj = sb.join(parts, name)
    sb.set_origin(obj, (0, 0, 0))
    obj["sb_category"] = "Aros"
    return obj


def hub(name, path="Rodas"):
    o = sb.lathe(name, [(-0.085, 0.02), (-0.085, 0.052), (-0.02, 0.052), (-0.02, 0.072),
                        (0.0, 0.072), (0.0, 0.02)], 32, path, "Steel", category="Cubos")
    return o


def brake_disc(name, path="Rodas"):
    return sb.lathe(name, [(-0.050, 0.05), (-0.050, 0.120), (-0.030, 0.120), (-0.030, 0.05)],
                    48, path, "Steel", category="Freios")


def brake_drum(name, path="Rodas"):
    return sb.lathe(name, [(-0.085, 0.05), (-0.085, 0.108), (-0.025, 0.108), (-0.025, 0.05)],
                    48, path, "Steel", category="Freios")


def caliper(name, path="Rodas"):
    verts, faces = [], []
    n = 10
    for i in range(n + 1):
        a = math.radians(140 + 80 * i / n)
        for r, y in ((0.080, -0.066), (0.136, -0.066), (0.136, -0.016), (0.080, -0.016)):
            verts.append((r * math.cos(a), y, r * math.sin(a)))
    for i in range(n):
        for j in range(4):
            p, q = i * 4 + j, i * 4 + (j + 1) % 4
            faces.append([p, q, q + 4, p + 4])
    faces += [[0, 1, 2, 3], [n * 4 + j for j in range(4)]]
    return sb.mesh_object(name, verts, faces, path, "Aluminium", smooth=True, category="Pincas")


def build_wheels():
    """Monta o conjunto de serie nos 4 cantos e cria o catalogo de estilos."""
    spec = body.TIRE
    size = (spec["rim_in"], spec["width_mm"], spec["aspect"])
    tag_size = f"{size[1]}_{size[2]}R{size[0]}"
    path = "GolQ/Rodas"
    base = {
        "Rim": rim(sb.PREFIX + "Rim_Snowflake14", "Snowflake", size[0], size[1], path),
        "Tire": tire(sb.PREFIX + "Tire_" + tag_size, *size, path=path),
        "Hub": hub(sb.PREFIX + "Hub", path),
        "Disc": brake_disc(sb.PREFIX + "BrakeDisc", path),
        "Drum": brake_drum(sb.PREFIX + "BrakeDrum", path),
        "Caliper": caliper(sb.PREFIX + "Caliper", path),
    }
    corners = {
        "FL": (body.FRONT_AXLE, sb.SPEC["track_front"]["value"] / 2, 1),
        "FR": (body.FRONT_AXLE, -sb.SPEC["track_front"]["value"] / 2, -1),
        "RL": (body.REAR_AXLE, sb.SPEC["track_rear"]["value"] / 2, 1),
        "RR": (body.REAR_AXLE, -sb.SPEC["track_rear"]["value"] / 2, -1),
    }
    for tag, (x, y, side) in corners.items():
        empty = sb.socket(f"Wheel_{tag}", (x, y, body.WHEEL_R), accepts="Wheel")
        keys = ["Rim", "Tire", "Hub"] + (["Disc", "Caliper"] if tag[0] == "F" else ["Drum"])
        for key in keys:
            o = base[key].copy()                    # instancia: mesma malha
            sb.link(o, path)
            o.name = f"INST_{key}_{tag}"
            o.location = (x, y, body.WHEEL_R)
            o.rotation_euler = (0, 0, 0 if side > 0 else math.pi)
            sb.parent_keep(o, empty)
    for o in base.values():                          # originais = pecas-mestre
        o.hide_set(True)
        o.hide_render = True
    tires = {tag_size}
    for style in STYLES:
        if style == "Snowflake":
            continue
        rim_in, width, aspect = fit(style)
        extra = [rim(f"{sb.PREFIX}Rim_{style}{rim_in}", style, rim_in, width,
                     "GolQ/Catalogo_Rodas")]
        name = f"{width}_{aspect}R{rim_in}"
        if name not in tires:
            tires.add(name)
            extra.append(tire(f"{sb.PREFIX}Tire_{name}", rim_in, width, aspect,
                              "GolQ/Catalogo_Rodas"))
        for o in extra:
            o.hide_set(True)
            o.hide_render = True

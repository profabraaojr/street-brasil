"""Valida o .blend e reimporta cada FBX.  Uso: python validate.py [--selftest]
Sai com codigo 1 se houver erro."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Blender"))
import bpy
import bmesh
from mathutils import Vector

import sb_common as sb

BLEND = sb.GOL / "Blender" / "GolQuadrado.blend"
REQUIRED = """Structure Hood Tailgate Door_L Door_R Fender_L Fender_R Bumper_F Bumper_R Grille
Headlight_L Headlight_R TailLight_L TailLight_R BrakeLight_L BrakeLight_R TurnSignal_FL
TurnSignal_FR TurnSignal_RL TurnSignal_RR Mirror_L Mirror_R Glass_Windshield Glass_Rear
Glass_Door_L Glass_Door_R Glass_Quarter_L Glass_Quarter_R Seat_FL Seat_FR Seat_Rear Dashboard
SteeringWheel Console GearLever Rim_Snowflake14 Tire_185_60R14 Hub BrakeDisc BrakeDrum
Caliper""".split()
SOCKETS = """Hood Tailgate Door_L Door_R Bumper_F Bumper_R Grille Spoiler SideSkirts Exhaust
AirIntake AuxLamps Splitter FenderFlares RollCage Seat_FL Seat_FR SteeringWheel GearLever Wheel_FL Wheel_FR Wheel_RL Wheel_RR""".split()
NAME_RE = re.compile(r"^(SM_GolQ_[A-Za-z0-9_]+|INST_[A-Za-z]+_[FR][LR]|SOCKET_[A-Za-z_]+)$")


def check_scene():
    errors = []
    bpy.context.view_layer.update()
    objs = [o for o in bpy.context.scene.objects if o.type in {"MESH", "EMPTY"}]
    names = {o.name for o in objs}
    errors += [f"objeto ausente: {sb.PREFIX}{n}" for n in REQUIRED if sb.PREFIX + n not in names]
    errors += [f"ponto de instalacao ausente: SOCKET_{n}" for n in SOCKETS
               if f"SOCKET_{n}" not in names]
    seen = {}
    for o in objs:
        if not NAME_RE.match(o.name):
            errors.append(f"nomenclatura: {o.name}")
        if any(abs(s - 1) > 1e-4 for s in o.scale):
            errors.append(f"escala nao aplicada: {o.name} {tuple(round(s, 3) for s in o.scale)}")
        if o.type != "MESH":
            continue
        key = tuple(sorted(tuple(round(c, 4) for c in o.matrix_world @ v.co)
                           for v in o.data.vertices))
        if key in seen:
            errors.append(f"malha duplicada no mesmo lugar: {o.name} = {seen[key]}")
        seen[key] = o.name
        mats = o.data.materials
        if not mats or any(m is None or not m.name.startswith("M_SB_") for m in mats):
            errors.append(f"material ausente ou fora do padrao: {o.name}")
        if not o.data.uv_layers:
            errors.append(f"sem UV: {o.name}")
        bm = bmesh.new()
        bm.from_mesh(o.data)
        flipped = sum(1 for e in bm.edges if len(e.link_loops) == 2
                      and e.link_loops[0].vert == e.link_loops[1].vert)
        if flipped:
            errors.append(f"normais inconsistentes: {o.name} ({flipped} arestas)")
        if all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True) < 0:
            errors.append(f"normais invertidas (volume negativo): {o.name}")
        bm.free()
    errors += check_dimensions()
    return errors


def check_dimensions():
    """Compara o carro montado com a ficha (tolerancia de 25 mm)."""
    stock = [o for o in bpy.context.scene.objects if o.type == "MESH" and
             o.name.startswith((sb.PREFIX, "INST_")) and not o.hide_render]
    if not stock:
        return ["escala: nenhum objeto visivel para medir"]
    body = [o for o in stock if "Mirror" not in o.name]
    lo, hi = sb.world_bounds(body)
    measured = {"length": hi.x - lo.x, "width": hi.y - lo.y, "height": hi.z}
    w = {t: bpy.data.objects.get(f"SOCKET_Wheel_{t}") for t in ("FL", "RL")}
    if all(w.values()):
        measured["wheelbase"] = w["FL"].location.x - w["RL"].location.x
    out = []
    for key, value in measured.items():
        ref = sb.SPEC[key]["value"]
        print(f"  {key}: medido {value:.3f} m / ficha {ref} m")
        if abs(value - ref) > 0.025:
            out.append(f"escala/proporcao: {key} = {value:.3f} m (ficha {ref})")
    return out


def check_fbx():
    manifest = json.loads((sb.GOL / "Exports" / "manifest.json").read_text())
    errors = []
    for name, info in manifest["assets"].items():
        sb.reset_scene()
        path = sb.GOL / info["file"]
        if not path.exists():
            errors.append(f"FBX ausente: {info['file']}")
            continue
        bpy.ops.import_scene.fbx(filepath=str(path))
        bpy.context.view_layer.update()
        obj = bpy.data.objects.get(name)
        if obj is None:
            errors.append(f"{name}: objeto nao encontrado no FBX")
            continue
        lo, hi = sb.world_bounds([obj])
        size = [hi[i] - lo[i] for i in range(3)]
        if any(abs(a - b) > 0.002 for a, b in zip(size, info["size_m"])):
            errors.append(f"{name}: escala/eixos mudaram no FBX {[round(s, 3) for s in size]}"
                          f" != {info['size_m']}")
        hulls = sum(1 for o in bpy.data.objects if o.name.startswith("UCX_"))
        if hulls != info["collision_hulls"]:
            errors.append(f"{name}: colisoes {hulls} != {info['collision_hulls']}")
        if [m.name.split(".")[0] for m in obj.data.materials] != info["materials"]:
            errors.append(f"{name}: materiais diferentes no FBX")
        for level in (1, 2):
            if not (sb.GOL / "LODs" / f"{name}_LOD{level}.fbx").exists():
                errors.append(f"{name}: LOD{level} ausente")
    sb.reset_scene()
    bpy.ops.import_scene.fbx(filepath=str(sb.GOL / "Exports" / "SK_GolQ_Chassis.fbx"))
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    bones = {b.name for a in arms for b in a.data.bones}
    if bones != {"Root", "Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR"}:
        errors.append(f"chassi: ossos inesperados {sorted(bones)}")
    return errors, len(manifest["assets"])


def selftest():
    """Injeta um defeito de cada tipo e confere se a validacao o acusa."""
    def mesh(n):
        return bpy.data.objects[sb.PREFIX + n]

    def flip(n, partial):
        bm = bmesh.new()
        bm.from_mesh(mesh(n).data)
        faces = list(bm.faces)[: 3 if partial else len(bm.faces)]
        bmesh.ops.reverse_faces(bm, faces=faces)
        bm.to_mesh(mesh(n).data)
        bm.free()

    def duplicate():
        o = mesh("Hood").copy()
        o.data = o.data.copy()
        o.name = sb.PREFIX + "Hood_copy"
        bpy.context.scene.collection.objects.link(o)

    cases = {
        "objeto ausente": lambda: bpy.data.objects.remove(mesh("Grille")),
        "ponto de instalacao": lambda: bpy.data.objects.remove(bpy.data.objects["SOCKET_Hood"]),
        "nomenclatura": lambda: setattr(mesh("Hood"), "name", "capo final (2)"),
        "escala nao aplicada": lambda: setattr(mesh("Hood"), "scale", (100, 100, 100)),
        "duplicada": duplicate,
        "material": lambda: mesh("Hood").data.materials.clear(),
        "normais inconsistentes": lambda: flip("Seat_Rear", True),
        "normais invertidas": lambda: flip("Tire_185_60R14", False),
    }
    failed = 0
    for expected, inject in cases.items():
        bpy.ops.wm.open_mainfile(filepath=str(BLEND))
        inject()
        ok = any(expected in e for e in check_scene())
        failed += not ok
        print(f"SELFTEST {'ok   ' if ok else 'FALHA'} {expected}")
    sys.exit(1 if failed else 0)


def main():
    if "--selftest" in sys.argv:
        selftest()
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    scene_errors = check_scene()
    fbx_errors, count = check_fbx()
    errors = scene_errors + fbx_errors
    report = ["# Relatorio de validacao (Blender)", "",
              f"FBX reimportados: {count}", f"Erros: {len(errors)}", ""]
    report += [f"- {e}" for e in errors]
    report += ["", "Nao cobre: importacao na Unreal Engine, fisica, aparencia em jogo."]
    (sb.GOL / "Documentation" / "validation_report.md").write_text("\n".join(report) + "\n")
    print("\n".join(report))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()

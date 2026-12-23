"""Gera LODs, colisoes UCX, FBX por peca, chassi esqueletal, GLB, manifesto e
biblioteca de pecas a partir do GolQuadrado.blend.  Uso: python export_ue.py"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Blender"))
import bpy
import bmesh
from mathutils import Matrix, Vector

import sb_common as sb
import stages

EXPORTS = sb.GOL / "Exports"
LOD_DIR = sb.GOL / "LODs"
PARTS = sb.GOL / "Parts"
LOD_RATIOS = {1: 0.5, 2: 0.22}
LOD3_TRIS = 3000
COLLIDE = ("Structure", "Door_L", "Door_R", "Hood", "Tailgate", "Bumper_F", "Bumper_R",
           "Part_BumperFront_Sport", "Part_Hood_Scoop", "Part_Spoiler_Sport")
FBX = dict(use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
           axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE", add_leaf_bones=False,
           bake_anim=False, use_custom_props=True)


def select(objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]


def temp_copy(src, name):
    """Copia sem pai, na origem, com a malha nomeada como o asset."""
    o = src.copy()
    o.data = src.data.copy()
    sb.link(o, "Temp")
    o.parent = None
    o.matrix_world = Matrix.Identity(4)
    o.hide_render = False
    o.name = name
    o.data.name = name
    return o


def decimate(obj, ratio):
    select([obj])
    mod = obj.modifiers.new("d", "DECIMATE")
    mod.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=mod.name)


def hull(name, points):
    bm = bmesh.new()
    for p in points:
        bm.verts.new(p)
    res = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in res["geom_interior"]
                               if isinstance(v, bmesh.types.BMVert)], context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    sb.link(obj, "Temp")
    select([obj])
    decimate(obj, min(1.0, 60 / max(1, sb.tri_count(obj))))
    return obj


def collisions(obj, name):
    pts = [v.co.copy() for v in obj.data.vertices]
    if name.endswith("Structure"):        # duas cascas: parte baixa e cabine
        groups = [[p for p in pts if p.z <= 0.93], [p for p in pts if p.z >= 0.88]]
    else:
        groups = [pts]
    return [hull(f"UCX_{name}_{i:02d}", g) for i, g in enumerate(groups)]


def write_fbx(path, objs, types={"MESH"}):
    select(objs)
    bpy.ops.export_scene.fbx(filepath=str(path), object_types=types, **FBX)


def remove(objs):
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)


def masters():
    """Malhas unicas exportaveis (instancias INST_ ficam so no manifesto)."""
    return sorted((o for o in bpy.context.scene.objects
                   if o.type == "MESH" and o.name.startswith(sb.PREFIX)), key=lambda o: o.name)


def clean_dirs():
    for d in (EXPORTS, LOD_DIR, PARTS):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)


def bounds_local(obj):
    lo = [min(v.co[i] for v in obj.data.vertices) for i in range(3)]
    hi = [max(v.co[i] for v in obj.data.vertices) for i in range(3)]
    return [round(h - l, 4) for l, h in zip(lo, hi)]


def is_custom(name):
    short = name.removeprefix(sb.PREFIX)
    if short.startswith("Tire_"):
        return short != "Tire_185_60R14"
    return "Part_" in short or (short.startswith("Rim_") and short != "Rim_Snowflake14")


def socket_of(name):
    short = name.removeprefix(sb.PREFIX)
    table = {"Hood": "Hood", "Tailgate": "Tailgate", "Door_L": "Door_L", "Door_R": "Door_R",
             "Bumper_F": "Bumper_F", "Bumper_R": "Bumper_R", "Grille": "Grille",
             "Exhaust_Stock": "Exhaust", "Seat_FL": "Seat_FL", "Seat_FR": "Seat_FR",
             "SteeringWheel": "SteeringWheel", "GearLever": "GearLever",
             "Part_Spoiler_Sport": "Spoiler", "Part_SideSkirts_Sport": "SideSkirts",
             "Part_BumperFront_Sport": "Bumper_F", "Part_Hood_Scoop": "Hood",
             "Part_Exhaust_Sport": "Exhaust", "Part_AirIntake_Cowl": "AirIntake",
             "Part_AuxRound": "AuxLamps", "Part_FrontSplitter": "Splitter",
             "Part_FenderFlares_Wide": "FenderFlares", "Part_Wing_Race": "Spoiler",
             "Part_RollCage": "RollCage", "Part_Exhaust_Dual": "Exhaust"}
    if short.startswith(("Rim_", "Tire_")):
        return "Wheel_*"
    return table.get(short)


REQUIRES = {"Part_Spoiler_Sport": "tampa traseira de serie instalada",
            "Part_SideSkirts_Sport": "altura de suspensao minima a definir em teste",
            "Part_BumperFront_Sport": "remover para-choque de serie; oculta AuxLight_L/R",
            "Part_Hood_Scoop": "remover capo de serie",
            "Part_Exhaust_Sport": "remover escapamento de serie"}


UNLOCK = {name: level for level, cfg in sorted(stages.STAGES.items(), reverse=True)
          for name in cfg["parts"] + cfg["rims"]}
UNLOCK.update({"Rim_Sport513": 1, "Rim_Multispoke13": 1, "Rim_Retro13": 1, "Rim_Disc15": 1,
               "Rim_Concave13": 2, "Rim_Competition13": 3, "Part_Exhaust_Sport": 1,
               "Part_BumperFront_Sport": 2, "Part_AirIntake_Cowl": 2, "Part_Hood_Scoop": 3})


def export_skeletal():
    arm_data = bpy.data.armatures.new("Armature")
    arm = bpy.data.objects.new("Armature", arm_data)     # nome evita osso extra na UE
    sb.link(arm, "Temp")
    select([arm])
    bpy.ops.object.mode_set(mode="EDIT")
    root = arm_data.edit_bones.new("Root")
    root.head, root.tail = (0, 0, 0), (0, 0, 0.2)
    for tag in ("FL", "FR", "RL", "RR"):
        head = bpy.data.objects[f"SOCKET_Wheel_{tag}"].location
        bone = arm_data.edit_bones.new(f"Wheel_{tag}")
        bone.head, bone.tail, bone.parent = head, head + Vector((0, 0, 0.1)), root
    bpy.ops.object.mode_set(mode="OBJECT")
    mesh = temp_copy(bpy.data.objects[sb.PREFIX + "Structure"], "SK_GolQ_Chassis")
    mesh.vertex_groups.new(name="Root").add(range(len(mesh.data.vertices)), 1.0, "REPLACE")
    mesh.modifiers.new("a", "ARMATURE").object = arm
    mesh.parent = arm
    write_fbx(EXPORTS / "SK_GolQ_Chassis.fbx", [arm, mesh], {"ARMATURE", "MESH"})
    remove([mesh, arm])


def export_lod3(objs):
    """Malha unica para trafego distante: exterior de serie + rodas."""
    skip = ("Part_", "Seat", "Dashboard", "Steering", "Console", "GearLever", "DoorCard",
            "Rim_", "Tire_", "Hub", "Brake", "Caliper", "Wipers", "Handle", "Seal_", "TailRibs", "Antenna", "FuelCap")
    bpy.context.view_layer.update()
    copies = []
    for o in objs:
        if not any(k in o.name for k in skip):
            c = temp_copy(o, "t")
            c.matrix_world = o.matrix_world
            copies.append(c)
    for o in bpy.context.scene.objects:
        if o.name.startswith(("INST_Tire", "INST_Rim")):
            c = temp_copy(o, "t")
            c.matrix_world = o.matrix_world
            decimate(c, 0.08)
            copies.append(c)
    merged = sb.join(copies, "SM_GolQ_Traffic_LOD3")
    select([merged])
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    decimate(merged, min(1.0, LOD3_TRIS / sb.tri_count(merged)))
    write_fbx(LOD_DIR / "SM_GolQ_Traffic_LOD3.fbx", [merged])
    tris = sb.tri_count(merged)
    remove([merged])
    return tris


def export_glb():
    shown = [o for o in bpy.context.scene.objects
             if o.type == "MESH" and not o.hide_get() and not o.name.startswith("UCX_")]
    select(shown)
    bpy.ops.export_scene.gltf(filepath=str(EXPORTS / "GolQuadrado_montado.glb"),
                              use_selection=True, export_format="GLB")


def main():
    bpy.ops.wm.open_mainfile(filepath=str(sb.GOL / "Blender" / "GolQuadrado.blend"))
    clean_dirs()
    export_glb()                                   # antes de revelar ocultos
    bpy.context.view_layer.update()
    objs = masters()
    manifest = {"vehicle": "gol_quadrado", "units": "m", "axes": "+X frente, +Y esquerda, +Z cima",
                "assets": {}, "sockets": {}, "wheels": {}, "traffic_lod3": None}
    library = []
    for o in bpy.context.scene.objects:
        if o.name.startswith("SOCKET_"):
            manifest["sockets"][o.name[7:]] = {
                "location": [round(c, 4) for c in o.matrix_world.translation],
                "accepts": o.get("sb_accepts", "")}
        elif o.name.startswith("INST_"):
            _, key, tag = o.name.split("_")
            manifest["wheels"].setdefault(tag, []).append(
                {"asset": o.data.name, "yaw_deg": 180 if tag.endswith("R") else 0})
    for src in objs:
        name, short = src.name, src.name.removeprefix(sb.PREFIX)
        obj = temp_copy(src, name + "__tmp")
        src.name, src.data.name = name + "__src", name + "__src"
        obj.name, obj.data.name = name, name
        ucx = collisions(obj, name) if short in COLLIDE else []
        folder = PARTS if is_custom(short) else EXPORTS
        write_fbx(folder / f"{name}.fbx", [obj] + ucx)
        lods = [sb.tri_count(obj)]
        for level, ratio in LOD_RATIOS.items():
            lod = temp_copy(obj, f"{name}_LOD{level}")
            if sb.tri_count(lod) > 80:
                decimate(lod, ratio)
            write_fbx(LOD_DIR / f"{name}_LOD{level}.fbx", [lod])
            lods.append(sb.tri_count(lod))
            remove([lod])
        entry = {
            "file": str((folder / f"{name}.fbx").relative_to(sb.GOL)),
            "category": src.get("sb_category", ""),
            "parent": src.parent.name if src.parent and src.parent.type == "MESH" else None,
            "socket": socket_of(name),
            "location": [round(c, 4) for c in src.matrix_world.translation],
            "size_m": bounds_local(obj),
            "materials": [m.name for m in obj.data.materials],
            "collision_hulls": len(ucx), "triangles_lod0_1_2": lods,
            "default": not is_custom(short),
        }
        manifest["assets"][name] = entry
        library.append({
            "id": "golq." + short.lower(), "category": entry["category"],
            "compatibility": ["gol_quadrado"], "dimensions_m": entry["size_m"],
            "install_point": entry["socket"], "materials": entry["materials"],
            "visual_options": {"paint": ["Paint", "PaintMetallic", "PaintPearl", "CarbonFiber"]}
            if "M_SB_Paint" in entry["materials"] else {},
            "requirements": REQUIRES.get(short, ""), "file": entry["file"],
            "stock": entry["default"], "unlock_stage": UNLOCK.get(short, 0 if entry["default"] else 1)})
        remove([obj] + ucx)
        src.name, src.data.name = name, name
    manifest["traffic_lod3"] = {"file": "LODs/SM_GolQ_Traffic_LOD3.fbx",
                                "triangles": export_lod3(objs)}
    export_skeletal()
    (EXPORTS / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False))
    (PARTS / "parts_library.json").write_text(json.dumps(
        {"stages": stages.STAGES, "parts": library}, indent=2, ensure_ascii=False))
    total = [sum(a["triangles_lod0_1_2"][i] for a in manifest["assets"].values()
                 if a["default"]) for i in range(3)]
    print("assets:", len(manifest["assets"]), "tris LOD0/1/2 (serie, sem instancias):", total,
          "LOD3:", manifest["traffic_lod3"]["triangles"])


if __name__ == "__main__":
    main()

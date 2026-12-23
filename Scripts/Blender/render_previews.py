"""Renderiza vistas de revisao (Cycles CPU). Uso: python render_previews.py [vista...]"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bpy
from mathutils import Vector

import sb_common as sb
import wheels
import stages

OUT = sb.GOL / "Documentation" / "previews"
# nome: (posicao da camera, alvo, lente, escala ortografica)
VIEWS = {
    "frente_34": ((5.0, 3.4, 2.1), (0.1, 0, 0.62), 70, None),
    "traseira_34": ((-5.0, -3.4, 2.1), (-0.1, 0, 0.62), 70, None),
    "lateral": ((0, 8, 0.70), (0, 0, 0.70), 50, 4.3),
    "frente": ((8, 0, 0.70), (0, 0, 0.70), 50, 2.3),
    "traseira": ((-8, 0, 0.70), (0, 0, 0.70), 50, 2.3),
    "interior": ((-2.1, 2.0, 2.9), (0.05, 0, 0.55), 55, None),
}


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def studio():
    scene = bpy.context.scene
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.55, 0.57, 0.60, 1)
    bg.inputs["Strength"].default_value = 0.65
    floor = sb.box("floor_studio", (0, 0, -0.002), (60, 60, 0.002), "Studio", "Aluminium")
    mat = bpy.data.materials.new("studio_floor")
    mat.use_nodes = True
    p = mat.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0.30, 0.30, 0.31, 1)
    p.inputs["Roughness"].default_value = 0.75
    floor.data.materials[0] = mat
    for loc, energy, size in (((3, 4, 4), 170, 4), ((-4, -2, 3), 140, 3), ((2, -5, 2), 70, 2)):
        light = bpy.data.lights.new("a", "AREA")
        light.energy, light.size = energy, size
        o = bpy.data.objects.new("a", light)
        o.location = loc
        aim(o, (0, 0, 0.5))
        sb.link(o, "Studio")
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sb.link(cam, "Studio")
    scene.camera = cam
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 40
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1400, 800
    scene.view_settings.view_transform = "AgX"
    return cam


def render(cam, name, pos, target, lens, ortho):
    cam.location = pos
    aim(cam, target)
    cam.data.type = "ORTHO" if ortho else "PERSP"
    cam.data.lens = lens
    if ortho:
        cam.data.ortho_scale = ortho
    bpy.context.scene.render.filepath = str(OUT / f"{name}.png")
    bpy.ops.render.render(write_still=True)


def main():
    bpy.ops.wm.open_mainfile(filepath=str(sb.GOL / "Blender" / "GolQuadrado.blend"))
    cam = studio()
    wanted = sys.argv[1:] or list(VIEWS)
    for name in wanted:
        if name == "rodas":
            wheel_board(cam)
            continue
        if name.startswith("estagio"):
            stages.apply(int(name[7]))
            view = ((-4.6, -3.5, 1.7), (-0.1, 0, 0.62), 66, None) if name.endswith("t") else (
                (4.7, -3.5, 1.5), (0.05, 0, 0.60), 66, None)
            render(cam, name, *view)
            continue
        if name == "interior":
            for o in bpy.context.scene.objects:
                if any(k in o.name for k in ("Structure", "Glass", "Hood", "Tailgate")):
                    if "Part_" in o.name:
                        continue
                    o.hide_render = "Structure" not in o.name
            cut()
        render(cam, name, *VIEWS[name])


def wheel_board(cam):
    """Os seis estilos lado a lado, montados com o pneu de serie."""
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and o.name != "floor_studio":
            o.hide_render = True
    for i, style in enumerate(wheels.STYLES):
        x = ((i % 6) - 2.5) * -0.66
        z = 1.02 if i < 6 else 0.34
        rim_in, width, aspect = wheels.fit(style)
        tire = bpy.data.objects[f"{sb.PREFIX}Tire_{width}_{aspect}R{rim_in}"]
        for src in (tire, bpy.data.objects[f"{sb.PREFIX}Rim_{style}{rim_in}"]):
            o = src.copy()
            sb.link(o, "Studio")
            o.location, o.hide_render = (x, 0, z), False
    render(cam, "rodas", (0.0, 6, 0.68), (0, 0, 0.68), 50, 4.1)


def cut():
    """Remove o teto (so no render) para mostrar o interior."""
    cutter = sb.box("cutter", (-0.25, 0, 1.55), (2.6, 2.0, 1.1), "Studio", "Plastic")
    cutter.hide_render = True
    for part in ("Structure", "Door_L", "Door_R"):
        mod = bpy.data.objects[sb.PREFIX + part].modifiers.new("cut", "BOOLEAN")
        mod.operation, mod.object, mod.solver = "DIFFERENCE", cutter, "EXACT"


if __name__ == "__main__":
    main()

"""Gera o .blend editavel do Gol Quadrado.  Uso: python build_gol.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bpy

import sb_common as sb
import gol_body
import gol_parts
import wheels


def unwrap():
    done = set()
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or o.data.name in done:
            continue
        done.add(o.data.name)
        hidden, o_hide = o.hide_get(), o.hide_render
        o.hide_set(False)
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.01)
        bpy.ops.object.mode_set(mode="OBJECT")
        o.hide_set(hidden)


def main():
    sb.reset_scene()
    gol_body.build_body()
    wheels.build_wheels()
    gol_parts.build_all()
    for key in sb.MATERIALS:                 # biblioteca completa no .blend
        sb.material(key).use_fake_user = True
    unwrap()
    out = sb.GOL / "Blender" / "GolQuadrado.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print("salvo:", out)


if __name__ == "__main__":
    main()

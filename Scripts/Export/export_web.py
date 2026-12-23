"""Exporta o GLB e os estagios usados pelo jogo web.  Uso: python export_web.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Blender"))
import bpy

import sb_common as sb
import stages

OUT = sb.ROOT / "docs" / "assets"


def main():
    bpy.ops.wm.open_mainfile(filepath=str(sb.GOL / "Blender" / "GolQuadrado.blend"))
    OUT.mkdir(parents=True, exist_ok=True)
    used_rims = {f"{sb.PREFIX}Rim_{s}{r}" for s, _, r in (c["wheel"] for c in stages.STAGES.values())}
    used_parts = {sb.PREFIX + p for c in stages.STAGES.values() for p in c["parts"]}
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or not o.name.startswith(sb.PREFIX):
            continue                                  # INST_ sao recriadas no jogo
        if "Rim_" in o.name and o.name not in used_rims:
            continue
        if "Part_" in o.name and o.name not in used_parts:
            continue
        o.hide_set(False)
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(OUT / "gol.glb"), use_selection=True,
                              export_format="GLB", export_texcoords=False)
    data = {"spec": {k: sb.SPEC[k]["value"] for k in ("wheelbase", "track_front", "track_rear")},
            "axles": {"front": 1.165, "rear": 1.165 - sb.SPEC["wheelbase"]["value"]},
            "stages": stages.STAGES}
    (OUT / "gol.json").write_text(json.dumps(data, indent=1))
    print("glb:", (OUT / "gol.glb").stat().st_size // 1024, "KiB")


if __name__ == "__main__":
    main()

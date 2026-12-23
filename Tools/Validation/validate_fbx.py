"""Reimporta FBX no Blender e confere escala, nomes, materiais, UV e colisoes.
Uso: python validate_fbx.py <arquivo-ou-pasta> [--json saida.json]   (requer bpy)"""
import argparse
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def check(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(path))
    bpy.context.view_layer.update()
    errors = []
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("UCX_")]
    if not meshes:
        return {"file": str(path), "errors": ["nenhuma malha"], "size_m": None}
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    size = [round(max(p[i] for p in pts) - min(p[i] for p in pts), 4) for i in range(3)]
    if max(size) > 20 or max(size) < 0.005:
        errors.append(f"escala suspeita: {size} m")
    for o in meshes:
        if not o.name.startswith(("SM_", "SK_")):
            errors.append(f"nome fora do padrao: {o.name}")
        if not o.data.materials or any(m is None for m in o.data.materials):
            errors.append(f"material ausente: {o.name}")
        if "LOD" not in o.name and not o.data.uv_layers:
            errors.append(f"sem UV: {o.name}")
    for o in bpy.data.objects:
        if o.name.startswith("UCX_") and not any(o.name[4:].startswith(m.name) for m in meshes):
            errors.append(f"colisao sem malha correspondente: {o.name}")
    return {"file": str(path), "errors": errors, "size_m": size}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("target", type=Path)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    files = sorted(args.target.rglob("*.fbx")) if args.target.is_dir() else [args.target]
    results = [check(f) for f in files]
    bad = [r for r in results if r["errors"]]
    for r in bad:
        print(r["file"], r["errors"])
    print(f"{len(files)} FBX verificados, {len(bad)} com erro")
    if args.json:
        args.json.write_text(json.dumps(results, indent=1))
    sys.exit(1 if bad or not files else 0)


if __name__ == "__main__":
    main()

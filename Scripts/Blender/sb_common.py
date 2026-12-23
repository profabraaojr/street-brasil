"""Utilitarios do pipeline STREET BRASIL (Blender 4.2+ / bpy 5.0).

Convencao: +X = frente, +Y = esquerda (motorista), +Z = cima, 1 unidade = 1 m,
origem do veiculo no solo, no meio do comprimento.
"""
import json
import math
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
GOL = ROOT / "Assets" / "Vehicles" / "Gol_Quadrado"
SPEC = json.loads((GOL / "Documentation" / "spec.json").read_text())
PREFIX = "SM_GolQ_"

# nome: (cor base, metalico, rugosidade, clearcoat, transmissao, emissao)
MATERIALS = {
    "Paint":         ((0.45, 0.015, 0.015), 0.0, 0.35, 1.0, 0.0, 0.0),
    "PaintMetallic": ((0.25, 0.27, 0.30), 0.85, 0.35, 1.0, 0.0, 0.0),
    "PaintPearl":    ((0.75, 0.74, 0.70), 0.45, 0.25, 1.0, 0.0, 0.0),
    "Glass":         ((0.20, 0.27, 0.28), 0.0, 0.03, 0.0, 0.92, 0.0),
    "Rubber":        ((0.012, 0.012, 0.012), 0.0, 0.85, 0.0, 0.0, 0.0),
    "Plastic":       ((0.022, 0.022, 0.024), 0.0, 0.55, 0.0, 0.0, 0.0),
    "Chrome":        ((0.80, 0.80, 0.82), 1.0, 0.06, 0.0, 0.0, 0.0),
    "Aluminium":     ((0.62, 0.63, 0.65), 1.0, 0.32, 0.0, 0.0, 0.0),
    "Steel":         ((0.28, 0.28, 0.29), 1.0, 0.42, 0.0, 0.0, 0.0),
    "CarbonFiber":   ((0.018, 0.018, 0.02), 0.35, 0.28, 1.0, 0.0, 0.0),
    "Leather":       ((0.035, 0.026, 0.022), 0.0, 0.45, 0.0, 0.0, 0.0),
    "Fabric":        ((0.07, 0.075, 0.085), 0.0, 0.95, 0.0, 0.0, 0.0),
    "LensClear":     ((0.75, 0.78, 0.80), 0.3, 0.08, 1.0, 0.0, 0.15),
    "LensRed":       ((0.45, 0.01, 0.01), 0.0, 0.10, 1.0, 0.0, 0.08),
    "LensAmber":     ((0.85, 0.28, 0.01), 0.0, 0.10, 1.0, 0.0, 0.08),
}


def material(key):
    name = f"M_SB_{key}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    color, metal, rough, coat, trans, emit = MATERIALS[key]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    values = {
        "Base Color": (*color, 1.0), "Metallic": metal, "Roughness": rough,
        "Coat Weight": coat, "Coat Roughness": 0.04,
        "Transmission Weight": trans, "Emission Color": (*color, 1.0),
        "Emission Strength": emit, "IOR": 1.45,
    }
    for socket, value in values.items():
        bsdf.inputs[socket].default_value = value
    mat.diffuse_color = (*color, 1.0)
    return mat


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0


def collection(path):
    """'GolQ/Carroceria' -> cria a hierarquia de colecoes e devolve a ultima."""
    parent = bpy.context.scene.collection
    for name in path.split("/"):
        col = bpy.data.collections.get(name)
        if col is None:
            col = bpy.data.collections.new(name)
            parent.children.link(col)
        parent = col
    return parent


def link(obj, path):
    collection(path).objects.link(obj)
    return obj


def mesh_object(name, verts, faces, path, mat, smooth=True, category=""):
    """Cria objeto a partir de vertices em coordenadas do veiculo."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v) for v in verts], [], faces)
    mesh.update()
    mesh.materials.append(material(mat))
    obj = bpy.data.objects.new(name, mesh)
    link(obj, path)
    finish_mesh(obj, smooth)
    obj["sb_category"] = category or path.split("/")[-1]
    return obj


def finish_mesh(obj, smooth=True, recalc=True):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    for poly in obj.data.polygons:
        poly.use_smooth = smooth
    if smooth:
        obj.data.set_sharp_from_angle(angle=math.radians(35))


def box(name, center, size, path, mat, bevel=0.0, rot=None, category="", segments=2):
    """Caixa (opcionalmente chanfrada) centrada em `center`."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, min(size) * 0.45),
                        segments=segments, profile=0.5, affect="EDGES")
    m = Matrix.Translation(center)
    if rot:
        m = m @ rot
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    verts = [v.co.copy() for v in bm.verts]
    bm.verts.index_update()
    faces = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return mesh_object(name, verts, faces, path, mat, category=category)


def prism(name, outline, y0, y1, path, mat, category="", bevel=0.0):
    """Extruda um contorno (x, z) ao longo de Y."""
    n = len(outline)
    verts = [(x, y0, z) for x, z in outline] + [(x, y1, z) for x, z in outline]
    faces = [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]
    faces += [list(range(n))[::-1], [i + n for i in range(n)]]
    obj = mesh_object(name, verts, faces, path, mat, category=category)
    if bevel:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2,
                        profile=0.5, affect="EDGES")
        bm.to_mesh(obj.data)
        bm.free()
        finish_mesh(obj)
    return obj


def lathe(name, profile, segments, path, mat, center=(0, 0, 0), closed=True,
          category=""):
    """Revolve um perfil [(y, raio)] em torno do eixo Y."""
    n = len(profile)
    verts, faces = [], []
    cx, cy, cz = center
    for s in range(segments):
        a = 2 * math.pi * s / segments
        verts += [(cx + r * math.cos(a), cy + y, cz + r * math.sin(a))
                  for y, r in profile]
    last = n if closed else n - 1
    for s in range(segments):
        t = (s + 1) % segments
        for i in range(last):
            j = (i + 1) % n
            faces.append([s * n + i, s * n + j, t * n + j, t * n + i])
    return mesh_object(name, verts, faces, path, mat, category=category)


def join(objs, name=None):
    """Une objetos preservando materiais (primeiro objeto e o ativo)."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    obj = objs[0]
    if name:
        obj.name = name
        obj.data.name = name
    return obj


def set_origin(obj, point):
    point = Vector(point)
    world = obj.location.copy()
    obj.data.transform(Matrix.Translation(world - point))
    obj.location = point


def parent_keep(child, parent):
    bpy.context.view_layer.update()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()


def socket(name, location, path="GolQ/Sockets", accepts=""):
    empty = bpy.data.objects.new(f"SOCKET_{name}", None)
    empty.empty_display_type = "ARROWS"
    empty.empty_display_size = 0.08
    empty.location = location
    empty["sb_accepts"] = accepts
    return link(empty, path)


def world_bounds(objs):
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi


def tri_count(obj):
    obj.data.calc_loop_triangles()
    return len(obj.data.loop_triangles)

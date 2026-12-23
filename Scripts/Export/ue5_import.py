"""Importa o Gol Quadrado na Unreal Engine 5 (Editor > Tools > Execute Python Script).

AINDA NAO EXECUTADO: escrito sem acesso a um editor da Unreal. Requer o plugin
"Python Editor Script Plugin". Ajuste REPO se o projeto copiar os arquivos.
"""
import json
import os

import unreal

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(REPO, "Assets", "Vehicles", "Gol_Quadrado")
DEST = "/Game/StreetBrasil/Vehicles/GolQuadrado"
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
MEL = unreal.MaterialEditingLibrary

# slot: (cor, metalico, rugosidade, material-base)
LOOK = {
    "M_SB_Paint": ((0.45, 0.015, 0.015), 0.0, 0.35, "M_CarPaint"),
    "M_SB_PaintMetallic": ((0.25, 0.27, 0.30), 0.85, 0.35, "M_CarPaint"),
    "M_SB_PaintPearl": ((0.75, 0.74, 0.70), 0.45, 0.25, "M_CarPaint"),
    "M_SB_Glass": ((0.20, 0.27, 0.28), 0.0, 0.03, "M_CarGlass"),
    "M_SB_Rubber": ((0.012, 0.012, 0.012), 0.0, 0.85, "M_Surface"),
    "M_SB_Plastic": ((0.022, 0.022, 0.024), 0.0, 0.55, "M_Surface"),
    "M_SB_Chrome": ((0.80, 0.80, 0.82), 1.0, 0.06, "M_Surface"),
    "M_SB_Aluminium": ((0.62, 0.63, 0.65), 1.0, 0.32, "M_Surface"),
    "M_SB_Steel": ((0.28, 0.28, 0.29), 1.0, 0.42, "M_Surface"),
    "M_SB_CarbonFiber": ((0.018, 0.018, 0.02), 0.35, 0.28, "M_CarPaint"),
    "M_SB_Leather": ((0.035, 0.026, 0.022), 0.0, 0.45, "M_Surface"),
    "M_SB_Fabric": ((0.07, 0.075, 0.085), 0.0, 0.95, "M_Surface"),
    "M_SB_LensClear": ((0.75, 0.78, 0.80), 0.3, 0.08, "M_Surface"),
    "M_SB_LensRed": ((0.45, 0.01, 0.01), 0.0, 0.10, "M_Surface"),
    "M_SB_LensAmber": ((0.85, 0.28, 0.01), 0.0, 0.10, "M_Surface"),
}


def ue_vec(p):
    """Blender (m, Y esquerda) -> Unreal (cm, Y direita). Conferir no editor."""
    return unreal.Vector(p[0] * 100, -p[1] * 100, p[2] * 100)


def parameter(mat, name, value, prop, y):
    cls = (unreal.MaterialExpressionVectorParameter if isinstance(value, unreal.LinearColor)
           else unreal.MaterialExpressionScalarParameter)
    node = MEL.create_material_expression(mat, cls, -400, y)
    node.set_editor_property("parameter_name", name)
    node.set_editor_property("default_value", value)
    MEL.connect_material_property(node, "", prop)


def master(name):
    path = f"{DEST}/Materials/{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return unreal.load_asset(path)
    mat = TOOLS.create_asset(name, f"{DEST}/Materials", unreal.Material,
                             unreal.MaterialFactoryNew())
    p = unreal.MaterialProperty
    if name == "M_CarPaint":
        mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_CLEAR_COAT)
    if name == "M_CarGlass":
        mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        mat.set_editor_property("translucency_lighting_mode",
                                unreal.TranslucencyLightingMode.TLM_SURFACE)
        parameter(mat, "Opacity", 0.35, p.MP_OPACITY, 500)
    parameter(mat, "BaseColor", unreal.LinearColor(0.5, 0.5, 0.5, 1), p.MP_BASE_COLOR, 0)
    parameter(mat, "Metallic", 0.0, p.MP_METALLIC, 200)
    parameter(mat, "Roughness", 0.5, p.MP_ROUGHNESS, 300)
    if name == "M_CarPaint":
        parameter(mat, "ClearCoat", 1.0, p.MP_CUSTOM_DATA0, 400)
        parameter(mat, "ClearCoatRoughness", 0.04, p.MP_CUSTOM_DATA1, 500)
    MEL.recompile_material(mat)
    return mat


def instances():
    out = {}
    for slot, (rgb, metal, rough, base) in LOOK.items():
        name = slot.replace("M_SB_", "MI_SB_")
        path = f"{DEST}/Materials/{name}"
        mi = (unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else
              TOOLS.create_asset(name, f"{DEST}/Materials", unreal.MaterialInstanceConstant,
                                 unreal.MaterialInstanceConstantFactoryNew()))
        MEL.set_material_instance_parent(mi, master(base))
        MEL.set_material_instance_vector_parameter_value(mi, "BaseColor",
                                                         unreal.LinearColor(*rgb, 1))
        MEL.set_material_instance_scalar_parameter_value(mi, "Metallic", metal)
        MEL.set_material_instance_scalar_parameter_value(mi, "Roughness", rough)
        out[slot] = mi
    return out


def import_fbx(filename, folder, skeletal=False):
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", skeletal)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH
                           if skeletal else unreal.FBXImportType.FBXIT_STATIC_MESH)
    if not skeletal:
        data = ui.get_editor_property("static_mesh_import_data")
        data.set_editor_property("combine_meshes", False)
        data.set_editor_property("auto_generate_collision", False)
    task = unreal.AssetImportTask()
    for key, value in (("filename", filename), ("destination_path", f"{DEST}/{folder}"),
                       ("automated", True), ("replace_existing", True), ("save", True),
                       ("options", ui)):
        task.set_editor_property(key, value)
    TOOLS.import_asset_tasks([task])
    paths = task.get_editor_property("imported_object_paths")
    return unreal.load_asset(paths[0]) if paths else None


def main():
    unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
    manifest = json.load(open(os.path.join(SRC, "Exports", "manifest.json"), encoding="utf-8"))
    mats = instances()
    smes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    problems, meshes = [], {}
    for name, info in manifest["assets"].items():
        folder = "Meshes" if info["default"] else "Parts"
        mesh = import_fbx(os.path.join(SRC, info["file"]), folder)
        if mesh is None:
            problems.append(f"{name}: falha na importacao")
            continue
        meshes[name] = mesh
        for i, slot in enumerate(mesh.get_editor_property("static_materials")):
            key = str(slot.get_editor_property("material_slot_name"))
            if key in mats:
                mesh.set_material(i, mats[key])
            else:
                problems.append(f"{name}: slot sem material ({key})")
        for level in (1, 2):
            lod = os.path.join(SRC, "LODs", f"{name}_LOD{level}.fbx")
            if smes.import_lod(mesh, level, lod) != level:
                problems.append(f"{name}: LOD{level} nao importado")
        box = mesh.get_bounding_box()
        size = sorted([box.max.x - box.min.x, box.max.y - box.min.y, box.max.z - box.min.z])
        expected = sorted(v * 100 for v in info["size_m"])
        if any(abs(a - b) > 1.0 for a, b in zip(size, expected)):
            problems.append(f"{name}: escala {size} != {expected} cm")
        unreal.EditorAssetLibrary.save_loaded_asset(mesh)

    # sockets de montagem na estrutura (posicoes relativas a origem do veiculo)
    body = meshes.get("SM_GolQ_Structure")
    if body:
        for name, info in manifest["sockets"].items():
            if body.find_socket(name):
                continue
            socket = unreal.StaticMeshSocket(body)
            socket.set_editor_property("socket_name", name)
            socket.set_editor_property("relative_location", ue_vec(info["location"]))
            body.add_socket(socket)
        unreal.EditorAssetLibrary.save_loaded_asset(body)

    import_fbx(os.path.join(SRC, "Exports", "SK_GolQ_Chassis.fbx"), "Chassis", skeletal=True)
    traffic = os.path.join(SRC, manifest["traffic_lod3"]["file"])
    import_fbx(traffic, "Traffic")

    # montagem no nivel aberto, para inspecao visual
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

    def place(asset, location, yaw=0, label=""):
        actor = actors.spawn_actor_from_object(meshes[asset], ue_vec(location),
                                               unreal.Rotator(roll=0, pitch=0, yaw=yaw))
        actor.set_actor_label(label or asset)
        actor.set_folder_path("GolQuadrado_Preview")

    for name, info in manifest["assets"].items():
        in_wheel = info["category"] in ("Aros", "Pneus", "Cubos", "Freios", "Pincas")
        if info["default"] and not in_wheel and name in meshes:
            place(name, info["location"])
    for tag, parts in manifest["wheels"].items():
        center = manifest["sockets"][f"Wheel_{tag}"]["location"]
        for part in parts:
            if part["asset"] in meshes:
                place(part["asset"], center, part["yaw_deg"], f"{part['asset']}_{tag}")

    for line in problems:
        unreal.log_error(line)
    unreal.log(f"STREET BRASIL: {len(meshes)} malhas importadas, {len(problems)} problemas")


main()

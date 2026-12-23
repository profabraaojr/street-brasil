"""Executado dentro do Unreal Editor: importa o cubo de calibracao e confere escala,
eixo, colisao e socket. Grava Project/Saved/SB_import_test.json."""
import json
import os

import unreal

PROJECT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
FBX = os.path.normpath(os.path.join(PROJECT, "..", "Blender", "Exports", "Test",
                                    "SM_Test_Calibration.fbx"))
result = {"ok": False, "checks": {}}
try:
    unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
    ui.get_editor_property("static_mesh_import_data").set_editor_property(
        "auto_generate_collision", False)
    task = unreal.AssetImportTask()
    for key, value in (("filename", FBX), ("destination_path", "/Game/StreetBrasil/Test"),
                       ("automated", True), ("replace_existing", True), ("save", True),
                       ("options", ui)):
        task.set_editor_property(key, value)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    mesh = unreal.load_asset(task.get_editor_property("imported_object_paths")[0])
    box = mesh.get_bounding_box()
    size = [box.max.x - box.min.x, box.max.y - box.min.y, box.max.z - box.min.z]
    result["size_cm"] = size
    result["checks"] = {
        "escala_100cm": abs(size[2] - 100) < 1 and abs(size[1] - 100) < 1,
        "seta_em_+X": abs(box.max.x - 90) < 1,
        "colisao_UCX": unreal.get_editor_subsystem(
            unreal.StaticMeshEditorSubsystem).get_simple_collision_count(mesh) == 1,
        "socket": mesh.find_socket("TEST_Top") is not None,
    }
    result["ok"] = all(result["checks"].values())
except Exception as error:  # o resultado precisa registrar qualquer falha
    result["error"] = str(error)
out = os.path.join(PROJECT, "Saved", "SB_import_test.json")
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)
unreal.log(f"SB import test: {result}")

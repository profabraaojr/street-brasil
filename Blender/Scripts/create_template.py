"""Cria o template automotivo e o modelo de calibracao.  Uso: python create_template.py
(ou dentro do Blender: blender -b -P create_template.py)"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Scripts" / "Blender"))
import bpy

import sb_common as sb

TEMPLATE = ROOT / "Blender" / "Templates" / "automotive_template.blend"
TEST_FBX = ROOT / "Blender" / "Exports" / "Test" / "SM_Test_Calibration.fbx"


def template():
    sb.reset_scene()
    for name in ("Carroceria", "Vidros", "Iluminacao", "Rodas", "Interior", "Personalizados",
                 "Sockets", "Colisoes", "LODs"):
        sb.collection(f"VEICULO/{name}")
    for key in sb.MATERIALS:
        sb.material(key).use_fake_user = True
    bpy.context.scene.unit_settings.length_unit = "METERS"
    TEMPLATE.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(TEMPLATE), compress=True)


def calibration():
    """Cubo de 1 m com seta para +X: confere escala, eixos, colisao e socket."""
    sb.reset_scene()
    cube = sb.box("SM_Test_Calibration", (0, 0, 0.5), (1, 1, 1), "Teste", "Plastic")
    arrow = sb.prism("seta", [(0.5, 0.4), (0.9, 0.5), (0.5, 0.6)], -0.05, 0.05, "Teste", "LensRed")
    mesh = sb.join([cube, arrow], "SM_Test_Calibration")
    bpy.context.view_layer.objects.active = mesh
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project()
    bpy.ops.object.mode_set(mode="OBJECT")
    hull = sb.box("UCX_SM_Test_Calibration_00", (0, 0, 0.5), (1, 1, 1), "Teste", "Plastic")
    socket = sb.socket("TEST_Top", (0, 0, 1.0), "Teste")
    socket.parent = mesh
    bpy.ops.object.select_all(action="DESELECT")
    for o in (mesh, hull, socket):
        o.select_set(True)
    TEST_FBX.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=str(TEST_FBX), use_selection=True, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", mesh_smooth_type="FACE", add_leaf_bones=False,
                             bake_anim=False, object_types={"MESH", "EMPTY"})


if __name__ == "__main__":
    template()
    calibration()
    print("template e modelo de teste criados")

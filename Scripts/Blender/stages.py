"""Estagios de evolucao do Gol. Estagio 0 = original de fabrica."""
import math

import bpy

import sb_common as sb

STAGES = {
    0: {"name": "original de fabrica", "ride_height_mm": 0, "track_extra_mm": 0,
        "wheel": ("Snowflake", "185_60R14", 14), "paint": (0.45, 0.012, 0.012),
        "parts": [], "rims": [], "hide": []},
    1: {"name": "rua", "ride_height_mm": -70, "track_extra_mm": 0,
        "wheel": ("SixSpoke", "195_40R17", 17), "paint": (0.16, 0.36, 0.34),
        "parts": ["Part_AuxRound"], "rims": ["Rim_SixSpoke17"], "hide": []},
    2: {"name": "preparacao", "ride_height_mm": -85, "track_extra_mm": 0,
        "wheel": ("Mesh", "195_40R17", 17), "paint": (0.012, 0.014, 0.025),
        "parts": ["Part_AuxRound", "Part_FrontSplitter", "Part_SideSkirts_Sport",
                  "Part_Spoiler_Sport", "Part_Exhaust_Sport"],
        "rims": ["Rim_Mesh17"], "hide": ["Exhaust_Stock"]},
    3: {"name": "competicao", "ride_height_mm": -95, "track_extra_mm": 90,
        "wheel": ("DeepDish", "215_40R16", 16), "paint": (0.004, 0.13, 0.055),
        "parts": ["Part_AuxRound", "Part_FrontSplitter", "Part_SideSkirts_Sport",
                  "Part_FenderFlares_Wide", "Part_Wing_Race", "Part_RollCage",
                  "Part_Exhaust_Dual"],
        "rims": ["Rim_DeepDish16"], "hide": ["Exhaust_Stock"]},
}


def apply(number):
    """Monta o estagio na cena aberta (usado nos renders de revisao)."""
    cfg = STAGES[number]
    scene = bpy.context.scene
    drop = cfg["ride_height_mm"] / 1000
    for o in scene.objects:
        if o.get("sb_base_z") is None:
            o["sb_base_z"] = o.location.z
        wheel = o.name.startswith(("INST_", "SOCKET_Wheel_"))
        if o.parent is None and not wheel and o.name.startswith((sb.PREFIX, "SOCKET_")):
            o.location.z = o["sb_base_z"] + drop
        if "Part_" in o.name:
            o.hide_render = o.name.removeprefix(sb.PREFIX) not in cfg["parts"]
        elif o.name == sb.PREFIX + "Exhaust_Stock":
            o.hide_render = "Exhaust_Stock" in cfg["hide"]

    style, size, rim_in = cfg["wheel"]
    rim = bpy.data.objects[f"{sb.PREFIX}Rim_{style}{rim_in}"]
    tire = bpy.data.objects[f"{sb.PREFIX}Tire_{size}"]
    width, rest = size.split("_")
    aspect = int(rest.split("R")[0])
    radius = rim_in * 0.0254 / 2 + int(width) * aspect / 100000
    bpy.context.view_layer.update()
    for tag in ("FL", "FR", "RL", "RR"):
        empty = bpy.data.objects[f"SOCKET_Wheel_{tag}"]
        side = 1 if tag.endswith("L") else -1
        axle = "track_front" if tag[0] == "F" else "track_rear"
        empty.location.y = side * (sb.SPEC[axle]["value"] + cfg["track_extra_mm"] / 1000) / 2
        empty.location.z = radius
        for key, src in (("Rim", rim), ("Tire", tire)):
            bpy.data.objects[f"INST_{key}_{tag}"].data = src.data

    paint = sb.material("Paint").node_tree.nodes["Principled BSDF"]
    paint.inputs["Base Color"].default_value = (*cfg["paint"], 1)

"""Matériaux officiels. Un matériau = un nom stable 'PV_<clé>'.

get_mat() réutilise toujours le matériau existant : on ne recrée jamais
une texture différente pour un même nom (continuité visuelle).
"""
import bpy
from .palette import PALETTE, hex_to_linear

EMISSIVE = {"window_glow": 2.2, "flame_tip": 4.0, "sparkle": 6.0, "marker": 3.0, "flame_body": 0.6}
GLOSSY = {"drop_body": 0.18, "mofu_eye": 0.12, "drop_shine": 0.2, "mush_red": 0.45}


def _principled(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    return nt, bsdf


def get_mat(key: str, color_hex: str | None = None):
    """Matériau standard depuis la palette (ou couleur hex explicite pour les variantes)."""
    name = f"PV_{key}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    hexv = color_hex or PALETTE[key]
    mat = bpy.data.materials.new(name)
    nt, bsdf = _principled(mat)
    col = hex_to_linear(hexv)
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Roughness"].default_value = GLOSSY.get(key, 0.85)
    if key in EMISSIVE:
        bsdf.inputs["Emission Color"].default_value = col
        bsdf.inputs["Emission Strength"].default_value = EMISSIVE[key]
    mat.diffuse_color = col
    mat["pv_hex"] = hexv
    return mat


def water_mat():
    """Eau animée : bruit 4D dont la coordonnée W avance avec le temps (keyframes linéaires)."""
    name = "PV_water"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    nt, bsdf = _principled(mat)
    bsdf.inputs["Roughness"].default_value = 0.12
    tex = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (0.9, 0.9, 0.9)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = 2.2
    noise.inputs["Detail"].default_value = 1.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"   # bandes nettes = look pixel
    els = ramp.color_ramp.elements
    els[0].position = 0.0
    els[0].color = hex_to_linear(PALETTE["water_deep"])
    els[1].position = 0.48
    els[1].color = hex_to_linear(PALETTE["water"])
    e = els.new(0.66)
    e.color = hex_to_linear(PALETTE["foam"])
    nt.links.new(tex.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    w = noise.inputs["W"]
    w.default_value = 0.0
    w.keyframe_insert("default_value", frame=1)
    w.default_value = 40.0
    w.keyframe_insert("default_value", frame=2401)
    _linearize(mat.node_tree)
    mat.diffuse_color = hex_to_linear(PALETTE["water"])
    return mat


def waterfall_mat():
    name = "PV_waterfall"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    nt, bsdf = _principled(mat)
    bsdf.inputs["Roughness"].default_value = 0.2
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (5.0, 5.0, 0.35)
    wave = nt.nodes.new("ShaderNodeTexNoise")       # stries verticales qui descendent
    wave.inputs["Scale"].default_value = 1.0
    wave.inputs["Detail"].default_value = 0.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].color = hex_to_linear(PALETTE["water"])
    ramp.color_ramp.elements[1].position = 0.56
    ramp.color_ramp.elements[1].color = hex_to_linear(PALETTE["foam"])
    # fondu vers le bas (la cascade se perd dans le ciel)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -7.0
    mr.inputs["From Max"].default_value = -1.0
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Alpha"])
    loc = mp.inputs["Location"]
    loc.default_value = (0, 0, 0)
    loc.keyframe_insert("default_value", index=2, frame=1)
    loc.default_value = (0, 0, 220.0)
    loc.keyframe_insert("default_value", index=2, frame=2401)
    _linearize(mat.node_tree)
    return mat


def holo_mat(key="holo"):
    """Matériau 'projet de construction' (hologramme). Élément TEMPORAIRE de mise en scène."""
    name = f"PV_{key}_hologram"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    nt, bsdf = _principled(mat)
    col = hex_to_linear(PALETTE[key])
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Emission Color"].default_value = col
    bsdf.inputs["Emission Strength"].default_value = 1.6
    bsdf.inputs["Alpha"].default_value = 0.55
    return mat


def _linearize(nt):
    if not nt.animation_data or not nt.animation_data.action:
        return
    act = nt.animation_data.action
    curves = []
    try:
        curves = list(act.fcurves)
    except AttributeError:   # Blender 5 : actions en couches
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    curves.extend(bag.fcurves)
    for fc in curves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
        fc.extrapolation = "LINEAR"

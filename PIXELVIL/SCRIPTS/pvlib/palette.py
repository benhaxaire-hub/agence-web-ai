"""PALETTE OFFICIELLE PIXELVIL — verrouillée.

Toute modification d'une valeur existante est INTERDITE (règle de continuité).
On peut seulement AJOUTER de nouvelles couleurs. validate_world.py compare
l'empreinte de cette palette avec WORLD/world_manifest.json.
"""
import hashlib
import json

PALETTE = {
    # Terrain
    "grass_1": "#7cc44e", "grass_2": "#6bb543", "grass_3": "#8ed15c", "grass_side": "#5fa83c",
    "soil": "#9a6334", "soil_dark": "#6e4526", "stone_under": "#5b5562",
    "dirt_path": "#c9a46a", "sand": "#ecd79b", "rock": "#9aa0a8", "rock_dark": "#727883",
    # Eau
    "water": "#3fb3ec", "water_deep": "#2386c9", "foam": "#e9fbff",
    # Bois / construction
    "wood_light": "#d29a5e", "wood": "#a8693b", "wood_dark": "#6f4426",
    "wood_old": "#8a7766", "wood_old_dark": "#5f5048", "roof_old": "#6e5f57",
    "stone_light": "#cfc8bb", "stone": "#a39d94", "roof_red": "#d65a4a", "roof_red_dark": "#b04438",
    "roof_blue": "#4b8fc9", "roof_blue_dark": "#3a73a6", "plaster": "#f3e6cc",
    "roof_moss": "#6f9a4e", "roof_moss_dark": "#587d3d",
    "window_glow": "#ffcf6b", "window_dark": "#2c2633", "metal": "#5d6470",
    "awning_white": "#fff6e8", "bread": "#e0a24e",
    # Végétation
    "leaf_1": "#4fae4b", "leaf_2": "#3f9443", "leaf_3": "#6cc35a",
    "pine_1": "#2f7f55", "pine_2": "#3c9963", "trunk": "#7a4b2a",
    "flower_pink": "#ff8fb4", "flower_yellow": "#ffd94f", "flower_white": "#fffaf0",
    "flower_purple": "#b69cf0", "flower_red": "#ff5d5d", "reed": "#8fae4a",
    # Mofus
    "mofu_eye": "#1d1a24", "mofu_eye_shine": "#ffffff", "mofu_cheek": "#ff9ab0",
    "mofu_mouth": "#5a2232", "mofu_feet": "#4a3a44",
    "mush_cream": "#fff1d8", "mush_red": "#e8483f", "mush_dot": "#fffaf2",
    "leaf_body": "#79d063", "leaf_body_dark": "#4f9e45",
    "pebble_body": "#a7adb8", "pebble_moss": "#7cbc52",
    "flame_body": "#ff8a3d", "flame_tip": "#ffd54a",
    "drop_body": "#5cc2ff", "drop_shine": "#d9f3ff",
    # Effets
    "accessory_1": "#ff6b8b", "accessory_2": "#ffd166", "accessory_3": "#7bdff2", "accessory_4": "#b28dff",
    "holo": "#8eeaff", "holo_gold": "#ffe27a", "sparkle": "#fff3a8", "marker": "#fff0b0",
}

# Variantes de couleur autorisées par espèce (index -> clé de palette ou hex ajouté ci-dessous)
SPECIES_VARIANTS = {
    "champignon": ["#e8483f", "#4f8fe8", "#a463e0", "#f2b33d", "#ff7fb0"],
    "feuille": ["#79d063", "#a6d84a", "#4fc29a", "#d9b84a", "#e0884a"],
    "caillou": ["#a7adb8", "#c2b49c", "#8e98a8", "#b9a3a3", "#9fb0a0"],
    "flamme": ["#ff8a3d", "#ff5f4a", "#ffb43d", "#ff6fa0", "#8f7bff"],
    "goutte": ["#5cc2ff", "#5ce0d0", "#7f9cff", "#b07fff", "#5cffb0"],
}


def hex_to_linear(h: str, alpha: float = 1.0):
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], alpha)


def palette_fingerprint() -> str:
    blob = json.dumps({"p": PALETTE, "v": SPECIES_VARIANTS}, sort_keys=True).encode()
    return hashlib.sha256(blob).hexdigest()

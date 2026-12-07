"""Chemins officiels du projet. Ne jamais coder de chemin absolu ailleurs."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # .../PIXELVIL
WORLD = ROOT / "WORLD"
ASSETS = ROOT / "ASSETS"
EPISODES = ROOT / "EPISODES"
AUDIO = ROOT / "AUDIO"
RENDERS = ROOT / "RENDERS"
EXPORTS = ROOT / "EXPORTS"
HISTORY = ROOT / "HISTORY"
CONFIG = ROOT / "CONFIG"
FONTS = ASSETS / "FONTS"

VILLAGE_BLEND = WORLD / "village.blend"
VILLAGE_BACKUP = WORLD / "village_backup.blend"
VILLAGE_STATE = WORLD / "village_state.json"
TERRAIN_GRID = WORLD / "terrain_grid.json"
CAMERA_REF = WORLD / "camera_reference.json"
WORLD_MANIFEST = WORLD / "world_manifest.json"
PROJECT_CONFIG = CONFIG / "project_config.json"
VOICE_CONFIG = ROOT / "VOICE_CONFIG.json"


def episode_dir(ep: str) -> Path:
    return EPISODES / ep

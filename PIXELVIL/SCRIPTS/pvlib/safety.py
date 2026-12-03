"""Sauvegardes avant modification + contrôle + retour arrière automatique."""
import shutil
import subprocess
import sys
from pathlib import Path
from . import paths, state as st

HERE = Path(__file__).resolve().parents[1]


def backup(tag: str):
    """Copie village.blend et village_state.json AVANT toute modification."""
    bdir = paths.HISTORY / "backups"
    bdir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(paths.VILLAGE_BLEND, paths.VILLAGE_BACKUP)
    blend_b = bdir / f"village_{tag}.blend"
    state_b = paths.HISTORY / "states" / f"state_{tag}.json"
    shutil.copy2(paths.VILLAGE_BLEND, blend_b)
    shutil.copy2(paths.VILLAGE_STATE, state_b)
    return blend_b, state_b


def restore(blend_b: Path, state_b: Path):
    shutil.copy2(blend_b, paths.VILLAGE_BLEND)
    shutil.copy2(state_b, paths.VILLAGE_STATE)


def validate(against=None, authorize=None, report=None):
    cmd = [sys.executable, str(HERE / "validate_world.py")]
    if against:
        cmd += ["--against", str(against)]
    if authorize:
        cmd += ["--authorize-file", str(authorize)]
    if report:
        cmd += ["--report", str(report)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode == 0, r.stdout[-3000:]


def record_manifest(episode):
    r = subprocess.run([sys.executable, str(HERE / "validate_world.py"), "--write-manifest", "--episode", episode],
                       capture_output=True, text=True)
    return r.returncode == 0, r.stdout[-2000:]

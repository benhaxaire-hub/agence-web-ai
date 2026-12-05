"""Lecture / écriture / comparaison de village_state.json (source de vérité du monde)."""
import copy
import datetime as dt
import hashlib
import json
from pathlib import Path
from . import paths

POS_TOL = 1e-3


def load_json(p: Path):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save_json(p: Path, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, sort_keys=False)
        f.write("\n")
    tmp.replace(p)          # écriture atomique


def load_state():
    return load_json(paths.VILLAGE_STATE)


def now_iso():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def sha256_file(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def all_items(state):
    """Tous les éléments permanents à identifiant stable : {id: item}."""
    out = {}
    for cat in ("buildings", "nature", "props"):
        for it in state["permanent"].get(cat, []):
            out[it["id"]] = dict(it, _cat=cat)
    for m in state.get("mofus", []):
        out[m["id"]] = dict(m, _cat="mofus")
    return out


def diff_states(old, new):
    """Compare deux états. Retourne dict(added, removed, moved, changed)."""
    a, b = all_items(old), all_items(new)
    res = {"added": sorted(set(b) - set(a)), "removed": sorted(set(a) - set(b)), "moved": [], "changed": []}
    for k in sorted(set(a) & set(b)):
        pa = a[k].get("pos") or a[k].get("home")
        pb = b[k].get("pos") or b[k].get("home")
        if pa and pb and any(abs(x - y) > POS_TOL for x, y in zip(pa, pb)):
            res["moved"].append(k)
        ia = {kk: vv for kk, vv in a[k].items() if kk not in ("pos", "home", "status", "history", "notes")}
        ib = {kk: vv for kk, vv in b[k].items() if kk not in ("pos", "home", "status", "history", "notes")}
        if ia != ib:
            res["changed"].append(k)
    for key in ("terrain", "river"):
        if old.get(key) != new.get(key):
            res["changed"].append(f"<{key}>")
    return res


def snapshot(state, episode: str):
    p = paths.HISTORY / "states" / f"state_after_{episode}.json"
    save_json(p, state)
    return p


def deep(x):
    return copy.deepcopy(x)

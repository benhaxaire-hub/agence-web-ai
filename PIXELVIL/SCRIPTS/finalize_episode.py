"""CLÔTURE D'UN ÉPISODE : instantané d'état, sauvegarde du village, empreintes, vote en cours.

Usage : python SCRIPTS/finalize_episode.py --episode EP001
(à lancer après qa_check ; les rapports HISTORY/EPxxx_REPORT.md et CHANGELOG.md sont rédigés à part)
"""
import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pvlib import paths, state as st, safety  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", required=True)
    a = ap.parse_args()
    ep = a.episode
    ok, out = safety.validate()
    if not ok:
        sys.exit("Village non conforme — clôture refusée.\n" + out)
    man = st.load_json(paths.episode_dir(ep) / "episode.json")
    qa_p = paths.EXPORTS / ep / f"{ep}_QA.json"
    qa = st.load_json(qa_p) if qa_p.exists() else {"verdict": "NON CONTRÔLÉ"}
    state = st.load_state()
    state["last_validated_episode"] = ep
    state["updated_at"] = st.now_iso()
    prev = state.get("pending_vote")
    wc = man.get("winning_comment")
    if prev and wc and prev.get("asked_in") != ep:          # archive du vote précédent et de son résultat
        hist = state.setdefault("vote_history", [])
        if not any(h.get("asked_in") == prev.get("asked_in") for h in hist):
            hist.append({**{k: v for k, v in prev.items() if k != "status"},
                         "status": "résolu", "resolved_in": ep, "winning_comment": wc})
    if man.get("vote"):
        status = ("en attente du commentaire gagnant" if qa["verdict"] == "PUBLIABLE"
                  else "vote pas encore ouvert : vidéo non publiable (" + qa["verdict"] + ")")
        state["pending_vote"] = {"asked_in": ep, **man["vote"], "status": status}
    entry = {"episode": ep, "title": man["title"], "video_verdict": qa["verdict"], "closed_at": st.now_iso()}
    state["episodes"] = [e for e in state["episodes"] if e["episode"] != ep] + [entry]
    st.save_json(paths.VILLAGE_STATE, state)
    ok, out = safety.record_manifest(ep)
    if not ok:
        sys.exit("Échec d'enregistrement du manifeste.\n" + out)
    snap = st.snapshot(state, ep)
    bdir = paths.HISTORY / "backups"
    bdir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(paths.VILLAGE_BLEND, bdir / f"village_after_{ep}.blend")
    shutil.copy2(paths.VILLAGE_BLEND, paths.VILLAGE_BACKUP)
    print(f"OK clôture {ep} : état {snap.name}, sauvegarde village_after_{ep}.blend, vidéo {qa['verdict']}")


if __name__ == "__main__":
    main()

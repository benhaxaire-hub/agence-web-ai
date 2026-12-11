#!/bin/bash
# EP006 version mixte : basse résolution pour 17 s -> fin (2 rendus en parallèle), puis HD depuis le début.
cd "$(dirname "$0")/../.."
PV=/opt/pixelvil-venv/bin/python
$PV SCRIPTS/render_episode.py --episode EP006 --start 400 --end 950 > RENDERS/EP006/render_low_a.log 2>&1 &
$PV SCRIPTS/render_episode.py --episode EP006 --start 951 --end 1500 > RENDERS/EP006/render_low_b.log 2>&1 &
wait
$PV SCRIPTS/render_episode.py --episode EP006 --hd > RENDERS/EP006/render_hd.log 2>&1

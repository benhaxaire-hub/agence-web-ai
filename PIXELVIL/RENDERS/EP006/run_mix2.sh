#!/bin/bash
# EP006 version mixte, 2e partie : basse résolution 25-399 (secours), puis reprise de la HD depuis l'image 25.
cd "$(dirname "$0")/../.."
PV=/opt/pixelvil-venv/bin/python
$PV SCRIPTS/render_episode.py --episode EP006 --start 25 --end 212 > RENDERS/EP006/render_low_c.log 2>&1 &
$PV SCRIPTS/render_episode.py --episode EP006 --start 213 --end 399 > RENDERS/EP006/render_low_d.log 2>&1 &
wait
$PV SCRIPTS/render_episode.py --episode EP006 --hd >> RENDERS/EP006/render_hd.log 2>&1

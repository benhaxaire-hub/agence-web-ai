# Voix EP001

- 2026-12-03 : ElevenLabs « Nolan - Dynamic advertising » bloquée (HTTP 402, compte gratuit). Aucune voix utilisée.
- 2026-12-04 : voix officielle remplacée, **avec l'autorisation du propriétaire**, par « Nolan » de Higgsfield
  (`f6220329-670e-59b3-81c4-3583926c577e`, `text2speech_v2` / `elevenlabs`).
- `higgsfield/` : 28 prises (14 répliques × 2) + `jobs.json` (job Higgsfield de chaque fichier).
- `voice_selection.json` : prise retenue par réplique et horodatage des mots (pauses détectées + proportionnel).
- 2026-12-04 (v2) : retour « trop grave, pas assez expressive » → `higgsfield_v2/` : 28 prises `seed_audio_1_5`,
  `voice_style` enthousiaste, `pitch_rate 2` (essais comparés dans `tests_expressivite/`). C'est la version utilisée.
- 2026-12-04 (v3) : retour « ne parle pas assez vite » → `higgsfield_v3/` : + `speech_rate 40`, prise la plus courte
  retenue (essais dans `tests_debit/`). C'est la version utilisée.

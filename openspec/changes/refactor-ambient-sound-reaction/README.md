# refactor-ambient-sound-reaction

Refactor the scripted ambient NPC reaction to heard sounds so callback.sound only records candidates and state_mgr owns the temporary look target, without pcall or timer throttling.

# Tasks

## 1. Pin predicate

- [x] 1.1 Add `is_smart_terrain_pinned(npc_info)` in `smart_terrain.script` (exclusive or `olr_protected` by `npc_info.name`).

## 2. Smart terrain retention

- [x] 2.1 In `se_smart_terrain:update()` check `npc_info.cond` first and skip `stay_end` expiry for pinned NPCs.
- [x] 2.2 In `se_smart_terrain:kick_someone_non_exclusive()` skip pinned occupants and return `true`/`false`.
- [x] 2.3 In `se_smart_terrain:register_npc()` handle kick failure without `abort()`: clear candidate smart terrain and return.

## 3. Admission consistency

- [x] 3.1 In `gulag:is_there_any_suitable_job()` treat a job occupied by a pinned NPC as non-displaceable.

## 4. Encoding and verification

- [x] 4.1 Check `smart_terrain.script` and `xr_gulag.script` with `enc.ps1 detect`: cp1251 ok, lost=0.
- [ ] 4.2 Run `luac -p` on changed scripts (user or with permission) and confirm no syntax errors.
- [ ] 4.3 User verifies in game: exclusive NPC keeps smart after `stay_end`; protected non-exclusive NPC keeps smart; ordinary NPC leaves on `stay_end`; `cond` failure and smart disable still unregister; no abort when smart is full of pinned NPCs.
- [x] 4.4 Update internal note `docs/internal/ai/smart_terrains_and_respawns.md`.
- [x] 4.5 Run `openspec validate fix-smart-terrain-pin --strict` and `openspec validate --all --strict`.
- [ ] 4.6 Archive the change after in-game verification.

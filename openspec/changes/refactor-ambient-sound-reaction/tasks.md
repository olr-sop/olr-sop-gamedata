# Tasks

## 1. OpenSpec preflight and change

- [x] 1.1 Check active changes, capability inventory, and governing specs (`development-workflow`, `gamedata-encoding`); record `refactor-ambient-sound-reaction` as a full OpenSpec change before editing gamedata.
- [x] 1.2 Inspect the CBM graph outlines and existing scripts; use `enc.ps1` for CP1251 reads.

## 2. Scripts

- [x] 2.1 In `gamedata/scripts/xr_motivator.script`, remove `snd_check_timer`, `warn_check_timer`, `pcall`, `check_sound`, and all sound-driven sight/look integration; implement voice-only intake (`hear_callback`), candidate selection, `update_hear`, and `callback.sound` cleanup in `clear_callbacks`.
- [x] 2.2 Implement voice selection in `xr_motivator.script`: `reac_hear` for unseen enemy quiet handling (near/far ranges) and unseen bullet impacts, `reac_nothing` for unseen distant non-step monster ambient sounds; attention chance by distance/power/stance, voice cooldowns, `silent_level()`, forbidden schemes and busy-state checks; no `hit()`/aggression or scripted look.
- [x] 2.3 Restore `gamedata/scripts/state_mgr.script` and `gamedata/scripts/state_mgr_direction.script` to the repository baseline so no transient hear look target remains.
- [x] 2.4 Verify the sound path has no `set_sight`, `hear_look_until`, `set_hear_target`, `hear_position`, `hit(blow)`/`obj:hit`, `pcall` or module timer tables; check the two `state_mgr*` files have no diff.
- [x] 2.5 Move voice playback in `xr_motivator.script` to `sound_theme`/`script_sound.ltx` themes `reac_hear`/`reac_nothing` via `xr_sound.set_sound_play`; enable the `reac_hear` theme in `sound_theme.script`; remove hardcoded voice tables; keep cooldowns and avoid interrupting active NPC sounds.

## 3. Encoding and validation

- [x] 3.1 Write `gamedata/scripts/xr_motivator.script` through `pwsh tools/encoding/enc.ps1 write <target> -FromPath <utf8 copy>`; run `pwsh tools/encoding/enc.ps1 detect` on every touched script and confirm `cp1251 ok` with `lost=0`.
- [x] 3.2 Run `git diff --check` and `openspec validate refactor-ambient-sound-reaction --strict`.

## 4. User verification

- [ ] 4.1 User runs `luac -p` on `xr_motivator.script` and reports no syntax errors.
- [ ] 4.2 User launches the game and verifies: NPCs never turn/wrench head or torso toward sounds from the script (including sounds behind them); `reac_hear` plays occasionally for suspicious unseen enemy handling/bullet impacts; `reac_nothing` plays occasionally for distant unseen monster ambient sounds; no voice spam in combat/scripted states/silent level; native engine AI sound reactions still work; no Lua errors in the log; old saves load unchanged.
- [ ] 4.3 After user verification, run `openspec validate --all --strict` and confirm the change passes; archive when accepted.

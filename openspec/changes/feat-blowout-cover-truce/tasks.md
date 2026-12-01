# Tasks

## 1. Callback wiring

- [x] 1.1 In `xr_logic.enable_generic_schemes`, move the `olr_ai_hideout.set_scheme(...)` call after the `xr_combat_ignore` block; verify the hideout call is the last of the generic-scheme calls and `xr_combat_ignore.set_combat_ignore_checker` runs before it.
- [x] 1.2 In `olr_ai_hideout.add_to_binder`, set `st.enemy_callback_allowed = true` after the trader/zombied early return and remove the direct `set_enemy_callback`; in `set_scheme`, install the callback when the flag is set. Verify the callback is installed on every `configure_schemes` and not for trader/zombied.

## 2. In-surge truce

- [x] 2.1 Replace the `enemy_callback` distance check with "ignore every enemy" while `surge_phase() >= 1` for non-protected NPCs; keep the combat_ignore chain for calm time. Verify the callback returns `false` and disables memory for a close enemy during phase 1.
- [x] 2.2 Remove `forget_dist` from `olr_ai_hideout.load_settings` and from the `[olr_ai_hideout]` config section. Verify `rg -n "forget_dist" gamedata` is empty.
- [x] 2.3 Add the `post_surge_ignore` default to `olr_ai_hideout` and read it in `load_settings`. Verify the config key exists and is read.

## 3. Post-surge combat cooldown

- [x] 3.1 In `surge_phase()`, set `post_surge_until` on the phase-to-zero transition; verify `enemy_callback` ignores enemies while `post_surge_until` is in the future. The hideout action must end at phase 0 and the NPC must return to its own scheme; no forced movement is added.

## 4. Encoding and integration

- [x] 4.1 For every touched `.script` and `gamedata/config/olr_script_configs.ltx`, run `pwsh tools/encoding/enc.ps1 detect <file>` and confirm `cp1251 ok` with `lost=0`.
- [ ] 4.2 User runs `luac -p` on the changed scripts and reports no syntax errors.
- [ ] 4.3 User launches the game and tests: two hostile NPCs share a cover during a blowout, no shots and `best_enemy()` nil; after the surge they return to their own schemes and stay passive for the cooldown, then fight again; `olr_protected` NPCs are unchanged.
- [ ] 4.4 After verification, run `openspec validate --all --strict` and confirm the change passes.

## Workflow follow-up

- Commit this change separately from the core removal and the Zyablikov LTX fix.
- Archive the change after the user's in-game verification.

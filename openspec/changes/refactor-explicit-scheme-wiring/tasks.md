# Tasks

## 1. Scheme registration

- [x] 1.1 Add `load_scheme` lines for `olr_hideout`, `trade_agree`, `ai_ladders`, `trader` to `modules.script`; verify `modules.script` still parses and contains four new registrations.
- [x] 1.2 Remove `core.tc("load_scheme")` from `modules.script`; verify `rg -n "core\\." gamedata/scripts/modules.script` is empty.
- [x] 1.3 Remove `xrs_load_scheme` and `core.ac("load_scheme", ...)` from `olr_ai_hideout.script`, `olr_ai_trade_agree.script`, `xrs_ladder.script`, `xrs_trade.script`; verify `rg -n "xrs_load_scheme" gamedata/scripts` is empty.

## 2. Generic scheme lifecycle

- [x] 2.1 Replace `core.tc("logic_disable_schemes", npc, stype)` in `xr_logic.disable_generic_schemes` with direct `xrs_ladder` / `xrs_trade` / `olr_ai_hideout` calls in the original order; verify the function has no `core.` reference.
- [x] 2.2 Replace `core.tc("logic_enable_schemes", ini, npc, stype, section)` in `xr_logic.enable_generic_schemes` with the same three direct calls; verify the function has no `core.` reference.
- [x] 2.3 Run `rg -n "core\\.(ac|tc)" gamedata/scripts/xr_logic.script` and confirm it is empty.

## 3. Gameplay hooks

- [x] 3.1 In `bind_monster.script` replace `core.tc("monster_first_update", self)` with a guarded `xrs_ladder.rest_monster_ladder_first(self)` and remove `core.tc("monster_update", self, delta)`; verify no `core.` remains in the file.
- [x] 3.2 In `bind_restrictor.script` replace `core.tc("restrictor_net_spawn", self)` with a guarded `xrs_ladder.add_ladders(self)`; verify no `core.` remains in the file.
- [x] 3.3 In `bind_stalker.script` replace `core.tc("actor_update", delta)` with a guarded `olr_ui_inv_acinfo.update(delta)` and remove the no-op `actor_net_spawn`, `on_item_slot`, `on_item_take`, `on_item_drop`, `on_item_use`, `actor_save` calls; verify no `core.` remains in the file.
- [x] 3.4 In `xr_motivator.script` remove the no-op `stalker_net_destroy`, `stalker_on_death`, `stalker_update`, `motivator_addCommonPrecondition` calls; verify no `core.` remains in the file.

## 4. Module lifecycle and deletions

- [x] 4.1 Remove `core.core_init()` from `_g.script:start_game_callback`; verify `rg -n "core\\." gamedata/scripts/_g.script` is empty.
- [x] 4.2 Remove the empty `init()` (or its `core.ac` body) from `xrs_ladder.script`, `xrs_trade.script`, `olr_ai_trade_agree.script`, `olr_ui_inv_acinfo.script`; verify no `core.` remains in those files and no empty `init` is left.
- [x] 4.3 In `olr_ai_hideout.script` remove `init()` and update the `core_init` comment; verify `add_to_binder`/`evaluate` still call `load_settings()` and `rg -n "core\\." gamedata/scripts/olr_ai_hideout.script` is empty.
- [x] 4.4 Delete `gamedata/scripts/xrs_medic.script`; verify `rg -n "xrs_medic" gamedata` is empty.
- [x] 4.5 Delete `gamedata/scripts/core.script`; verify `rg -n "core\\.(ac|tc|core_init)" gamedata/scripts` and `rg -n "core\\.script" .` are empty.

## 5. Encoding and integration

- [x] 5.1 For every touched `.script`, run `pwsh tools/encoding/enc.ps1 detect <file>` and confirm `cp1251 ok` with `lost=0`; no file may become `mojibake` or `damaged`.
- [x] 5.2 Run `rg -n "core\\.|xrs_medic" gamedata/scripts` and confirm zero matches (excluding comments that explicitly document the removal).
- [ ] 5.3 User runs `luac -p` on the changed scripts and reports no syntax errors.
- [ ] 5.4 User launches the game and verifies: NPC spawn/configure works, trade starts, ladder/restrictor restrictions work, inventory acinfo volume updates, and a blowout runs without Lua errors in the log.
- [ ] 5.5 After verification, run `openspec validate --all --strict` and confirm the change passes.

## Workflow follow-up

- Commit the change separately from the Zyablikov LTX fix and from `feat-blowout-cover-truce`.
- Archive the change after the user's in-game verification.

# Proposal: refactor-explicit-scheme-wiring

## Why

`gamedata/scripts/core.script` is an implicit event bus: modules register callbacks with
`core.ac(...)`, and call sites fire them with `core.tc(...)`. The indirection hides which
scheme is enabled in which order. It already caused a real bug: `olr_ai_hideout` installs
its enemy callback before `xr_combat_ignore` does, so the hideout wrapper is silently
overwritten. `core` also contains dead helpers (`proxy`, `gv`, `sv`), a dead module entry
(`xrs_medic`) and no-op events. The user wants every AI scheme and hook wired explicitly
so order and ownership are visible in code.

## What Changes

- Delete `gamedata/scripts/core.script` and all `core.ac` / `core.tc` / `core.core_init`
  call sites.
- Register schemes statically in `modules.script`:
  `olr_hideout`, `trade_agree`, `ai_ladders`, `trader`.
- Enable/disable generic schemes explicitly in `xr_logic.script`
  (`enable_generic_schemes` / `disable_generic_schemes`).
- Replace event hooks with direct calls:
  `xrs_ladder.rest_monster_ladder_first` from `bind_monster`,
  `xrs_ladder.add_ladders` from `bind_restrictor`,
  `olr_ui_inv_acinfo.update` from `bind_stalker`.
- Remove no-op hooks (`monster_update`, `actor_net_spawn`, `on_item_slot`,
  `on_item_take`, `on_item_drop`, `on_item_use`, `actor_save`,
  `stalker_net_destroy`, `stalker_on_death`, `stalker_update`,
  `motivator_addCommonPrecondition`).
- Delete the dead `gamedata/scripts/xrs_medic.script` (not in `register_modules`, no
  callers, scheme never registered).
- Remove `core.core_init()` from `start_game_callback`; `olr_ai_hideout` already loads its
  settings lazily, other modules need no init.
- Keep behavior and wiring order unchanged in this change. The hideout callback order fix
  and the blowout truce behavior are a separate change (`feat-blowout-cover-truce`).

**BREAKING** (internal only): any out-of-tree script that calls `core.ac`/`core.tc` will
no longer work. No shipped gamedata script does after this change.

## Capabilities

### New Capabilities

None. This is a behavior-preserving refactor; `skip_specs: true` is set in
`.openspec.yaml`. No requirement text is invented.

### Modified Capabilities

None.

## Impact

- Areas: **scripts** only. No `config`, `shaders`, `spawn` or asset changes.
- Files: `core.script` (deleted), `xrs_medic.script` (deleted), `modules.script`,
  `_g.script`, `xr_logic.script`, `xr_motivator.script`, `bind_stalker.script`,
  `bind_monster.script`, `bind_restrictor.script`, `olr_ai_hideout.script`,
  `olr_ai_trade_agree.script`, `xrs_ladder.script`, `xrs_trade.script`,
  `olr_ui_inv_acinfo.script`.
- Encoding: every touched `.script` is Windows-1251 with Cyrillic comments. Edits go
  through `tools/encoding/enc.ps1` (UTF-8 working copy -> `write -FromPath` -> `detect`).
  No reference text restore is needed.
- Risk: module loading order (schemes must be registered before the first
  `configure_schemes`), direct hook calls must not create load recursion, and the
  `olr_ui_inv_acinfo` update must keep running every actor frame.
- Verification: `rg` for zero `core`/`xrs_medic` references, `enc.ps1 detect` clean,
  user runs `luac -p` and checks spawn, trade, ladders/restrictors, inventory acinfo,
  and a blowout in game.

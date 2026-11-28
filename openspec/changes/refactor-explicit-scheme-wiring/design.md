# Design: refactor-explicit-scheme-wiring

## Context

See `proposal.md` for motivation. Current wiring:

- `core.script` keeps `register_modules` and a `callbacks_recipients` table. Modules call
  `core.ac(name, fn)` in `init()`; call sites run `core.tc(name, ...)`.
- `_g.script:start_game_callback()` calls `core.core_init()`, which autoloads and inits:
  `xrs_ladder`, `xrs_trade`, `olr_ai_hideout`, `olr_ui_inv_acinfo`,
  `olr_ai_trade_agree` (`xrs_medic` is commented out).
- `modules.script` registers the stock schemes directly and then calls
  `core.tc("load_scheme")` so the modules above can register theirs.
- `xr_logic.enable_generic_schemes` / `disable_generic_schemes` fire
  `logic_enable_schemes` / `logic_disable_schemes`; the listeners are the generic
  schemes.
- `bind_stalker`, `bind_monster`, `bind_restrictor`, `xr_motivator` fire gameplay events.
  Most have no listener (`monster_update`, `actor_net_spawn`, item events, `actor_save`,
  modifier hooks); `actor_update` has `olr_ui_inv_acinfo`, `monster_first_update` and
  `restrictor_net_spawn` have `xrs_ladder`; the `stalker_*` hooks only had dead
  `xrs_medic`.

Constraints: Lua 5.1, scripts are Windows-1251, the engine autoloads a script on the first
read of a bare global with that name (`_G.__index`), and `modules` is a lazily autoloaded
namespace used for `modules.stype_*`.

## Goals / Non-Goals

**Goals:**

- One visible place per concern: static scheme registry, explicit generic-scheme lifecycle,
  direct gameplay hooks.
- Zero `core` references and zero `xrs_medic` references after the change.
- Behavior and hook order identical to the current build (except deletion of dead code).

**Non-Goals:**

- Fixing the `olr_ai_hideout` callback order or changing blowout combat behavior. That is
  `feat-blowout-cover-truce`.
- Changing `modules.script` scheme IDs, scheme sections or LTX files.
- Touching engine code.

## Decisions

### D1. Static scheme registration in `modules.script`

Add to the stalker block in `modules.script` (before the current `core.tc` line):

```lua
load_scheme("olr_ai_hideout",     "olr_hideout",  stype_stalker)
load_scheme("olr_ai_trade_agree", "trade_agree",  stype_stalker)
load_scheme("xrs_ladder",         "ai_ladders",   stype_stalker)
load_scheme("xrs_trade",          "trader",       stype_stalker)
```

Remove `core.tc("load_scheme")`. Remove `xrs_load_scheme` and
`core.ac("load_scheme", ...)` from the four modules.

Why: `modules.script` is the existing registry for every stock scheme; keeping OLR
schemes there removes the second registration pass and the order dependency on
`core_init`.

Loading order: `modules.script` is autoloaded when a binder first reads
`modules.stype_*` (for example `bind_stalker` passes `modules.stype_stalker` to
`xr_logic.initialize_obj`). That read happens before the first `configure_schemes`, so all
four schemes are registered before `assign_storage_and_bind` uses them.

Alternative rejected: leave load registration in `core` and only remove the lifecycle
hooks. That keeps half the bus and the hidden init pass.

### D2. Explicit generic-scheme lifecycle in `xr_logic`

Replace `core.tc("logic_disable_schemes", npc, stype)` with direct calls in the same
order the listeners were registered:

```lua
if xrs_ladder then xrs_ladder.disable_scheme(npc, "ai_ladders") end
if xrs_trade then xrs_trade.disable_scheme(npc, "trader") end
if olr_ai_hideout then olr_ai_hideout.disable_scheme(npc, "olr_hideout") end
```

Replace `core.tc("logic_enable_schemes", ini, npc, stype, section)` with:

```lua
if xrs_ladder then xrs_ladder.set_scheme(ini, npc, "ai_ladders", "ai_ladders") end
if xrs_trade then xrs_trade.set_scheme(ini, npc, "trader", "trader") end
if olr_ai_hideout then olr_ai_hideout.set_scheme(ini, npc, "olr_hideout", "olr_hideout") end
```

Order is deliberate: `register_modules` inserted `xrs_ladder`, `xrs_trade`,
`olr_ai_hideout`; preserving it keeps this change behavior-neutral. `olr_ai_hideout` is
moved after `xr_combat_ignore` only in the next change.

The `if xrs_* then` guards double as lazy autoloads (the engine loads the script on the
first global read) and make a missing module non-fatal, matching `core.tc`'s former
tolerance.

### D3. Direct gameplay hooks

| Current | Replacement |
|---|---|
| `bind_monster:core.tc("monster_first_update", self)` | `if xrs_ladder then xrs_ladder.rest_monster_ladder_first(self) end` |
| `bind_restrictor:core.tc("restrictor_net_spawn", self)` | `if xrs_ladder then xrs_ladder.add_ladders(self) end` |
| `bind_stalker:core.tc("actor_update", delta)` | `if olr_ui_inv_acinfo then olr_ui_inv_acinfo.update(delta) end` |

No-op events are removed, not replaced: `monster_update`, `actor_net_spawn`,
`on_item_slot`, `on_item_take`, `on_item_drop`, `on_item_use`, `actor_save`,
`stalker_net_destroy`, `stalker_on_death`, `stalker_update`,
`motivator_addCommonPrecondition`. Grep of all `core.ac` sites confirms no listener for
them; the `stalker_*` ones only had `xrs_medic`.

### D4. Module lifecycle

`core.core_init()` is removed from `_g.script`. Consequences:

- `olr_ai_hideout` `init()` is removed. `load_settings()` is idempotent and is already
  called from `add_to_binder` and `evaluate`; no startup pass is needed.
- `xrs_ladder`, `xrs_trade`, `olr_ai_trade_agree`, `olr_ui_inv_acinfo` have only
  `core.ac` in `init()`; the empty `init()` is removed.
- `xrs_medic` is deleted. It is not in `register_modules`, has no callers and its scheme
  was never registered (`load_scheme` lived in the never-called `xrs_load_scheme`).

### D5. Save-load compatibility

No new persistent state and no changes to `xr_logic.pstor_*`, `db.storage` layout or
scheme IDs. Existing saves keep working. The only lifecycle difference is that
`load_settings()` runs on the first hideout bind/evaluate instead of at game start, which
is why it is idempotent.

## Risks / Trade-offs

- [Scheme used before `modules.script` loads] -> `modules` is autoloaded by the first
  `modules.stype_*` read in the binder path, before `configure_schemes`; the design keeps
  all registration in that file, so the invariant is local and reviewable.
- [Direct hook calls create load recursion] -> `xrs_ladder` and `olr_ui_inv_acinfo` are
  self-contained; their functions do not call the binder back during the hook. The
  `if xrs_* then` guard matches the old lazy tolerance.
- [Missed `core` call site] -> verification is `rg -n "core\\.(ac|tc|core_init)"` over
  `gamedata/scripts` plus `rg -n "core\\.script"` over the repo.
- [Out-of-tree scripts using `core`] -> none in this repository; documented as internal
  breaking change in the proposal.
- [`xrs_medic` needed later] -> file is recoverable from git history; its scheme was
  already non-functional, so deletion does not remove working behavior.
- [Encoding damage] -> every touched `.script` is CP1251; edits use a UTF-8 working copy
  plus `tools/encoding/enc.ps1 write -FromPath`, then `enc.ps1 detect` must report
  `cp1251 ok` with `lost=0`.

## Migration Plan

1. Land the change as one commit (or split: registry/lifecycle, hooks, deletions).
2. Rollback: revert the commit; `core.script` and `xrs_medic.script` return from git.
3. No save migration is required.

## Open Questions

None.

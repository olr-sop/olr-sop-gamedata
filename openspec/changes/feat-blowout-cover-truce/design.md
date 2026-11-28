# Design: feat-blowout-cover-truce

## Context

See `proposal.md` for motivation. Current hideout mechanics:

- `xr_logic.enable_generic_schemes` calls `olr_ai_hideout.set_scheme` (via the explicit
  call from `refactor-explicit-scheme-wiring`) before the `xr_combat_ignore` block. On the
  first bind, `add_to_binder` installs `enemy_callback`; `xr_combat_ignore` then installs
  its own callback and overwrites it. The hideout wrapper never runs.
- The wrapper only drops enemies farther than `forget_dist` (130 m) during the surge.
  Enemies in the same cover stay selected. All planners are gated by `ev_hideout`, so they
  do not shoot, but `script_combat` and enemy memory stay alive; at phase 0 the NPC resumes
  combat immediately.
- `action_olr_hideout:finalize` releases the seat and normal logic takes over; nothing
  makes the NPC step out of the cover.
- The action has no `property_enemy` precondition (deliberately), so it still wins while
  an enemy exists. The callback is only about enemy memory, not about action priority.

## Goals / Non-Goals

**Goals:**

- During phases 1-3 no non-protected stalker acquires or keeps any enemy.
- After phase 3, a combat cooldown prevents immediate combat while NPCs return to their
  own schemes.
- The hideout action ends at phase 0; each NPC resumes its walker/camp/remark logic and
  disperses naturally, without forced movement.
- The cooldown is configurable in `[olr_ai_hideout]`.
- The hideout callback is actually installed last and survives save/load reconfiguration.

**Non-Goals:**

- Changing the planner gating or the hideout action priority.
- Affecting `olr_protected` NPCs, traders or zombied (they keep their current rules).
- Forced movement or a scripted scatter after the blowout.
- Persisting the combat cooldown across save/load.
- Changing `xr_combat_ignore` semantics outside a blowout.

## Decisions

### D1. Install the hideout callback last

In `xr_logic.enable_generic_schemes`, move the `olr_ai_hideout.set_scheme(...)` call from
the early generic-scheme block to immediately after the `xr_combat_ignore` block. In
`olr_ai_hideout`:

- `add_to_binder` sets `st.enemy_callback_allowed = true` after the trader/zombied early
  return and no longer installs the callback itself.
- `set_scheme` installs the callback when the flag is set and the module is enabled:
  ```lua
  if enabled and st.enemy_callback_allowed then
      object:set_enemy_callback(enemy_callback, nil)
  end
  ```
  `set_scheme` runs on every `configure_schemes` (spawn and load), so the wrapper is
  re-installed last after combat_ignore.

Alternative rejected: a separate `install_enemy_callback` called from `xr_logic`. It
would work, but a second entry point is unnecessary once the lifecycle call is explicit.

### D2. Ignore all enemies during the surge

`enemy_callback` becomes:

```lua
local function enemy_callback(_, npc, enemy)
    local st = db.storage[npc:id()]
    if st ~= nil and not olr_protected.is_no_offline_alife_obj(npc:name()) then
        local now = time_global()
        if surge_phase() >= 1 or (post_surge_until ~= nil and now < post_surge_until) then
            npc:enable_memory_object(enemy, false)
            return false
        end
    end
    if st ~= nil and st.combat_ignore ~= nil and st.combat_ignore.action ~= nil
    and st.combat_ignore.action.enemy_callback ~= nil then
        return st.combat_ignore.action:enemy_callback(npc, enemy)
    end
    return true
end
```

Returning `false` makes `CEnemyManager::is_useful` reject the object
(`enemy_manager.cpp:55-89`) and `enable_memory_object(false)` disables the memory entry.
`best_enemy` becomes nil, which also turns off `script_combat`
(`xr_combat.script:36`) and the camper shoot action. The old `forget_dist` distance rule is
removed; the setting is deleted from `load_settings` and the config.

No separate camper gating is added: with `best_enemy` nil, `script_combat` is false and the
camper shoot action cannot be selected.

### D3. Post-surge combat cooldown

Module locals:

```lua
local post_surge_ignore = 60
local post_surge_until  = nil
```

`load_settings` reads `post_surge_ignore`. In `surge_phase()`, the existing phase-drop
block (`phase_cache == 0 and prev > 0`) sets:

```lua
post_surge_until = time_global() + post_surge_ignore * 1000
```

`enemy_callback` checks `post_surge_until` as shown in D2. The hideout action itself ends
at phase 0 and the NPC returns to its own scheme; the cooldown only keeps enemy selection
off, so NPCs can disperse along their walker/camp/remark paths without starting combat.

The timer is a script local: a save made inside the window loses the remaining cooldown on
load. This is accepted; the alternative (persisting per-NPC timers in `db.storage`) adds
save/load surface without a clear need.

## Risks / Trade-offs

- [Player or protected NPC attacks a hiding stalker and it does not retaliate] -> intended
  cooldown; `olr_protected` is explicitly excluded and keeps its enemy handling.
- [NPCs with static logic remain near the cover] -> after the cooldown they may fight again;
  this is accepted. No forced movement is added, per the design decision.
- [Cooldown timer lost on save/load] -> documented; the window is 60 s and the engine's
  `ai_enemy_forget_time` (120 s) still applies after the load.
- [Performance] -> the callback runs per perceived enemy, same as combat_ignore; the phase
  transition does one `claims_reset` plus one timer write.
- [Encoding] -> both scripts and the config are CP1251; edits use a UTF-8 working copy and
  `enc.ps1 write -FromPath`, followed by `enc.ps1 detect` (`cp1251 ok`, `lost=0`).

## Migration Plan

1. Apply after `refactor-explicit-scheme-wiring` (it relies on the explicit hideout
   lifecycle call).
2. Rollback: revert this change; `forget_dist` and the old callback behavior return.
3. No save migration.

## Open Questions

None.

# Design: fix-smart-terrain-pin

## Pinning predicate

`is_smart_terrain_pinned(npc_info)` lives in `smart_terrain.script` and is exposed
as `smart_terrain.is_smart_terrain_pinned` so `xr_gulag.script` can reuse it.

It returns true when:
- `npc_info.exclusive` is true (explicit `[smart_terrains]` binding for the
  current smart);
- `olr_protected.is_no_offline_alife_obj(npc_info.name)` is true (live lookup, so
  conditional entries protected by an info portion become unpinned once the info
  is granted).

The check is made at decision points only (stay expiry in the periodic update,
kick candidate scan, exclusive job admission check), so the hot `enabled()`
path is not affected beyond the existing job scan.

## Stay expiry order

In `se_smart_terrain:update()`, the condition check runs before the stay timer.
A pinned NPC whose `stay_end` has passed stays in place. If its per-smart
`npc_info.cond` fails, it is unregistered even when pinned. Smart-level
availability (`is_gulag_available`) still calls `remove_gulag()`, which
unregisters all occupants.

## Displacement and admission

- `kick_someone_non_exclusive()` skips pinned occupants and returns `false` if
  none suited can be displaced.
- `register_npc()` calls `obj:clear_smart_terrain()` and returns early when kick
  fails, instead of aborting the script. No `npc_info` entry is created and the
  gulag population is not changed.
- In `gulag:is_there_any_suitable_job(npc_info, exclusive)`, an occupied job is
  considered displaceable only when its occupant is not pinned. This matches
  the kick filter and prevents `enabled()` from admitting an exclusive candidate
  on the assumption that a pinned occupant can be removed.

## Persistence

No new fields are added to `STATE_Write`/`STATE_Read`; `npc_info.exclusive` and
`npc_info.name` are already available after load.

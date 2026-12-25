# Proposal: fix-smart-terrain-pin

## Why

`stay_end` was restored to smart terrains (commit `c9ae5de0`), but before that
restoration NPCs never left a smart terrain by a timer. Now the timer unregisters
every occupant, including:

- NPCs explicitly bound to the smart through `[smart_terrains]` (`npc_info.exclusive`);
- story and protected NPCs listed in `olr_protected`.

An explicit NPC normally re-selects the same smart after unregistering, but it
still loses and reassigns its job in between and can fail to return if the smart
is full or temporarily unavailable. A protected NPC without an explicit binding
simply drifts to another smart. `kick_someone_non_exclusive()` can also displace
a protected non-exclusive occupant when a newcomer needs its job.

## What Changes

- Add `is_smart_terrain_pinned(npc_info)`: true for `npc_info.exclusive` and for
  `olr_protected.is_no_offline_alife_obj(npc_info.name)`.
- `se_smart_terrain:update()` no longer unregisters a pinned NPC when `stay_end`
  expires. `npc_info.cond` failure still unregisters any NPC.
- `se_smart_terrain:kick_someone_non_exclusive()` skips pinned occupants and
  returns `true`/`false` instead of calling `abort()`. When no occupant can be
  displaced, `register_npc()` clears the candidate's smart terrain and returns
  without adding it to the gulag.
- `gulag:is_there_any_suitable_job(..., exclusive=true)` no longer treats a job
  occupied by a pinned NPC as displaceable, keeping `enabled()` and
  `register_npc()` consistent.
- `remove_gulag()` on smart disable, death handling and explicit scripted
  `unregister_npc()` calls are unchanged.

No config changes and no save format changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `smart-terrain-job-admission`: adds pinned-NPC retention and displacement rules.

## Impact

- Areas: **scripts** only.
- Files: `gamedata/scripts/smart_terrain.script`,
  `gamedata/scripts/xr_gulag.script`, plus the internal note
  `docs/internal/ai/smart_terrains_and_respawns.md`.
- Encoding: touched `.script` files remain Windows-1251; checked with
  `OLR/tools/encoding/enc.ps1 detect`.

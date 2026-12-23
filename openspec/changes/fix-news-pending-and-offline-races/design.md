# Design: fix-news-pending-and-offline-races

## Pending daytime messages in xvars

`xvars` is the actor's stored-vars table and survives save/load. `olr.start_game_vars()`
initializes fresh games with:

```lua
xvars.pending_daytime = {}
xvars.daytime_slot = 0
```

`news_main.schedule_daytime` increments `xvars.daytime_slot`, stores the message table
`{text, from, showtime, section, period}` in `xvars.pending_daytime[slot]` and keeps the
existing timer name/action `news_daytime_<slot>` / `news_main.show_daytime_pending(slot)`.
`show_daytime_pending(slot)` reads and clears the entry from `xvars.pending_daytime`,
checks the day period and calls `show_news`.

Old saves have no `xvars.pending_daytime` / `xvars.daytime_slot`; old numeric timers
`news_daytime_N` may still exist. In `news_main.init()`:

- if `xvars.pending_daytime == nil`, set it to `{}`;
- if `xvars.daytime_slot == nil`, dump `xvars.olr` via `xvars.olr(true)` and scan
  `gt_name_*` values for `news_daytime_<number>`; start from the maximum found index
  (0 if none).

Thus new messages get slots above any legacy pending timer. A legacy timer firing for
its old numeric slot finds no entry in the new table and exits without showing anything;
it cannot consume a new message. Fresh games get explicit `0` and never run the scan.

## Offline table rebuild consistency

Current `amk_offline_alife.update()` rebuilds `off_npcs`/`items` in place:
clears them, fills 128 IDs per frame for 512 frames. `offline_pass` stores a reference to
`off_npcs[level].stalkers` at start, while `collect_info(victim, map)` and
`dispatch_offline_event` read the global `off_npcs`/`items` at batch time. A periodic
rebuild during a pass, or `get_nearest_stalker` during a rebuild, sees a partial table.
`reset_offline_pass()` only clears the runtime pass and leaves `amk_offline_batch` timer
armed.

Changes:

- `local offline_pass` declaration moves above `update()` so `update()` can see it.
- Periodic rebuild condition becomes
  `bFlag == false and iTime ~= -1 and offline_pass == nil and trade_flag == false`:
  no table reset while offline or trade pass is using the current generation.
- Double buffering: module locals `scan_off_npcs` / `scan_items` hold the generation being
  built. `add_fresh_meat` shadows `off_npcs`/`items` with the scan targets when present.
  At scan completion the globals are swapped atomically and only then
  `npc_tables_ready = true`; readers always see either the previous complete generation
  (periodic rebuild) or empty tables after level load (`update_npc_tables`).
- `update_npc_tables()` resets both staging tables together with the live tables.
- `reset_offline_pass()` calls `olr_timers.del_game_timer("amk_offline_batch")` after
  stopping the pass; a successful `offline_alife` also cancels a stale batch timer before
  starting a new pass.
- Batch execution is wrapped in `pcall`; on error the pass is stopped and the error is
  logged, so a failed batch cannot leave `offline_pass` occupying the slot forever.
- No save format changes for the offline pass itself; it remains runtime-only and is
  reset on actor net spawn.

## Stale config comment

`olr_script_configs.ltx` lines 14-15 contain an obsolete crash warning near
`max_time_checknews`; the warning is no longer relevant per the user. Remove only the two
comment lines, keep `max_time_checknews = 2000`.

## Encoding

Touched files stay Windows-1251; use CP1251-safe edits and verify with
`pwsh tools/encoding/enc.ps1 detect` and `scan gamedata`.

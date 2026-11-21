# Design - smooth-death-news-offline

## Death news queue

`news_main` keeps a runtime-only `death_queue` of
`{victim = <id>, killer = <id or nil>}`. Objects are never stored in
the queue (the busiest-handle lesson from dnm fixes).

- `queue_death(victim, killer)` resolves ids and appends. If the queue
  is at `DEATH_QUEUE_MAX` (256), it processes one entry immediately to
  make room, so a mass death cannot grow memory without bound.
- `process_death_queue(limit)` pops from the front, resolves
  `alife():object(id)` and calls `on_death(victim, killer)`. Missing
  victims are skipped; missing killers are passed as nil.
- `update_death_queue()` is called from `bind_stalker:update`. It
  processes one entry every `DEATH_QUEUE_FRAMES` (3) frames, so 84
  deaths cost about 1 ms/frame for 2.5 s instead of one 25 ms burst.
- `xr_motivator:death_callback` and `bind_monster` keep all
  gameplay-critical steps immediate (scheme events, smart terrain,
  loot release, killer/relations). Only `news_main.on_death` moves to
  the queue.

### Failure modes

- **Victim released before processing.** `alife():object` returns nil;
  the entry is dropped. This is acceptable for a cosmetic news item.
- **Queue overflow.** One entry is processed synchronously to keep the
  queue bounded; this is a rare fallback.
- **Save/load mid-queue.** The queue is runtime-only and is discarded;
  old news is not replayed.
- **Ordering.** News for deaths is processed in death order, one per
  few frames; `created` time is set when formatting runs.

## Offline pass batching

`amk_offline_alife.offline_alife` builds the same random level/pool as
before, then starts `offline_pass` and processes `OFFLINE_BATCH = 10`
victims. If no event was dispatched and victims remain, it schedules
`olr_timers.st_timer_game("amk_offline_batch", 1,
"amk_offline_alife.continue_offline()")`.

- One event per pass is preserved: the first victim that dispatches
  `on_*_found` ends the pass, exactly like the old `break`.
- `pass_objs` is reset at the start of each batch and cleared at the
  end, so cached server objects never outlive a batch.
- `offline_pass` stores only level name, the `stalkers` record table,
  the pool of indices and the cursor; no game objects.
- A second `offline_alife` call while a pass is active is ignored.
- After load, `offline_pass` is nil; a pending timer call is a no-op.
  The next `on_news` starts a fresh pass.

### Failure modes

- **Timer delayed.** Pass takes more game seconds; events still fire
  once per pass.
- **Object released between batches.** `pass_obj` returns nil; that
  victim is skipped.
- **Event during a batch.** Pass stops immediately; remaining victims
  are not processed, matching the old behavior.

## Why not batch every frame

One victim every frame would still spend 3–7 ms every frame on
`collect_info`; a 1 s timer batch of 10 spreads the same work with
much lower per-frame cost and uses the already optimized timer core.

## Compatibility

- Save format unchanged; queue/pass state is runtime-only.
- Public functions unchanged: `offline_alife(lvl)`, `on_death`,
  `on_*_found`, `st_timer_*`.
- New globals: `news_main.queue_death`, `news_main.process_death_queue`,
  `news_main.update_death_queue`,
  `amk_offline_alife.continue_offline`.

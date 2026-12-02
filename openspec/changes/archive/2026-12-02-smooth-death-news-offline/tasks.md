# Tasks - smooth-death-news-offline

## 1. Death news queue

- [x] 1.1 `news_main`: `death_queue`, `queue_death`, `process_death_queue`,
  `update_death_queue`, cap 256, 1 entry / 3 frames.
- [x] 1.2 `xr_motivator:death_callback` and `bind_monster`: use
  `queue_death` instead of direct `on_death`.
- [x] 1.3 `bind_stalker:update`: call `news_main.update_death_queue()`.
- [x] 1.4 Keep scheme events, smart terrain, loot release and killer
  handling synchronous.

## 2. Offline batches

- [x] 2.1 `amk_offline_alife`: pass state (`level`, `stl`, `pool`,
  `take`, `index`), `OFFLINE_BATCH = 10`.
- [x] 2.2 `process_offline_batch` + `continue_offline`; one event per
  pass; follow-up via `olr_timers.st_timer_game("amk_offline_batch", 1, ...)`.
- [x] 2.3 `pass_objs` reset per batch; no object references in
  `offline_pass`.
- [x] 2.4 `offline_alife` ignores a second call while a pass is active.

## 3. Validation

- [x] 3.1 `python OLR/tools/scripts_audit/validate.py` (only the known
  `lua_help` failure).
- [x] 3.2 `openspec validate smooth-death-news-offline --strict`.
- [x] 3.3 In-game: mass death (30+ NPC), offline death, loot/weapon
  found, save/load during a pass; no Lua errors, news appear, no 25 ms
  bursts. Closed by user decision 2026-12-02; the in-game check was
  not performed separately.
- [x] 3.4 Archive only after the game checks. Archived 2026-12-02 by
  user decision.

## 4. Documentation

- [x] 4.1 Update `26_optimization_backlog_detailed.md`,
  `27_perf_2026-11-21.md`, `29_deaths_news_offline.md`.
- [x] 4.2 Record the queue/batch limits and failure modes.

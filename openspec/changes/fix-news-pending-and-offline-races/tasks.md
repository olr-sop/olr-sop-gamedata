# Tasks: fix-news-pending-and-offline-races

## 1. Preflight

- [x] 1.1 Check active changes/specs (`dynamic-news`, `gamedata-encoding`) and inspect current worktree, preserving unrelated uncommitted changes.
- [x] 1.2 Confirm `olr_script_configs.ltx` warning state and current `amk_offline_alife.script` / `news_main.script` / `olr.script` contents before editing.

## 2. Pending daytime payload

- [x] 2.1 `olr.script`: initialize `xvars.pending_daytime = {}` and `xvars.daytime_slot = 0` in `start_game_vars()`.
- [x] 2.2 `news_main.script`: remove local `pending_daytime`/`daytime_slot`; `schedule_daytime`/`show_daytime_pending` use `xvars.pending_daytime` and `xvars.daytime_slot`.
- [x] 2.3 `news_main.script`: lazy init in `init()` for old saves: create `xvars.pending_daytime` if nil; if `xvars.daytime_slot` nil, start above highest legacy `news_daytime_<number>` timer stored in `xvars.olr`.

## 3. Offline pass consistency

- [x] 3.1 `amk_offline_alife.script`: declare `offline_pass` before `update()`; defer periodic rebuild when `offline_pass` or `trade_flag` active.
- [x] 3.2 `amk_offline_alife.script`: double-buffer scan tables (`scan_off_npcs`, `scan_items`), shadow targets in `add_fresh_meat`, atomically publish at scan end; reset staging in `update_npc_tables()`.
- [x] 3.3 `amk_offline_alife.script`: cancel `amk_offline_batch` in `reset_offline_pass()` and before starting a new pass; wrap batch processing with error cleanup that stops the pass and logs.
- [x] 3.4 `gamedata/config/olr_script_configs.ltx`: remove obsolete warning comment above `[news_main_settings]` if still present; keep `max_time_checknews = 2000`.

## 4. Encoding and validation

- [x] 4.1 Run `pwsh tools/encoding/enc.ps1 detect` on every touched file; confirm `cp1251 ok`, `lost=0`.
- [x] 4.2 Run `pwsh tools/encoding/enc.ps1 scan gamedata` and `git diff --check`; review diff does not overwrite other uncommitted edits.
- [x] 4.3 Run `openspec validate fix-news-pending-and-offline-races --strict`.

## 5. User verification

- [ ] 5.1 User runs `luac -p` on modified scripts and reports no syntax errors.
- [ ] 5.2 User verifies in game: schedule daytime message, save, restart game, load — message arrives; old save loads cleanly; offline simulation/news still works while periodic table scan would have occurred; no errors on save/load mid-pass.
- [ ] 5.3 After user verification, run `openspec validate --all --strict` and archive the change when accepted.

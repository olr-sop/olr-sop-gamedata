# Tasks: fix-dynamic-news-regressions

## 1. OpenSpec preflight

- [x] 1.1 Check active changes, capability inventory and `dynamic-news` / `gamedata-encoding` specs; record full change `fix-dynamic-news-regressions`.
- [x] 1.2 Inspect current worktree (including uncommitted `amk_offline_alife.script` changes by another author) and avoid overwriting unrelated edits.

## 2. Scripts

- [x] 2.1 `olr_timers.script`: in `execute_game_timer_action` and `execute_real_timer_action`, drop the slot after `pcall` only if the slot stored under `idx` is still the same table captured before the callback; verify self-rescheduling `del + add` keeps the new timer.
- [x] 2.2 `news_main.script`: remove `death_queue` locals and `queue_death` / `process_death_queue` / `reset_death_queue` / `update_death_queue`; keep `on_death`.
- [x] 2.3 `xr_motivator.script`, `bind_monster.script`, `bind_stalker.script`, `olr.script`: restore direct `news_main.on_death(victim, who)` call sites and remove `update_death_queue` / `reset_death_queue` calls.
- [x] 2.4 `news_data.script`: restore grouped `monster_suffix[1..4]`; `news_main.script`: fix `format_death_by_monster` to pick a suffix from its group and map group index to class form.
- [x] 2.5 `news_data.script`: fix `docs_templates` entry 4 to use `found_4` / `post_4`; `gamedata/config/text/rus/string_table_news_manager.xml`: fix `ЕИщите` -> `Ищите` in `st_news_manager_data_docs_template_post_3_2`.
- [x] 2.6 `news_main.script`: in `on_spawn_group` and `on_hero_seen` set weak monster `coeff = -0.65` and strong monster `coeff = 0.15`.
- [x] 2.7 Restore `gamedata/scripts/news_fake_messages.script` from `52f82f33b^`; do not restore its call in `bind_stalker.script`.
- [x] 2.8 Leave template placeholder migration (other author), `get_weapon_type` (user) and `get_npc_name` cache untouched.
- [x] 2.9 Audit all other `del_game_timer` / `del_timer` / `del_real_timer` call sites; confirmed `save_manager.autosave` and `olr_doska_bar/escape/yan` timer callbacks hit the same slot-reuse pattern and are fixed by the `olr_timers` guard; remaining sites are read-only deletions or run outside timer callbacks.

## 3. Encoding and validation

- [x] 3.1 Run `pwsh tools/encoding/enc.ps1 detect` on every touched CP1251 file and confirm `cp1251 ok`, `lost=0`.
- [x] 3.2 Run `pwsh tools/encoding/enc.ps1 scan gamedata` and `git diff --check`; confirm no encoding regressions.
- [x] 3.3 Run `openspec validate fix-dynamic-news-regressions --strict` and confirm pass.

## 4. User verification

- [ ] 4.1 User runs `luac -p` on the modified scripts and reports no syntax errors.
- [ ] 4.2 User launches the game and verifies: `news_check` continues firing over a long session; death news appears without the 3-frame queue; `monster_suffix` death phrases have a valid monster class; docs template 4 and the Russian typo are fixed; rat/karlik news no longer floods and controller news is moderated; `news_fake_messages.script` is present but not yet called.
- [ ] 4.3 After user verification, run `openspec validate --all --strict` and archive the change when accepted.

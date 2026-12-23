# Design: fix-dynamic-news-regressions

## Timer self-rescheduling

`olr_timers.execute_game_timer_action` captures the currently executing slot table before
calling the action. After `pcall` it drops the slot only when `state.gt.slots[idx]` is
still that same table:

- normal one-shot timer: slot is unchanged → dropped as before;
- `save_manager`-style callback that starts a new timer without deleting the old one:
  old slot is still under `idx`, new timer got another id → old slot dropped, new
  survives;
- `check_news` callback that calls `del_game_timer(name)` + `st_timer_game(name)`:
  `del` drops the old slot and pushes `idx` to `free`, `start` reuses `idx` for a new
  slot table; after the callback the slot under `idx` is a different table → it is not
  dropped, so the rescheduled `news_check` survives.

The same guard is applied to `execute_real_timer_action`. Save format (`xvars.gt_*` /
`xvars.rt_*`) is unchanged; only runtime slot identity is compared.

Audit of other `del_game_timer` / `del_timer` call sites after the fix:

- `save_manager.autosave()`: inside the `create_timed_autosave` game-timer callback it
  does `del_game_timer("create_timed_autosave")` + `st_timer_game` with the same name —
  exact same class of bug, now fixed by the slot-identity guard.
- `olr_doska_bar/escape/yan` `check_kill_target()`: called by real timer
  `TIMER_TWO_CHECK`; on completion/drop it deletes `TIMER_TWO_CHECK` via
  `drop_kill_quest` and starts a new timer (`TIMER_TWO_GEN` or a fresh
  `TIMER_TWO_CHECK`). With the old post-action drop, the reused `rt` slot was deleted;
  now the replacement survives.
- `olr_doska_qusts.restart_game_timer`: generic `del_timer` + `st_timer_game` helper;
  safe inside callbacks for the same reason.
- `nick.script` timer deletions (`bosstelep_timer`, `spawen_zombis`,
  `bar_killer_timer_rasstrel`, disease timers), `olr_ai_trade_agree`, `olr_npc_jobs`,
  `olr_net_spawn`, `xr_effects.gen_oso_killed_ecolgs`, commented-out code: inspected;
  they either only delete timers without starting replacements in the same callback,
  run outside timer callbacks, or already covered by the same slot-identity guard.
  No additional script edits needed.

## Death news queue revert

The queue delayed formatting by 3 frames per entry, resolved victim/killer by id later,
was runtime-only (lost on load/level change) and could turn a known killer into `nil`.
`on_death` is restored as a direct synchronous call from `xr_motivator.death_callback`
and `bind_monster.death_callback`; `news_main.on_death` remains unchanged. All
`death_queue` state, functions and update/reset hooks are removed. This reverses the
archived `smooth-death-news-offline` death-news requirement; the offline batch part of
that change remains untouched.

## Monster suffix grouping

Return `monster_suffix[1..4]` groups (5, 2, 2, 2 entries) in `news_data.script`, matching
indices 2..5 of `monster_classes[clsid]`. `format_death_by_monster` picks a group index,
then picks a suffix id from that group, translates it with `tr`, and gets the matching
class form with `get_monster_name(obj, group_index + 1)`. No class lookup beyond index 5,
no empty class names, no repeated `Unknown monster name` errors.

## Mutant coefficients

In both `on_spawn_group` and `on_hero_seen` (o_type == 2):

- weak/common group (`karlik`, `flesh`, `dog`, `pseudodog`, `rat`, `boar`, `zombie`):
  `coeff = -0.65` → with `prob = 0.5` probability is negative, weak trash never floods
  the feed (same intent as AMK 1.4.1);
- strong group (`bloodsucker`, `controller`, `burer`, `giant`, `fracture`, `chimera`):
  `coeff = 0.15` → probability 0.65, slightly above baseline instead of 0.95;
- other monsters keep `coeff = 0` → baseline probability 0.5.

## docs_templates

XML already contains `st_news_manager_data_docs_template_found_4` and
`..._post_4` in both languages but the Lua template duplicated template 3.
Template 4 becomes:
`"$level #st_news_manager_data_docs_template_found_4# $item. #st_news_manager_data_docs_template_post_4#"`
and the Russian `post_3_2` typo `ЕИщите` is fixed to `Ищите`.

## Fake-news restoration

`news_fake_messages.script` is restored byte-for-byte from `52f82f33b^`. The call in
`bind_stalker.script` stays removed; the config keys `enable_fakenews`,
`min_time_fakenews`, `max_time_fakenews` remain in `olr_script_configs.ltx` and are
ready for the later call restoration. No save/load format changes.

## Encoding

All touched `.script` and `.xml` files remain Windows-1251. Editing is done with a
CP1251-safe byte round-trip; verification uses `pwsh tools/encoding/enc.ps1 detect` on
each touched file and `pwsh tools/encoding/enc.ps1 scan gamedata`.

# Proposal: fix-news-pending-and-offline-races

## Why

После фикса таймеров и регрессий новостей остались два состояния, которые ломаются
при сохранении/загрузке и при фоновой пересборке таблиц:

- `news_main.pending_daytime` и `daytime_slot` — локальные переменные Lua, а игровые
  таймеры `news_daytime_*` сохраняются в `xvars.olr`. После перезапуска игры payload
  теряется: старый таймер ничего не показывает или (при совпадении номера слота)
  может забрать новое сообщение.
- `amk_offline_alife` каждые 3 игровые минуты пересобирает `off_npcs`/`items` 512
  кадрами, обнуляя их на старте. Если в этот момент идёт `offline_pass` (батчи по 10
  жертв через `amk_offline_batch`) или trade-проход, `collect_info`/`dispatch_offline_event`
  видят частичные/пустые таблицы; `get_nearest_stalker` тоже читает полупустую
  пересборку. Плюс `reset_offline_pass()` не удаляет уже запланированный
  `amk_offline_batch`, и он может сработать после загрузки на новый пасс.

Предупреждение о `max_time_checknews` в `olr_script_configs.ltx` уже неактуально;
комментарий-предупреждение нужно убрать, значение `max_time_checknews = 2000` оставить.

## What Changes

- **`news_main.script` / `olr.script`:** `pending_daytime` и `daytime_slot` переносятся
  в `xvars.pending_daytime` и `xvars.daytime_slot`, инициализируются в
  `olr.start_game_vars()` для новой игры; для старых сохранений без этих ключей
  значения создаются лениво, номер слота поднимается выше уже сохранённых старых
  таймеров `news_daytime_N`, чтобы старый таймер не забрал новое сообщение.
- **`amk_offline_alife.script`:**
  - периодическая пересборка таблиц не стартует, пока активен `offline_pass` или
    trade-проход;
  - скан идёт в staging-таблицы и публикуется атомарно в конце, поэтому читатели
    (`get_nearest_stalker`, внешние скрипты) не видят полупустые `off_npcs/items`;
  - `reset_offline_pass()` удаляет таймер `amk_offline_batch`; перед стартом нового
    пасса старый таймер также отменяется;
  - ошибка в батче не оставляет `offline_pass` навсегда занятым (пасс корректно
    останавливается и логирует ошибку).
- **`gamedata/config/olr_script_configs.ltx`:** удалить устаревший комментарий про
  вылет при `max_time_checknews` в диапазоне 1900–2000 (само значение не менять).

## Capabilities

### Modified Capabilities

- `dynamic-news`: добавляются требования о сохранении отложенных дневных сообщений
  между загрузками и о стабильных таблицах оффлайн-симуляции во время активного пасса.

## Impact

- Areas: **scripts** and `config` (только комментарий в `olr_script_configs.ltx`).
  No shaders, spawn, assets.
- Files: `gamedata/scripts/news_main.script`, `gamedata/scripts/olr.script`,
  `gamedata/scripts/amk_offline_alife.script`,
  `gamedata/config/olr_script_configs.ltx`.
- Encoding: Windows-1251; правки через `enc.ps1`/CP1251-safe, проверка
  `enc.ps1 detect` и `enc.ps1 scan gamedata`.
- Work classification: full OpenSpec change, потому что меняются сохраняемые ключи
  `xvars` (save/load) и поведение батчинга `dynamic-news`.

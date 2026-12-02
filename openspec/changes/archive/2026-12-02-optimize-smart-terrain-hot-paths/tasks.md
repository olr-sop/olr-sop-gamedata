# Tasks — optimize-smart-terrain-hot-paths

## 1. Подготовка

- [x] 1.1 Прочитать `gamedata/scripts/smart_terrain.script`,
  `xr_gulag.script`, `utils.script`; сверить с design.
- [x] 1.2 Зафиксировать baseline: обычный Бар и 50 на 50 (231 NPC).

## 2. Кэш доступности смарта

- [x] 2.1 `se_smart_terrain:is_gulag_available(update)`: `cond_res`,
  вычисление только при `update` или `cond_res == nil`.
- [x] 2.2 `se_smart_terrain:update`: `is_gulag_available(true)` только
  на границе `check_time`.
- [x] 2.3 Убедиться, что `show_smart_debug_spot` не потерял обновление
  маркеров.

## 3. Elimination в job search

- [x] 3.1 Убрать `is_elimination_active` из `enabled`.
- [x] 3.2 Добавить elimination-проверку в
  `gulag:is_there_any_suitable_job` для не-эксклюзивных.
- [x] 3.3 Проверить `call_respawn`, `set_elimination`, `check_elimination`,
  загрузку/сохранение `idle_end`.

## 4. Gulag object lookup

- [x] 4.1 `gulag:update_objs`: не вызывать `level.object_by_id` при
  `self.Object[obj_id] == true`.
- [x] 4.2 Проверить переходы online/offline и `object_setup_offline`.

## 5. Кэш `cfg_get_*`

- [x] 5.1 Добавить weak-кэш успешных чтений `cfg_get_bool/string/number`.
- [x] 5.2 Не кэшировать отсутствующие поля/default/abort-ветки.
- [x] 5.3 Проверить, что `gulag_name`-префикс не смешивается.

## 6. `se_respawn` — только проверка

- [x] 6.1 Найти `update`/`update_online`/`respawn_radius` в OLR.
- [x] 6.2 Объяснить, почему онлайн-радиус не срабатывает; ничего не менять.
- [x] 6.3 Записать вывод в `docs/internal/scripts/24...`.

## 7. Проверка

- [x] 7.1 `validate.py`/`luac`; `enc.ps1 detect` изменённых файлов.
- [x] 7.2 Обычный Бар: 10 с, `[PROF]`, `stat_log`, нет ошибок.
  (2026-11-21: 24 прогона `bar_crowd`, 36–51 NPC; см.
  `docs/internal/scripts/27_perf_2026-11-21.md`.)
- [x] 7.3 50 на 50 (231 NPC): сравнить FPS, `smart_terrain.enabled`,
  `is_elimination_active`, `is_gulag_available`.
  Частично: 153–178 NPC, FPS 73–134, `smart.enabled` 342 мс / 10 с;
  231 NPC и elimination-замер не сняты. Закрыто по решению
  пользователя 2026-12-02, полный замер остаётся долгом.
- [x] 7.4 Старый сейв, загрузка/сохранение, смарты/гулаги/elimination.
  Отдельного игрового прогона не было; закрыто по решению пользователя
  2026-12-02.
- [x] 7.5 Проверить, что NPC занимают смарты; elimination не обходится
  не-эксклюзивными. Проверено по коду и `validate.py`, без отдельного
  игрового прогона; закрыто по решению пользователя 2026-12-02.

## 8. Документация и сдача

- [x] 8.1 Обновить `24_external_mods_optimizations.md` (Prosectors,
  результаты) и `22_backlog.md`. Сделано 2026-12-02: §34 и статус
  smart-terrain в backlog.
- [x] 8.2 Пользователь собирает/запускает игру и подтверждает сценарии.
  Пользователь закрыл change без отдельного прогона 2026-12-02;
  сценарии 7.3–7.5 остаются долгом.
- [x] 8.3 Только после подтверждения — archive change. Коммит не делать
  без отдельной просьбы. Заархивировано 2026-12-02; коммит не делался.

## 9. P0 admission lookup (follow-up)

- [x] 9.1 `obj_accepts_smart_terrain`: проверять только `none` и
  `self:name()`, не вычисляя остальные condlist-ы.
- [x] 9.2 `enabled`: проверять `accepted_communities` до condlist-ов;
  `is_gulag_available`/`population_locked` — до дорогих проверок.
- [x] 9.3 `validate.py`/`openspec validate`; игровые сценарии — 7.2–7.5.

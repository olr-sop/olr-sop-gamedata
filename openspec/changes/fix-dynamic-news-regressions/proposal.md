# Proposal: fix-dynamic-news-regressions

## Why

После серии «оптимизаций» и перевода на `#key#`-маркеры система динамических новостей
сломалась в нескольких местах:

- `olr_timers.execute_game_timer_action` удаляет слот по `idx` уже после колбэка. Если
  колбэк перезапускает свой же таймер через `del_game_timer` + `st_timer_game`
  (`news_main.check_news`), новый таймер получает тот же `idx` и сразу удаляется.
  В результате `news_check` срабатывает один раз за загрузку и больше не повторяется.
- `format_death_by_monster` был переделан под плоский `monster_suffix` из 11 элементов,
  но продолжил считать `get_monster_name(obj, m_suffid + 1)` (индексы 2..12 при массивах
  класса длиной 6). Для большей части суффиксов имя класса пустое, в лог летят ошибки,
  а группировка суффиксов по формам потеряна.
- В `docs_templates` шаблон №4 случайно скопирован с шаблона №3; в русском XML у
  `st_news_manager_data_docs_template_post_3_2` опечатка «ЕИщите».
- В `on_spawn_group` и `on_hero_seen` слабые монстры получили положительный коэффициент
  `+0.15` (вероятность выше базовой), сильные — `+0.45`. В итоге новости заполнены
  крысами и контролёрами, остальные монстры почти не встречаются.
- Очередь смертей `death_queue` отложила обработку смертей на кадры, теряет записи при
  загрузке/смене уровня и подменяет убийцу на `nil` после `level.object_by_id`;
  пользователь решил её полностью откатить.
- `news_fake_messages.script` был удалён как «unreferenced» после отключения вызова;
  файл нужно вернуть (сам вызов вернём позже отдельно).

Шаблоны с `$placeholder` сейчас не трогаем — их доделывает другой человек.
`get_weapon_type` и кэш `get_npc_name` в эту задачу не входят.

## What Changes

- **Таймеры:** в `olr_timers.script` удалять выполненный слот только если под его `idx`
  всё ещё лежит тот же слот, который исполнялся. Это чинит `news_check` и другие
  таймеры, перезапускающие себя через `del + add` внутри колбэка.
- **Очередь смертей:** полностью удалить `death_queue`, `queue_death`,
  `process_death_queue`, `reset_death_queue`, `update_death_queue`; вернуть прямой
  `news_main.on_death(victim, who)` в `xr_motivator.script` и `bind_monster.script`;
  убрать вызовы из `bind_stalker.script` и `olr.script`.
- **monster_suffix:** вернуть 4 сгруппированных массива суффиксов в `news_data.script`;
  в `format_death_by_monster` выбирать суффикс из выбранной группы и переводить его
  через `tr`.
- **docs_templates:** шаблон №4 перевести на существующие XML-ключи
  `st_news_manager_data_docs_template_found_4` / `post_4`; исправить опечатку в
  русском XML.
- **Коэффициенты монстров:** в обоих хуках (`on_spawn_group`, `on_hero_seen`) слабые
  монстры получают отрицательный коэффициент (`-0.65`), сильные — умеренный
  положительный (`+0.15`), обычные остаются на базовой вероятности.
- **Фейковые сообщения:** восстановить `gamedata/scripts/news_fake_messages.script`
  из версии до удаления `52f82f33b`; вызов в `bind_stalker.script` пока не возвращать.

## Capabilities

### Modified Capabilities

- `dynamic-news`: удаляется требование об очереди смертей с ограниченной скоростью
  (возврат к синхронному `on_death`); добавляется требование о непрерывной работе
  таймера проверки новостей; уточняется распределение вероятностей новостей о монстрах.

## Impact

- Areas: **scripts** and `config/text/rus` (XML typo fix only). No shaders, spawn,
  assets, LTX config changes.
- Files: `gamedata/scripts/olr_timers.script`, `news_main.script`, `news_data.script`,
  `bind_monster.script`, `xr_motivator.script`, `bind_stalker.script`, `olr.script`,
  restored `news_fake_messages.script`, `gamedata/config/text/rus/string_table_news_manager.xml`.
- Encoding: all touched files are Windows-1251 (no BOM); edits go through
  `tools/encoding/enc.ps1` / byte-preserving CP1251 edits, then `enc.ps1 detect` and
  `enc.ps1 scan gamedata`. The restored fake-news script keeps its original CP1251 bytes.
- Work classification: full OpenSpec change because it reverses the archived
  `dynamic-news` requirement ("Death news is processed at a bounded rate") and changes
  script behavior across several death/notification paths.

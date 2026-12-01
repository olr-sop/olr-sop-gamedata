# Tasks - optimize-condlist-parse-cache

## 1. Подготовка

- [x] 1.1 Проверить всех потребителей `parse_condlist` на мутации
  результата: `pick_section_from_condlist`, `cfg_get_switch_conditions`,
  `dialog_manager`, `surge_manager`, схемы. Мутаций после разбора нет.
- [x] 1.2 Зафиксировать контракт «только чтение» в спецификации.

## 2. Реализация

- [x] 2.1 Добавить кэш `condlist_cache[src]` в `xr_logic.parse_condlist`.
- [x] 2.2 `nil`-источник возвращать сразу, без записи в кэш.
- [x] 2.3 Не менять сигнатуру и текст ошибок разбора.

## 3. Проверка

- [x] 3.1 `validate.py`; `enc.ps1 detect` изменённого файла.
- [x] 3.2 `openspec validate --all --strict`.
- [x] 3.3 Игровой смоук: логика NPC в Баре, 20+ смартов, выброс,
  старый сейв; лог без новых ошибок. Прогоны 21–22.11 (36/40/121/222+
  NPC, Bar, save/load) и последующие трейсы не показали ошибок
  `parse_condlist`/`condlist`; кэш read-only.
- [x] 3.4 Сравнить `[PROF] cond_name` до/после. Кэш сам по себе не помог:
  горячим был `cond_name` в `try_switch_to_another_section`; добавлен
  `base_name` (`fc52def95`), нужен повторный замер.

## 4. Документация

- [x] 4.1 Обновить `26_optimization_backlog_detailed.md` и `27_perf_2026-11-21.md`.
- [x] 4.2 После игровой проверки — архивировать change.

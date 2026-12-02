# Optimize smart-terrain hot paths

## Why

Замеры OLR на 50 на 50 (231 NPC, 8.3 FPS) показали, что
`smart_terrain.enabled` занимает **2.04 s/10 с**, из них
`is_elimination_active` — **1.65 s/10 с**, а `gulag`/`smart_terrain` всё
ещё делают повторные `pick_section_from_condlist`, `level.object_by_id`
и чтения LTX в горячем пути. Нужно снять эту цену, не меняя правила
приёма NPC в смарт-террейны и не ломая сохранения.

## What Changes

- `se_smart_terrain:is_gulag_available(update)` кэширует результат
  condlist (`cond_res`) и пересчитывает его только на границе
  `check_period` (в `se_smart_terrain:update`) или при явном `update`.
- Проверка elimination переносится из `se_smart_terrain:enabled` в
  `gulag:is_there_any_suitable_job`: не-эксклюзивные NPC не получают
  работу в смарте под elimination, эксклюзивные — по-прежнему могут.
- `gulag:update_objs` не вызывает `level.object_by_id` для объектов,
  уже помеченных онлайн.
- `utils.cfg_get_bool/string/number` получают безопасный кэш успешных
  чтений по `(ini, section, field)`; отсутствующие поля и default-ветки
  не кэшируются, чтобы не менять abort/поведение.
- `se_respawn` **не меняется** в этом change: сначала проверяем, есть ли
  у OLR вообще онлайн-радиус и почему он не срабатывает.
- Никаких изменений в движке, сейвах, конфигах, шейдерах или ассетах.

## Capabilities

### New Capabilities

- `smart-terrain-job-admission`: кэширование доступности смарта и
  сохранение semantics elimination-блокировки при выдаче работ.

### Modified Capabilities

- Нет.

## Impact

- `gamedata/scripts/smart_terrain.script`
- `gamedata/scripts/xr_gulag.script`
- `gamedata/scripts/utils.script`
- `gamedata/scripts/se_respawn.script` — только чтение/проверка, без правок.
- Формат сейва не меняется: `cond_res` — runtime-поле, в пакет не пишется;
  `idle_end` сохраняется как раньше.
- Кодировка: CP1251; все вставки — ASCII, проверить `enc.ps1 detect`.
- Риск: средний. Основной контроль — сравнение `[PROF]`/`stat_log` до/после
  и проверка, что NPC не перестали занимать смарты и elimination-лок
  не обходится.

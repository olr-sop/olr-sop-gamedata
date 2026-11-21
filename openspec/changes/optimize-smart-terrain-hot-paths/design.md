# Design — smart-terrain hot paths

## Context

Замеры 50 на 50 (231 NPC, 8.3 FPS) в OLR:

- `smart_terrain.enabled` — 2.04 s/10 с;
- `is_elimination_active` — 1.65 s/10 с;
- `is_gulag_available` — 158 ms/10 с;
- `xr_logic.pick_section_from_condlist` — 64 ms/10 с;
- `gulag`/`smart_terrain` содержат `level.object_by_id` в циклах.

Prosectors 1.7 (`repo_clones/Prosectors`, `develop`, `3c0af1d`) решает
похожие места:

- `se_smart_terrain:is_gulag_available(update)` кэширует `cond_res`;
- elimination проверяется в `gulag:is_there_any_suitable_job`, а не в
  `enabled`;
- `gulag:update_objs` не ищет `level.object_by_id` для уже известных
  онлайн-объектов;
- `ini_cache`/`cfg` кэши.

Мы переносим только эти идеи, не архитектуру Prosectors.

## 1. Кэш `is_gulag_available`

### Сейчас

```lua
function se_smart_terrain:is_gulag_available()
    if self.gparams.cond then
        local bb = xr_logic.pick_section_from_condlist(db.actor_proxy, self, self.gparams.cond) ~= nil
        self:show_smart_debug_spot(bb)
        return bb
    else
        self:show_smart_debug_spot(true)
        return true
    end
end
```

### Цель

```lua
function se_smart_terrain:is_gulag_available(update)
    local result
    if self.gparams.cond then
        if update or self.cond_res == nil then
            self.cond_res = xr_logic.pick_section_from_condlist(
                db.actor_proxy, self, self.gparams.cond) ~= nil
        end
        result = self.cond_res
    else
        result = true
    end
    self:show_smart_debug_spot(result)
    return result
end
```

- `cond_res` — runtime-поле, не сохраняется.
- `enabled`/`suitable` вызывают без `update` — берут кэш.
- `se_smart_terrain:update` вызывает `is_gulag_available(true)` только на
  границе `check_period` (50 с в OLR).
- `show_smart_debug_spot` остаётся на каждом вызове, чтобы не менять
  поведение маркеров; сама функция уже троттлит карту.

### Изменение `update`

Сейчас:

```lua
if self:is_gulag_available() then
    if self.check_time < game.get_game_time() then
        self.check_time = game.get_game_time() + check_period
        for ... end
    end
end
```

Цель:

```lua
if self.check_time < game.get_game_time() then
    self.check_time = game.get_game_time() + check_period
    if self:is_gulag_available(true) then
        for ... end
    end
end
```

Проверка condlist переносится на тот же 50-секундный гейт, что и обход
NPC. Поведение «смарт недоступен → NPC не обновляются» сохраняется.

## 2. Elimination в job search

### Сейчас

`se_smart_terrain:enabled`:

```lua
if self:is_elimination_active() then
    return false
end
```

Это вызывает `game.get_game_time()` на каждый `enabled`.

### Цель

Убрать проверку из `enabled`, добавить её в
`gulag:is_there_any_suitable_job`:

```lua
function gulag:is_there_any_suitable_job(npc_info, exclusive)
    if self.smrttrn:is_elimination_active()
        and not (exclusive or npc_info.exclusive) then
        return false
    end
    for i, job in ipairs(self.Job_avail_in_state) do
        ...
    end
end
```

- `is_elimination_active` short-circuit: `idle_end == nil` → без
  `game.get_game_time()`.
- Эксклюзивные NPC по-прежнему могут зайти (как в Prosectors).
- `call_respawn` продолжает проверять elimination.
- `gulag:check_elimination`/`set_elimination` не меняются; `idle_end`
  остаётся в сейве.

## 3. `gulag:update_objs`

Сейчас `level.object_by_id` вызывается для каждого NPC:

```lua
cl_obj = level.object_by_id(obj_id)
online = cl_obj ~= nil
if self.Object[obj_id] ~= true and not online then ...
```

Цель:

```lua
if self.Object[obj_id] ~= true then
    cl_obj = level.object_by_id(obj_id)
    if not cl_obj then self:object_setup_offline(obj_id) end
end
```

`Object[obj_id] == true` уже означает «в оффлайне/известен», повторный
поиск не нужен.

## 4. Кэш `utils.cfg_get_*`

`cfg_get_bool/string/number` при каждом вызове делают
`section_exist`/`line_exist`/`r_*`. Добавляем weak-кэш успешных чтений:

```lua
local cfg_cache = setmetatable({}, {__mode = "k"}) -- ini -> section -> field -> value
```

- ключ — `char_ini` (userdata); значения — только успешно прочитанные
  поля;
- отсутствующие поля и default-ветки **не** кэшируются, чтобы не менять
  `abort`/поведение;
- `gulag_name`-префикс учитывается в ключе или не кэшируется;
- сброс не нужен: `spawn_ini`/`system_ini` статичны; weak-ключи не текут.

Если по замерам `cfg_get_*` не в горячем пути, кэш всё равно безопасен,
но эффект будет небольшим.

## 5. `se_respawn` — только проверка

В этом change **не меняем** `se_respawn`. Нужно проверить:

- есть ли в OLR вообще `update_online`/`respawn_radius`;
- почему `se_respawn` не срабатывает в онлайн-радиусе;
- не является ли это следствием `update()`/`on_register`/`sleep`.

### Результат проверки (2026-11-21)

- `bind_respawn.script:38` действительно вызывает
  `self.se_respawn:update_online()` каждый онлайн-апдейт биндера.
- `se_respawn:update_online()`:
  - `respawn_radius == nil` → return;
  - `respawn_radius == -1` → `sim_statistic.respawn_enabled(self,false)` и
    return;
  - `db.actor:position():distance_to(self.position) >= self.respawn_radius`
    → `execute()`, иначе `respawn_enabled(false)`.
- `respawn_radius` по умолчанию `-1` (`r_num(..., "respawn_radius", -1)`).
- В `gamedata/config/**` **нет ни одного** `respawn_radius` (grep по
  `*.ltx`/`*.script`), поэтому у всех респавнеров онлайн-режим отключён.
- Вывод: «в онлайн-радиусе не срабатывает» — это текущее задуманное
  поведение; чтобы включить, надо добавить `respawn_radius` в секции
  `[respawn]` конкретных респавнеров, а не менять `update_online`.
- Отдельная оптимизация: `update_online` можно гейтить по времени
  (например, 10 с, как в Prosectors), но сначала нужно решить, нужен ли
  онлайн-спавн вообще.

## Risks

- Кэш condlist на 50 с может задержать реакцию смарта на смену условий.
  Для job search это допустимо: NPC не должен мгновенно реагировать на
  каждом кадре; проверить на сценариях с выбросом/сменой отношений.
- Elimination в `is_there_any_suitable_job` должно покрывать все пути
  принятия; проверить `register_npc`, `smart_terrain_accepts_obj`,
  `find_nearest_suitable_obj`.
- `gulag:update_objs` не должен пропустить выход NPC в офлайн; проверить
  `Object[obj_id]` transitions.
- `cfg_get_*` кэш не должен скрывать изменения custom data; ключ по
  `char_ini` и только успешные чтения.

## Test plan

1. `luac`/parse check, `enc.ps1 detect` для изменённых скриптов.
2. Обычный Бар, 10 с: `[PROF]` top, `stat_log`, отсутствие ошибок.
3. 50 на 50 (231 NPC): `smart_terrain.enabled`, `is_elimination_active`,
   `is_gulag_available`, FPS/physics; сравнить с 8.3 FPS baseline.
4. Проверить, что NPC занимают смарты, elimination-лок не обходится
   не-эксклюзивными, эксклюзивные проходят.
5. Старый сейв: загрузка, смарты, гулаги, elimination после боя.
6. Откат: вернуть три функции/строки; `cond_res` — runtime, сейв не
   затрагивается.

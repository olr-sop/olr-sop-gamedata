# Smooth death news and offline simulation

## Why

Замеры 21.11 (121 NPC, 84 смерти) показывают синхронные пачки:

- `xr_motivator.death_callback` — max 25.9 мс, avg 3.9 мс;
- `news_main.on_death` — max 24.2 мс, avg 3.1 мс;
- `amk_offline_alife.offline_alife` — max 25.4 мс, avg 13.8 мс;
- `on_monsters_found` 23.7 мс, `set_npc_health` 21.5 мс,
  `olr.kill_offline_stalker` 21.3 мс.

Это редкие, но заметные хиты во время боя. Нужно размазать
форматирование новостей о смертях и офлайн-проход по кадрам/тикам,
не меняя игровое состояние и формат сейва.

## What Changes

- `news_main`: очередь смертей `death_queue`; `queue_death` хранит
  **id**, а не объекты; `process_death_queue(limit)` вызывает
  `on_death` порциями.
- `xr_motivator:death_callback` и `bind_monster` ставят смерть в
  очередь вместо прямого `news_main.on_death`.
- `bind_stalker:update` вызывает `news_main.update_death_queue()`;
  обрабатывается 1 смерть раз в 3 кадра, очередь ограничена.
- `amk_offline_alife`: `offline_alife` запускает проход и обрабатывает
  первые 10 жертв; следующие 10 — по таймеру `amk_offline_batch`
  раз в игровую секунду. Один event на проход, как раньше.
- `pass_objs` кэш объектов живёт один батч, а не весь проход.

## Capabilities

### New Capabilities

- `dynamic-news`: ограниченная по времени обработка новостей о смертях
  и пачечная офлайн-симуляция без изменения игрового состояния.

### Modified Capabilities

- нет.

## Impact

- `gamedata/scripts/news_main.script`
- `gamedata/scripts/xr_motivator.script`
- `gamedata/scripts/bind_monster.script`
- `gamedata/scripts/bind_stalker.script`
- `gamedata/scripts/amk_offline_alife.script`

Кодировка CP1251, правки только ASCII/CP1251. Формат сейва не
меняется; очереди и pass-state runtime-only. Риски: новости о смерти
появляются на 1–3 с позже; офлайн-проход занимает несколько секунд;
объект может быть release до обработки — тогда новость пропускается.

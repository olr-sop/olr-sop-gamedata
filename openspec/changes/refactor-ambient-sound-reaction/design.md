# Design: refactor-ambient-sound-reaction

## Context

- OLR's old `xr_motivator.script` bound `callback.sound` for every stalker and tried to
  emulate hearing with `check_sound`, `set_sight(look.point, sound_position)` and a
  random per-NPC timer plus `pcall`. After the CoP sight-manager port, that direct sight
  target fights `state_mgr`/movement and, for sounds behind a walking NPC, visibly
  wrenches the head/upper body. The engine already provides native NPC sound/danger
  reactions, so the script only needs ambient voice flavor.
- `hear_something` means the NPC suspects a hostile presence ("What was that?").
  `nothing_there` means a sound happened but there is no immediate danger (e.g.
  "Mutants are roaming").
- `CScriptEntity::process_sound_callbacks` (`script_entity.cpp`) delivers `who` as a Lua
  game object to the bound callback once per frame from the engine sound queue.

## Goals / Non-Goals

**Goals:**

- Remove every scripted look/head/torso reaction to sound.
- Keep `state_mgr.script` and `state_mgr_direction.script` untouched from the repository
  baseline.
- Play only the two atmospheric voice lines, selected by relation/type/visibility/range,
  attention chance, stance and per-NPC voice cooldown.
- Remove `pcall`, timer tables, `hit()` aggression crutches and module-level state.
- Keep the sound callback cheap: classify sound bits before object queries, avoid
  per-sound table allocations, and keep transient candidate state in scalar fields.
- No save/load changes; all new state is transient binder state.

**Non-Goals:**

- Scripted investigation, movement, cover or facing behavior.
- CoP `xr_hear`/`on_soundN` migration, `state_mgr_direction` sync, monster sound
  callbacks, or engine changes.
- Replacing the engine's native NPC sound/danger reactions.

## Decisions

### D1. Voice-only callback intake in `xr_motivator.script`

- Constants at top: `hear_candidate_lifetime = 500` ms, local `mrandom` upvalue,
  numeric mode ids (`HEAR_ENEMY_NEAR`/`HEAR_ENEMY_FAR`/`HEAR_NEUTRAL`/`HEAR_MONSTER`)
  and cached `clsid`/`snd_type`/`bit_and` values.
- Per-binder scalar fields initialized in `__init`: `hear_mode = nil`,
  `hear_priority = 0`, `hear_power = 0`, `hear_dist = 0`, `hear_time = 0`,
  `hear_voice_until = 0`. No module-level timer tables and no candidate table allocation
  per sound.
- `classify_hear_sound(sound_type)` maps sound bits to numeric kinds (`quiet`, `bullet`,
  monster kinds, `other`, or `0` for ignored) without creating `recognize_sound` strings.
- `hear_callback(self, obj, who, sound_type, sound_position, sound_power)` (colon method:
  implicit `self` is the binder context, explicit `obj` is the NPC game object):
  - cheap guards first: object/who valid, alive; cooldown `hear_voice_until <= now`;
    scheme not `remark`/`wounded`/`actor_dialogs`; source not self/rat; source is an
    alive stalker/monster/actor; classify sound and drop ignored/step sounds before any
    position/visibility query;
  - for stalker sources, determine enemy relation early and drop non-actionable sound
    kinds; then run `best_enemy`, car/wounded/protected checks;
  - distance `<= 150`; `visible = obj:see(who)` only when the branch needs it;
  - classifies only voice-triggering modes:
    - enemy stalker unseen quiet handling (`WPN_empty`/`WPN_reload`/`ITM_drop`/`ITM_use`):
      `HEAR_ENEMY_NEAR` if `dist <= 8 * sound_power` and `<= 60 m`, else
      `HEAR_ENEMY_FAR` if `dist <= 20 * sound_power` and `<= 90 m`;
    - non-enemy stalker/actor unseen `BULLET` with `dist <= 40 m`: `HEAR_NEUTRAL`;
    - monster unseen, non-`MST_step`, `dist > 25 * sound_power` and `<= 60 m`:
      `HEAR_MONSTER`;
  - `queue_hear_candidate(self, mode, sound_power, who_dist)` stores priority
    (`HEAR_ENEMY_NEAR = 2`; others `1`), mode, power, distance and `time_global()` in
    the binder fields. Higher priority wins, equal priority latest wins. No `set_sight`,
    no voice playback and no state mutation here.

### D2. Update-time attention roll and voice playback

- `motivator_binder:update` calls `self:update_hear()` before `state_mgr:update()` when
  the object is alive and `self.hear_mode ~= nil`; without a queued candidate the
  update path costs one field check.
- `update_hear` drops the candidate if older than `hear_candidate_lifetime`, voice
  cooldown active, no state manager/`sm.combat`, dead/wounded, `best_enemy()` or
  `best_danger()`, `sm.look_object ~= nil`, forbidden scheme, or the state has
  `state.direction`/non-idle animation.
- `hear_chance(mode, power, dist, sm)`: `HEAR_ENEMY_NEAR` `0.60` within `4 * power` else
  `0.40`; `HEAR_ENEMY_FAR` `0.20`; `HEAR_NEUTRAL` `0.30`; `HEAR_MONSTER` `0.15`;
  multiply by `1.15` when standing/idle or `0.85` when moving; cap at `0.95`. Failed
  roll discards the candidate with no voice and no cooldown.
- `apply_hear(mode, now)` only plays voice through the local `play_hear_voice` helper:
  - `HEAR_ENEMY_NEAR`, `HEAR_ENEMY_FAR`, `HEAR_NEUTRAL` -> `hear_something`
    (`5-10 s` cooldown);
  - `HEAR_MONSTER` -> `nothing_there` (`15-25 s` cooldown);
  - suppressed by `silent_level()`, `zombied` community, or an already playing sound
    object; `play_no_feedback` targets the NPC object.
- No `hit()`, `stop_play_sound`, `set_sight` or movement/look calls remain in the sound
  path.

### D3. Baseline state manager

- `gamedata/scripts/state_mgr.script` and `gamedata/scripts/state_mgr_direction.script`
  are restored to the repository baseline; the transient hear fields/methods and
  direction priority logic are removed.
- The NPC simply continues its current animation/path; if the engine considers the sound
  a danger or visual stimulus, its own AI reacts normally.

### D4. Cleanup and save-load

- `clear_callbacks` clears `callback.sound` and sets `self.hear_mode = nil` alongside the
  existing callbacks; `net_destroy` already calls `clear_callbacks`.
- The `hear_*` fields are binder-only transient fields and are not saved; old saves load
  unchanged.

## Risks / Trade-offs

- Ambient voice lines are now rarer and never guaranteed: visibility, distance/power,
  chance roll, stance modifier and voice cooldown all gate them. Tune the chance table
  in `hear_chance` or ranges in `hear_callback` if needed.
- Removing scripted look means the NPC will no longer turn toward a heard sound unless
  the engine AI itself decides to; this is intentional because native reactions are
  preferred over the old unnatural head wrenching.
- `hear_something` and `nothing_there` are voice-only flavor; they must not become a
  backdoor to re-enable scripted sight in this change.

## Encoding / Verification

- Target script is `gamedata/scripts/xr_motivator.script` (Windows-1251). Work from a
  UTF-8 copy made with `enc.ps1 read`; write back with `enc.ps1 write <target>
  -FromPath`; existing Cyrillic text is preserved by the round-trip check. New comments
  are ASCII.
- Verification: `pwsh tools/encoding/enc.ps1 detect gamedata/scripts/xr_motivator.script`
  reports `cp1251 ok lost=0`; `git diff --check` is clean; grep confirms no `pcall`,
  timer tables, `set_sight`/`hear_look`/`set_hear_target`, or `hit()` in the sound path;
  `state_mgr.script` and `state_mgr_direction.script` show no diff; user runs `luac -p`
  and verifies in game with logs.

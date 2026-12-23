# Proposal: refactor-ambient-sound-reaction

## Why

OLR inherited an OGSE/AMK "hearing" system that directly drove `set_sight` from
`callback.sound`. After the CoP sight-manager port this looks wrong in motion: an NPC
walking keeps turning/wrenching the head and upper body toward every filtered sound,
especially sounds behind it, because the script attempts a sight target that the normal
`state_mgr`/movement layer never intended for arbitrary rear sounds. The engine already
has native NPC sound/danger reactions, so the script no longer needs to simulate hearing
with sight. Only two atmospheric voice themes are wanted: `reac_hear` (suspected
hostile presence) and `reac_nothing` (ambient sound, no immediate danger).

## What Changes

- Remove the scripted sound-driven look completely: no `set_sight` from sound callbacks,
  no transient hear target in `state_mgr`, and no `state_mgr_direction` changes. Revert
  `state_mgr.script` and `state_mgr_direction.script` to the repository baseline.
- Replace the old timer/`pcall` blocker in `xr_motivator.script` with intake-only
  `hear_callback` plus update-time voice selection:
  - `reac_hear` for suspected hostile presence: unseen enemy quiet handling
    (`WPN_empty`/`WPN_reload`/`ITM_drop`/`ITM_use`) within the existing scaled near/far
    ranges, and unseen bullet impacts (`BULLET`) from a non-enemy stalker/actor within
    40 m;
  - `reac_nothing` for ambient sound without current danger: unseen non-step monster
    sounds beyond the attack range up to 60 m;
  - voice themes resolve through `sound_theme`/`script_sound.ltx` with the NPC's own
    voice prefix instead of hardcoded sound paths;
  - per-event attention chance based on distance/power and standing/moving state,
    per-NPC voice cooldown, `silent_level()` suppression, and the existing filters for
    forbidden schemes, combat/enemy/wounded/protected/scripted states.
- Remove the old `hit()` aggression crutch and never trigger forced aggression; engine
  AI/danger handles actual reactions.
- Clear `callback.sound` in `clear_callbacks`/`net_destroy`; transient per-binder fields
  are not saved.
- Out of scope: CoP `xr_hear`/`on_soundN`, `state_mgr_direction` migration, monster
  `callback.sound`, and any engine change.

## Capabilities

### New Capabilities

- `ambient-sound-reaction`: voice-only atmospheric NPC reactions to selected sounds
  (`reac_hear` suspicion, `reac_nothing` ambient), without scripted head/torso
  turning.

### Modified Capabilities

None. No existing capability requirements are changed.

## Impact

- Areas: **scripts** only. No config, shaders, spawn or asset changes.
- Files: `gamedata/scripts/xr_motivator.script`, `gamedata/scripts/sound_theme.script`
  (`reac_hear` theme enabled); `state_mgr.script` and `state_mgr_direction.script` are
  restored to the baseline (no effective diff); `script_sound.ltx` already contains the
  `reac_hear_rnd`/`reac_nothing_rnd` sections and is unchanged.
- Encoding: touched `.script` is Windows-1251; edits go through
  `tools/encoding/enc.ps1` (`read` -> UTF-8 working copy -> `write -FromPath` ->
  `detect`). Existing Cyrillic text is preserved; no reference restore is needed.
- Verification: `enc.ps1 detect` on touched scripts, grep checks for removed sight/timer
  code, `openspec validate refactor-ambient-sound-reaction --strict`, user runs
  `luac -p` and checks in-game behavior/logs.

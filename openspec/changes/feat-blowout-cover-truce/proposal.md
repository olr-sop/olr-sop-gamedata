# Proposal: feat-blowout-cover-truce

## Why

During a blowout every stalker runs to a cover, including enemies. Today the hideout
enemy policy is both ineffective and too weak:

- `olr_ai_hideout` installs its enemy callback before `xr_combat_ignore` does, so the
  combat_ignore callback overwrites it. The hideout wrapper never runs.
- Even if it ran, it only ignores enemies farther than `forget_dist` (130 m). Two enemies
  that share a cover stay `best_enemy` to each other, keep `script_combat` alive and can
  resume fighting the moment the surge ends.
- `finalize` releases the cover and normal logic resumes immediately, so enemies that
  sheltered together can start combat inside the same cover.

Required behavior: during a blowout nobody fights, even in the same cover; after the
blowout NPCs leave the cover and only after a short truce may they fight again.

## What Changes

- Install the `olr_ai_hideout` enemy callback **last**, after `xr_combat_ignore`, and
  re-install it on every `configure_schemes` (spawn/load).
- During surge phases 1-3 the hideout callback ignores **all** enemies for non-protected
  NPCs (`enable_memory_object(enemy, false)`, return `false`). The old distance rule and
  the `forget_dist` setting are removed.
- Add a post-surge combat cooldown: for `post_surge_ignore` seconds after phase 0,
  enemies are still ignored. The default is 60 seconds (recommended range 60-120).
- NPCs are not forcibly moved after the blowout: the hideout action ends at phase 0 and
  each NPC resumes its own scheme (walker/camp/remark/etc.) and disperses naturally.
- New config key in `[olr_ai_hideout]`: `post_surge_ignore`.

`olr_protected` NPCs keep their current behavior (surge does not affect them). Traders and
zombied remain excluded from the hideout scheme.

## Capabilities

### New Capabilities

- `blowout-cover-behavior`: how stalkers acquire, keep and drop enemies around a blowout,
  including the in-cover truce and the post-blowout scatter window.

### Modified Capabilities

None.

## Impact

- Areas: **scripts** and **config** (`gamedata/config/olr_script_configs.ltx`). No shaders,
  spawns or assets.
- Scripts: `olr_ai_hideout.script`, `xr_logic.script`.
- Encoding: scripts and config are Windows-1251; edits use
  `tools/encoding/enc.ps1` (UTF-8 working copy -> `write -FromPath` -> `detect`). No
  reference text restore is needed.
- Behavior: enemies stop fighting during a blowout, remain passive for the cooldown, then
  resume normal behavior. `olr_protected` NPCs are explicitly out of the truce.
- Save/load: no new persistent state. The truce timers are script locals and reset on
  load; a save made inside the truce window may resume without the remaining truce. This
  is accepted and documented in design.
- Verification: `luac -p`, encoding detect, in-game two-hostile-NPC blowout test; user
  runs the game and luac by default.

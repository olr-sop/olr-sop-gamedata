# Spec Delta: ambient-sound-reaction

## Purpose

Define voice-only atmospheric stalker reactions to ambient sounds: selected suspicious
or ambient sounds may trigger one of two vocal lines, with smart filtering and cooldowns,
but never a scripted head/torso turn or artificial aggression.

## ADDED Requirements

### Requirement: Sound events schedule voice, not sight

A sound event SHALL only validate and record a pending voice candidate for the NPC. It
SHALL NOT directly change the sight target, head/torso orientation, or movement state,
and SHALL NOT use a protected-call wrapper or random timer-table gating.

#### Scenario: Qualifying sound schedules a voice candidate

- **WHEN** a living stalker receives a sound event that passes the source, type,
  visibility, distance, scheme and state filters
- **THEN** the event is recorded as a pending candidate and no look, pose or movement
  changes occur during the callback

#### Scenario: No script sight changes

- **WHEN** any sound event is processed
- **THEN** the sound system never calls `set_sight`, never writes a transient look
  target into `state_mgr`/`state_mgr_direction`, and never turns the NPC's head or torso
  toward the sound

### Requirement: Relevance filtering selects meaningful voice triggers

The voice reaction SHALL filter by source relation, sound type, visibility and distance
so only atmospheric lines with a sensible cause are selected.

#### Scenario: Suspicious hostile noise plays the hear reaction

- **WHEN** an enemy stalker makes an unseen empty/reload/drop/use sound within the
  scaled near or far range, or a non-enemy stalker/actor makes an unseen `BULLET` impact
  within 40 metres
- **THEN** the candidate is eligible for the `reac_hear` voice theme (`[reac_hear_rnd]`,
  suspected hostile presence)

#### Scenario: Ambient monster noise plays the nothing reaction

- **WHEN** an unseen monster makes a non-step sound beyond its attack range and within
  60 metres
- **THEN** the candidate is eligible for the `reac_nothing` voice theme
  (`[reac_nothing_rnd]`, ambient sound occurred, no immediate danger)

#### Scenario: Irrelevant sounds are ignored

- **WHEN** the sound is from the NPC itself, a rat, a dead source, a visible source, a
  non-enemy quiet handling noise or friendly gunfire, an ordinary step, a sound beyond
  the configured range, a forbidden scheme (`remark`, `wounded`, `actor_dialogs`), or a
  wounded/protected/combat NPC
- **THEN** no voice candidate is recorded

### Requirement: Attention and voice cooldowns keep reactions occasional

An eligible candidate SHALL pass a per-event attention chance and a per-NPC voice
cooldown before a line is played; a failed roll SHALL discard the candidate silently
without a cooldown change.

#### Scenario: Attention chance

- **WHEN** an eligible candidate is evaluated
- **THEN** the chance is `0.60`/`0.40` for close/far enemy quiet noise, `0.20` for far
  enemy quiet noise, `0.30` for unseen bullet impact, and `0.15` for ambient distant
  monster noise; standing/idle NPCs use `x1.15`, moving NPCs `x0.85`, and the chance is
  capped at `0.95`

#### Scenario: Voice cooldown and silence controls

- **WHEN** a voice line is played or the level is in the silent-level exception
- **THEN** `reac_hear` starts a `5-10 s` cooldown and `reac_nothing` starts a
  `15-25 s` cooldown; the silent-level exception suppresses voice reactions, already
  playing NPC sounds are not interrupted (no `stop_play_sound`), and zombied NPCs do
  not play voice lines

### Requirement: No artificial hit or forced aggression

The ambient sound system SHALL NOT apply a fake hit, damage, or aggression trigger to
make the NPC notice the heard source; gameplay reactions remain owned by the engine AI
and danger systems.

#### Scenario: No fake hit

- **WHEN** any sound candidate is accepted and a voice line is selected
- **THEN** the script does not call `hit`, does not apply damage/impulse, and does not
  force an enemy relation or combat state

### Requirement: Per-NPC reaction state is cleaned up

Pending voice state SHALL live only with the NPC binder and SHALL be discarded when the
NPC is destroyed; the sound callback SHALL be cleared on destroy.

#### Scenario: Stalker leaves the level

- **WHEN** a stalker binder is destroyed
- **THEN** its `callback.sound` callback is cleared and its pending candidate and voice
  cooldown are gone so a reused id cannot inherit stale state

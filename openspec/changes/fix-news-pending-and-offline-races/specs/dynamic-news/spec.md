# Spec Delta: dynamic-news

## ADDED Requirements

### Requirement: Pending daytime news survives save and load

Deferred morning/evening/night news SHALL store its payload and slot counter in saved
`xvars` (`xvars.pending_daytime`, `xvars.daytime_slot`) so pending messages survive a
full game restart and save load.

#### Scenario: Pending message is shown after restart

- **WHEN** a daytime news message is scheduled, the game is saved, fully restarted, and
  the save is loaded
- **THEN** the saved `news_daytime_*` timer fires
- **AND** the message is read from `xvars.pending_daytime` and shown if the current day
  period matches its period

#### Scenario: Old save has leftover daytime timers

- **WHEN** an older save has timers named `news_daytime_<number>` but no
  `xvars.pending_daytime` / `xvars.daytime_slot`
- **THEN** init creates an empty pending table and starts the new slot counter above
  the highest legacy timer number
- **AND** legacy timers cannot consume a newly scheduled message

#### Scenario: Period changed while pending

- **WHEN** the saved message fires after the day period changed (for example after
  sleeping)
- **THEN** the entry is removed from `xvars.pending_daytime` and no news is shown

### Requirement: Offline pass uses a stable NPC table generation

Offline simulation SHALL NOT rebuild `off_npcs`/`items` while an offline pass or trade
pass is active, and a periodic rebuild SHALL publish its tables atomically so readers do
not observe a partially filled generation.

#### Scenario: Rebuild is deferred during an active pass

- **WHEN** the 3-game-minute table rebuild threshold is reached while `offline_pass` or
  `trade_flag` is active
- **THEN** the rebuild does not start
- **AND** it starts on a later update after the pass finishes

#### Scenario: Atomic table publication

- **WHEN** a periodic scan is in progress
- **THEN** `off_npcs` and `items` continue to point to the previous complete generation
- **AND** at scan completion both globals are switched to the newly built staging tables
  in one step before `npc_tables_ready` becomes true

#### Scenario: Reset cancels pending batch timer

- **WHEN** `reset_offline_pass()` is called or a new pass starts
- **THEN** any pending `amk_offline_batch` timer is removed
- **AND** a stale timer cannot continue a new pass or run without a pass

#### Scenario: Batch error does not wedge the pass

- **WHEN** an error occurs while processing an offline batch
- **THEN** the error is logged and `offline_pass` is cleared instead of remaining active
  forever

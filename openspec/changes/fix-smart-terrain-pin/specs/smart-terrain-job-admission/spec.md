# Spec Delta: smart-terrain-job-admission

## ADDED Requirements

### Requirement: Pinned NPCs do not leave by stay timer

A smart terrain SHALL NOT unregister an NPC when `stay_end` expires if the NPC is
pinned. An NPC is pinned when it is explicitly bound to this smart terrain
through `[smart_terrains]` (`npc_info.exclusive`) or when it is protected by
`olr_protected` (`olr_protected.is_no_offline_alife_obj(npc_info.name)`).

#### Scenario: Explicitly bound NPC keeps its smart after stay_end

- **WHEN** an exclusive NPC's `stay_end` has passed while it stays in its smart terrain
- **THEN** the smart terrain does not unregister it by the stay timer
- **AND** the NPC keeps the same smart terrain and job

#### Scenario: Protected non-exclusive NPC keeps its smart after stay_end

- **WHEN** an NPC listed in `olr_protected` is registered in a smart terrain without an explicit `[smart_terrains]` binding and its `stay_end` has passed
- **THEN** the smart terrain does not unregister it by the stay timer

#### Scenario: Condition failure still unregisters a pinned NPC

- **WHEN** a pinned NPC has a per-smart condition (`npc_info.cond`) and that condition no longer holds
- **THEN** the smart terrain unregisters the NPC as before

#### Scenario: Smart removal still unregisters pinned NPCs

- **WHEN** the smart terrain becomes unavailable and `remove_gulag()` runs
- **THEN** all occupants, including pinned NPCs, are unregistered as before

### Requirement: Pinned NPCs are not displaced during job admission

A smart terrain SHALL NOT treat a job occupied by a pinned NPC as displaceable
during job search, SHALL skip pinned occupants in kick selection, and SHALL
reject the new candidate cleanly when no non-pinned suitable occupant exists
instead of aborting.

#### Scenario: Exclusive candidate is not admitted on expectation of kicking a pinned occupant

- **WHEN** `is_there_any_suitable_job(npc_info, true)` scans jobs whose occupants are only pinned
- **THEN** those jobs are not reported as suitable for displacement
- **AND** the candidate is not admitted through that smart terrain

#### Scenario: Pinned occupant is not kicked

- **WHEN** a new NPC registers in a smart terrain and `kick_someone_non_exclusive()` scans occupants
- **THEN** pinned occupants are skipped even if their job suits the newcomer
- **AND** a non-pinned non-exclusive occupant whose job suits the newcomer may still be displaced as before

#### Scenario: No displaceable occupant rejects candidate without abort

- **WHEN** a new NPC reaches `register_npc()` and no non-pinned suitable occupant can be displaced
- **THEN** `kick_someone_non_exclusive()` returns false
- **AND** `register_npc()` clears the candidate's smart terrain and returns without adding it to the gulag
- **AND** the script does not call `abort()`

# smart-terrain-job-admission Specification

## Purpose
Defines smart-terrain admission under load: the availability condlist is cached and recomputed only on the refresh boundary, while the elimination lock is enforced during job search so non-exclusive NPCs cannot bypass it and exclusive NPCs still can.

## Requirements

### Requirement: Cached availability between refresh points

The smart terrain SHALL cache the result of its availability condlist and
SHALL refresh that cache at a bounded interval, without changing the
availability rule itself.

#### Scenario: Repeated admission checks reuse the cache

- **WHEN** `enabled` or `suitable` is called repeatedly for the same smart
  terrain within one refresh interval
- **THEN** the cached availability result is used
- **AND** the condlist is not re-evaluated on every call

#### Scenario: Refresh recomputes availability

- **WHEN** the smart terrain update reaches the configured check period
- **THEN** the availability condlist is evaluated again
- **AND** the cached result and the debug availability marker reflect the
  new result

### Requirement: Elimination lock applies to non-exclusive candidates

While a smart terrain is under elimination, it SHALL reject non-exclusive
candidates in job search, while exclusive candidates MAY still be admitted.

#### Scenario: Non-exclusive candidate is rejected

- **WHEN** the gulag is under an active elimination lock and an NPC is not
  exclusive to this smart terrain
- **THEN** the gulag reports no suitable job for that NPC

#### Scenario: Exclusive candidate is not blocked by elimination

- **WHEN** the gulag is under an active elimination lock and an NPC is
  exclusive to this smart terrain
- **THEN** the elimination lock does not by itself reject the NPC

#### Scenario: Expired elimination returns to normal admission

- **WHEN** the elimination deadline has passed
- **THEN** the lock no longer blocks non-exclusive candidates
- **AND** normal job admission rules apply

### Requirement: Elimination state remains persisted

The elimination deadline SHALL continue to be saved and loaded with the
smart terrain state; the caching change SHALL NOT alter the save format.

#### Scenario: Load preserves an active lock

- **WHEN** a save is loaded while a smart terrain has an active elimination
  deadline
- **THEN** the loaded smart terrain still rejects non-exclusive candidates
  until that deadline passes

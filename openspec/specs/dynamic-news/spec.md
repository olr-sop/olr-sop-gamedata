# dynamic-news Specification

## Purpose
Defines how death news and offline simulation stay smooth under mass deaths: gameplay-critical death handling remains synchronous, news is formatted from a bounded id queue, and offline passes are split into timed batches without changing the save format.

## Requirements

### Requirement: Death news is processed at a bounded rate

Gameplay-critical death handling SHALL remain synchronous, but the
formatting and queueing of death news SHALL be processed in bounded
portions instead of one burst per mass death.

#### Scenario: A mass death does not format all news in one frame

- **WHEN** several stalkers or monsters die in the same frame
- **THEN** their news entries are queued by id
- **AND** formatting runs for at most one entry every few frames
- **AND** scheme/death callbacks, smart terrain updates and loot release
  still run synchronously

#### Scenario: Queue is bounded

- **WHEN** the death queue reaches its limit
- **THEN** one entry is processed immediately to make room
- **AND** the queue size does not grow without bound

#### Scenario: Missing victim is skipped

- **WHEN** a queued victim has already been released
- **THEN** the entry is skipped
- **AND** no error is raised

### Requirement: Expensive offline simulation is batched

The offline simulation pass SHALL process a bounded number of victims
per call and SHALL preserve the existing "one event per pass" behavior.

#### Scenario: Pass is split into batches

- **WHEN** `offline_alife` starts a pass over many offline stalkers
- **THEN** it processes one bounded batch
- **AND** the remaining victims are processed by a follow-up timer
- **AND** a second pass does not start while the first is active

#### Scenario: First event ends the pass

- **WHEN** a victim in the batch dispatches an offline-found event
- **THEN** the pass ends
- **AND** the remaining victims are not processed

#### Scenario: Object cache does not outlive a batch

- **WHEN** a batch starts
- **THEN** its object lookup cache is empty
- **AND** the cache is cleared when the batch ends

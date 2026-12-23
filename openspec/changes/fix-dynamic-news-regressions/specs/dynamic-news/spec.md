# Spec Delta: dynamic-news

## REMOVED Requirements

### Requirement: Death news is processed at a bounded rate
**Reason**: The runtime death queue delayed formatting, was lost on load/level change,
resolved victim/killer by id later (potentially losing a known killer), and the user
requested a full revert to synchronous `on_death` handling.
**Migration**: No save migration needed; death callbacks call `news_main.on_death`
directly again and `death_queue` runtime state/functions are removed.

## ADDED Requirements

### Requirement: Dynamic news check timer keeps rescheduling

The dynamic news check timer SHALL schedule its next run from inside its callback so
that checks continue for the whole game session, and a timer callback that replaces a
timer with the same name SHALL NOT have the newly created timer discarded.

#### Scenario: Self-rescheduled timer survives its callback

- **WHEN** `news_main.check_news()` runs from the `news_check` timer and schedules the
  next `news_check` timer
- **THEN** the old timer slot is removed
- **AND** the newly created `news_check` timer remains active with its new delay
- **AND** subsequent `check_news()` calls continue at the weighted 180..2000 game
  second interval

#### Scenario: Repeated checks do not leave the feed dead

- **WHEN** several game timers elapse across a long session without reloading
- **THEN** `news_check` fires repeatedly, drains `table_spawned` /
  `table_killed_by_actor` and calls `on_news` when at least 7 game minutes have passed

### Requirement: Mutant spawn and hero-kill news is tiered by species

Monster spawn news and hero-kill news SHALL apply species coefficients so that weak
common mutants do not dominate the feed and strong mutants are only moderately more
likely than baseline mutants.

#### Scenario: Weak common mutants do not flood news

- **WHEN** a group of weak common mutants (rat, karlik, flesh, dog, pseudodog, boar,
  zombie) spawns or is seen killed by the actor
- **THEN** its probability coefficient is negative (`-0.65`) and no news is produced
  under the baseline `prob = 0.5`

#### Scenario: Strong mutants are moderated

- **WHEN** a strong mutant (bloodsucker, controller, burer, giant, fracture, chimera)
  spawns or is seen killed by the actor
- **THEN** its coefficient is `+0.15` and the probability is `0.65`, below the former
  `0.95` and close to the baseline `0.5` of ordinary mutants

# scheme-condlist-parsing Specification

## Purpose

Define how `xr_logic` parses and reuses condlist source strings: one immutable
parsed table per distinct source, evaluated by scheme and dialog code without
mutating the cache.

## Requirements

### Requirement: Parsed condlists are reused by source string

`xr_logic.parse_condlist` SHALL cache the parsed table by its source string
and SHALL return that table for repeated calls with an identical source,
without changing the parse result.

#### Scenario: Repeated parse reuses the cached table

- **WHEN** `parse_condlist` is called twice with the same `src`
- **THEN** the second call returns the cached table
- **AND** the source is not tokenized again

#### Scenario: Distinct sources stay distinct

- **WHEN** two different source strings are parsed
- **THEN** each source gets its own parsed table
- **AND** a cache hit for one source does not affect the other

### Requirement: Cached condlists are read-only

Callers SHALL treat the returned condlist table as read-only; evaluating a
condlist SHALL NOT mutate the cached table or its entries.

#### Scenario: Evaluation does not mutate the cache

- **WHEN** `pick_section_from_condlist` evaluates a cached condlist
- **THEN** the cached table and its entries remain unchanged
- **AND** the next evaluation uses the same cached table

#### Scenario: Nil source keeps the old behavior

- **WHEN** `parse_condlist` receives a nil source
- **THEN** it returns nil
- **AND** no cache entry is created

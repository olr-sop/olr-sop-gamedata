# Design

## Context

`xr_logic.parse_condlist` is called from scheme switching, dialogs, surge and
trade paths. The source string fully determines the parsed table; `npc`,
`section` and `field` are only used for diagnostics on syntax errors. Before
this change every call re-tokenized the same source.

See `proposal.md` for the measured hot path.

## Goals / Non-Goals

**Goals:**

- Reuse a parsed condlist for repeated calls with the same `src`.
- Keep the parsed result identical to the old parser.
- Keep evaluation free of side effects on the cached table.

**Non-Goals:**

- Precompiling condlists outside Lua.
- Changing the condlist syntax or `pick_section_from_condlist`.
- Adding an eviction policy; the cache is bounded by the number of distinct
  LTX source strings loaded in the level/session.

## Decisions

### Cache key is the source string

`src` is the only input that affects the parse result. Caching by
`npc/section/field` would duplicate identical tables for every object and field
without improving correctness. The cache is a plain Lua table keyed by `src`;
`nil` sources return `nil` and never create an entry.

### Cached tables are read-only

`pick_section_from_condlist` only reads `infop_check`, `infop_set` and
`section`. No caller mutates those entries. The contract is documented next to
the cache and in the capability spec; any future mutation must clone the table
at the call site.

### No eviction in this change

The distinct source count is small (logic sections and dialog conditions), and
the cache lives with the Lua state for the level. Eviction would add complexity
without a measured memory problem. If a future content set grows the cache,
a size cap can be added without changing the parse contract.

## Risks / Trade-offs

- [A caller mutates a cached condlist] → Keep evaluation read-only; review new
  callers. If mutation is required, clone the table explicitly.
- [A malformed source is cached before the syntax error is reported] → The
  parser aborts on malformed input; no successful cache entry is created for a
  failed parse.
- [Cache survives a config reload] → Lua state is recreated on level/script
  reload; the cache is not persisted.

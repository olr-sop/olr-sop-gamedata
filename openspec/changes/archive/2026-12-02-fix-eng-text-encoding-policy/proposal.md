# Proposal

## Why

X-Ray stores and renders all gamedata strings as Windows-1251 (`XR_INTERNAL_CODEPAGE = 1251` in `xrCore/UnicodePath.h`). English localization under `gamedata/config/text/eng/**` was kept as UTF-8, so typographic characters (`, `, —, …, №) reached the renderer as multi-byte UTF-8 sequences and were displayed as mojibake. The 22 non-ASCII files were re-encoded to Windows-1251 on 2026-12-02, but their XML declarations were left as `encoding="UTF-8"`.

That mismatch is not cosmetic. `TiXmlBase::GetChar` in `xray/xrXMLParser/tinyxml.h` takes the character length from `utf8ByteTable` by the first byte and copies that many bytes without validating continuation bytes. A CP1251 byte in the range `0xC2–0xF4` close to a closing tag makes the parser consume the `<`, and `TiXmlElement::Parse` fails with `Error reading end tag`. The game reproduced this on `st_ui_dev_menu.xml`; the same simulation finds 7 broken text nodes in 4 files (`st_ui_dev_menu`, `stable_game_credits`, `string_table_general`, `ui_st_mm`).

With `encoding="windows-1251"` TinyXML uses legacy mode (`length = 1` always) and reads the CP1251 bytes verbatim, exactly like `text/rus`. The declaration must therefore match the bytes.

## What Changes

- **Encoding policy:** `gamedata/config/text/eng/**` is **Windows-1251 bytes with a matching `encoding="windows-1251"` XML declaration**, the same as `text/rus`. `gamedata/shaders/**` stays UTF-8; all other text under `gamedata/**` stays Windows-1251.
- **Gamedata:** 94 `text/eng` XML declarations are changed to `windows-1251`; `stable_storyline_info_bar.xml` has no declaration and is unchanged. Text bytes stay CP1251; the earlier mojibake repair stays.
- **`tools/encoding/enc.ps1`:** target for `text/eng` stays `cp1251`; the path-specific `UTF-8` declaration exception is removed, so `convert`, `write` and `fix-xml` always align declarations with the bytes. Help text describes the rule.
- **Documentation:** `OLR/AGENTS.md`, root `AGENTS.md`, `OLR/tools/encoding/README.md`, `OLR/tools/encoding/BASELINE.md`, `OLR/openspec/config.yaml` and two internal notes describe the matching declaration and the TinyXML constraint.
- No scripts, shaders, spawns or assets are touched. No text needs restoring from a reference source.

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `gamedata-encoding`: the "Encoding policy" requirement is replaced by "Encoding targets per area"; `gamedata/config/text/eng/**` moves from UTF-8 to Windows-1251 with a matching declaration, and the declaration scenario now applies to every gamedata XML file.

## Impact

- `gamedata/config/text/eng/**` — 94 XML declarations updated; 95 files verified as CP1251/ASCII.
- `tools/encoding/enc.ps1` — policy comment, declaration helper, help text.
- `AGENTS.md`, `OLR/AGENTS.md`, `OLR/tools/encoding/README.md`, `OLR/tools/encoding/BASELINE.md`, `OLR/openspec/config.yaml`, `docs/internal/engine/22_shadow_quality_variants.md`, `tools/stalker_tools/docs/xr_logic/PLAN.md`.
- `openspec/specs/gamedata-encoding/spec.md` after archive.
- This is an OpenSpec change rather than git-only work because it changes a documented, repository-wide encoding contract and the behavior of a shared tool.

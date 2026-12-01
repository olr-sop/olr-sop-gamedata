# Design

## Context

See `proposal.md` — Why. Constraints that shape the approach:

- `xrCore/UnicodePath.h`: `XR_INTERNAL_CODEPAGE = 1251`; fonts and UI text are CP1251.
- `xrXMLParser.cpp` loads the file into memory and calls `TiXmlDocument::Parse`. TinyXML copies text bytes verbatim; the `encoding=` attribute selects UTF-8 or legacy parsing.
- `TiXmlBase::GetChar` (`xray/xrXMLParser/tinyxml.h`) uses `utf8ByteTable[*p]` and copies that many bytes **without validating continuation bytes**. In UTF-8 mode, CP1251 bytes `0xC2–0xF4` are treated as 2–4-byte leads. Near a closing tag the parser consumes the `<`, and `TiXmlElement::Parse` raises `Error reading end tag` (reproduced on `st_ui_dev_menu.xml`; simulation finds 7 nodes in 4 files).
- In legacy mode (`encoding` other than UTF-8/UTF8) `GetChar` returns `length = 1` and the bytes are copied unchanged — this is how `text/rus` parses.
- Current data: 95 `text/eng` XML files, 21 CP1251 + 74 ASCII, no mojibake; 94 declarations were `UTF-8`, 1 file has no declaration.

## Goals / Non-Goals

**Goals:**

- Make `text/eng` parse and render exactly like the other CP1251 gamedata.
- Keep the policy, tooling and documentation consistent with the bytes.
- Eliminate the `Error reading end tag` crash without an engine rebuild.

**Non-Goals:**

- No change to the engine's TinyXML in this change. Validating continuation bytes in `GetChar` would make UTF-8 declarations over CP1251 bytes safe, but it requires a separate engine change and a rebuild.
- No text changes; the conversion and mojibake repair are already applied.
- No change to shaders, scripts, spawns or assets.

## Decisions

1. **Declarations match the bytes: `encoding="windows-1251"`.**
   This makes TinyXML use legacy mode and removes the class of parse failures. Alternative (keep UTF-8 and patch `GetChar`) was rejected for this change because it requires an engine rebuild and a separate repository change; it remains the option if UTF-8 declarations are ever required again.

2. **Tooling is byte-aligned again.**
   `Get-PolicyEncoding` returns `cp1251` for `text/eng`, and `Get-XmlDeclarationLabel` derives the label from the target (`UTF-8` for UTF-8, `windows-1251` otherwise). `convert`, `write` and `fix-xml` therefore cannot create a mismatched declaration.

3. **No per-file exceptions.**
   `stable_storyline_info_bar.xml` has no XML declaration and starts with its root element. It parses in legacy mode and is left as is; every other file declares `windows-1251`.

**Encoding contract for this change:**

| Item | Value |
| --- | --- |
| Source encoding | UTF-8 for the 22 non-ASCII `text/eng` files (before 2026-12-02) |
| Target encoding | Windows-1251, no BOM |
| XML declaration | `encoding="windows-1251"` |
| Verification | `pwsh tools/encoding/enc.ps1 scan gamedata/config/text/eng`; declaration census; a byte-level TinyXML `GetChar` simulation; `openspec validate --all --strict` |

## Risks / Trade-offs

- **The engine still has the latent `GetChar` bug** → Mitigated for gamedata by matching declarations. Any future file that declares UTF-8 while containing CP1251 bytes will fail; documented in `AGENTS.md`.
- **A later `convert -To utf8` on `text/eng` would reintroduce the crash** → The policy target is `cp1251`, so `auto` keeps CP1251; only an explicit `-To utf8` does it, and the spec now forbids it.
- **Generic XML tools** → Now decode the files correctly, because the declaration matches the bytes.

## Migration Plan

1. Revert the declaration exception in `enc.ps1`.
2. Run `enc.ps1 fix-xml gamedata/config/text/eng -Write -Backup` (94 files updated).
3. Update the policy documents and validate.
4. Rollback: `git checkout -- gamedata/config/text/eng` plus the temporary backup in `%TEMP%\olr-enc-backup\<stamp>`.

## Open Questions

None.

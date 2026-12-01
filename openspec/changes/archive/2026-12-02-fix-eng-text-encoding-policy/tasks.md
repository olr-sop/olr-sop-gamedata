# Tasks

## 1. Encoding policy and tooling

- [x] 1.1 Change `Get-PolicyEncoding` in `tools/encoding/enc.ps1` so
  `gamedata/config/text/eng/**` targets `cp1251`; verify with
  `pwsh tools/encoding/enc.ps1 detect gamedata/config/text/eng/ui_st_others.xml`
  that the target column reads `cp1251` and the action is `ok`.
- [x] 1.2 Remove the `text/eng` UTF-8 declaration exception from
  `Update-XmlDeclaration`/`Get-XmlDeclarationLabel`, so declarations always match
  the bytes; verify that `convert -To cp1251` on a temporary copy writes
  `encoding="windows-1251"`.
- [x] 1.3 Update the policy comment and help text in `tools/encoding/enc.ps1`;
  verify `pwsh tools/encoding/enc.ps1 help` states that declarations must match
  the bytes.

## 2. Gamedata declarations

- [x] 2.1 Run `pwsh tools/encoding/enc.ps1 fix-xml gamedata/config/text/eng -Write -Backup`
  and verify that 94 declarations read `encoding="windows-1251"` and
  `stable_storyline_info_bar.xml` stays without a declaration.
- [x] 2.2 Verify that all text bytes are still CP1251 and the mojibake repair is
  intact: `pwsh tools/encoding/enc.ps1 scan gamedata/config/text/eng` reports no
  damage, no mojibake and no policy mismatches.

## 3. Documentation

- [x] 3.1 Update `OLR/AGENTS.md` (encoding summary, table, repository map, config
  conventions) for `windows-1251` declarations and the TinyXML constraint;
  verify no statement claims `text/eng` keeps a UTF-8 declaration.
- [x] 3.2 Update the encoding table in the workspace `AGENTS.md`; verify the
  `OLR/gamedata/config/text/eng/**` row reads Windows-1251.
- [x] 3.3 Update `OLR/tools/encoding/README.md`, `OLR/tools/encoding/BASELINE.md`,
  `OLR/openspec/config.yaml` and the two internal notes; verify
  `rg -n "text/eng" OLR/tools/encoding OLR/AGENTS.md AGENTS.md` shows no UTF-8
  target for `text/eng`.

## 4. Verification

- [x] 4.1 Declaration census: verify 94 files declare `windows-1251`, one has no
  declaration, and zero declare UTF-8.
- [x] 4.2 Run a TinyXML `GetChar` simulation: verify no text node under
  `text/eng` can overshoot a closing tag in legacy mode.
- [x] 4.3 Run `openspec validate --all --strict` and verify it passes.
- [x] 4.4 User launches the game and verifies that the dev menu, the credits,
  `ui_st_mm` language names and `string_table_general` item names load without
  `Error reading end tag` and display Cyrillic correctly.

## Workflow follow-up

- Archive the change after the user confirms the in-game load.

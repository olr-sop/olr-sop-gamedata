# Spec Delta

## REMOVED Requirements

### Requirement: Encoding policy
**Reason**: The old policy stored `gamedata/config/text/eng/**` as UTF-8. The engine renders CP1251, so English punctuation reached the UI as mojibake, and TinyXML in UTF-8 mode misparses CP1251 bytes near closing tags (`Error reading end tag`). The directory is now Windows-1251 with a matching `encoding="windows-1251"` declaration.
**Migration**: No file migration is required; the non-ASCII files were converted to CP1251 and the declarations were aligned with `tools/encoding/enc.ps1 fix-xml`. Use the updated policy for future edits.

## ADDED Requirements

### Requirement: Encoding targets per area
The repository SHALL define one encoding target per area: `gamedata/shaders/**` is UTF-8; `gamedata/config/text/**` and all other text under `gamedata/**` are Windows-1251; every gamedata XML declaration SHALL name the encoding of its bytes.

#### Scenario: Shader source is UTF-8
- **WHEN** a shader file under `gamedata/shaders/` is created or edited
- **THEN** it is stored as UTF-8 and may contain Cyrillic comments

#### Scenario: Game data text is CP1251
- **WHEN** a `.script`, `.ltx`, `.xml` or other text file under `gamedata/**` outside `shaders/` is created or edited
- **THEN** it is stored as Windows-1251 with no UTF-8 BOM

#### Scenario: Pure ASCII is accepted
- **WHEN** a text file contains only ASCII characters
- **THEN** the scanner accepts it without conversion because it is valid in both encodings

#### Scenario: English localization is CP1251
- **WHEN** an XML file under `gamedata/config/text/eng/` is created or edited
- **THEN** its bytes are Windows-1251 and its declaration says `encoding="windows-1251"`

#### Scenario: Russian localization is CP1251
- **WHEN** an XML file under `gamedata/config/text/rus/` is created or edited
- **THEN** it is stored as Windows-1251 and its declaration says `encoding="windows-1251"`

#### Scenario: XML declaration matches the bytes
- **WHEN** any gamedata XML file is saved or converted
- **THEN** its `encoding=` declaration names the encoding of the bytes, because TinyXML uses it to choose UTF-8 or legacy parsing

#### Scenario: English localization parses in legacy mode
- **WHEN** TinyXML loads an XML file under `gamedata/config/text/eng/`
- **THEN** the file declares `windows-1251`, TinyXML reads one byte per character, and closing tags are found after CP1251 text

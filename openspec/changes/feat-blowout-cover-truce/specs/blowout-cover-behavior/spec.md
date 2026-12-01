# Spec Delta

## Purpose

Defines how stalkers handle enemies around a blowout: no combat in a shared cover, a
post-blowout combat cooldown, and a return to their own schemes once the blowout ends.

## ADDED Requirements

### Requirement: In-cover truce during blowout
During blowout phases 1-3, a non-protected stalker SHALL ignore every enemy, including an enemy that occupies the same cover.

#### Scenario: Hostile pair in one cover
- **WHEN** blowout phase 1 starts while two hostile stalkers are assigned to the same cover
- **THEN** neither stalker selects the other as an enemy and neither starts combat

#### Scenario: Existing enemy is dropped
- **WHEN** a stalker already has an enemy when blowout phase 1 starts
- **THEN** the stalker drops that enemy, disables memory of it, and does not re-acquire it during phases 1-3

### Requirement: Protected NPCs keep normal enemy handling
A stalker protected from blowout effects SHALL NOT be forced to ignore enemies by the cover truce.

#### Scenario: Protected stalker during blowout
- **WHEN** a protected stalker has an enemy during blowout phase 1
- **THEN** the cover truce does not drop that enemy

### Requirement: Post-blowout combat cooldown
After blowout phase 3 ends, a non-protected stalker SHALL continue to ignore all enemies for the configured `post_surge_ignore` duration.

#### Scenario: Cooldown window
- **WHEN** blowout phase 3 ends
- **THEN** the stalker acquires no enemy for the configured cooldown duration

#### Scenario: Cooldown expiry
- **WHEN** the cooldown duration expires
- **THEN** normal enemy selection and combat resume

### Requirement: Normal schemes resume after the blowout
When blowout phase 3 ends, the hideout action SHALL end and the stalker SHALL resume its own logic scheme without being forcibly moved by the hideout system.

#### Scenario: NPC returns to its scheme
- **WHEN** phase 3 ends and the stalker was holding in a cover
- **THEN** the hideout action ends and the stalker moves according to its walker, camp, remark or other active scheme

### Requirement: Configurable cooldown
The post-blowout cooldown SHALL be configurable through the `[olr_ai_hideout]` section key `post_surge_ignore`.

#### Scenario: Configured value is used
- **WHEN** the configuration sets `post_surge_ignore`
- **THEN** the cooldown uses that value instead of the default

# Repository Stewardship

## Purpose
Keep the public engine reproducible without publishing private workspace data or confusing source sync with media backup.

## Requirements

### Requirement: Separate public engine and private workspace
The publishing workflow MUST verify the destination owner, repository visibility and remote branch SHA before reporting a successful sync.
Only generic tooling, documentation and public-safe fixtures belong in the public engine. Credentials, local inventory, SQLite workspaces, private presets and production media remain excluded. A private workspace can pin the engine as a submodule.

#### Scenario: Sync completion
- **WHEN** a source branch is pushed
- **THEN** the published ref is compared with the intended commit and the visibility must match the destination (public engine or private workspace).

### Requirement: Track upstream provenance without accidental vendoring
The repository MUST record upstream URLs, licenses and installed revisions in upstream-lock.json while excluding upstream checkout directories.
Updating first-party documentation does not automatically update upstream software. Existing vendor modifications must not be reset to satisfy a pin.

#### Scenario: Newer upstream version exists
- **WHEN** upstream HEAD differs from the recorded revision
- **THEN** documentation reports it as an available update, not as installed or tested

### Requirement: Keep documentation aligned with executable behavior
The repository MUST index its canonical specs, architecture, setup, operational boundaries and verification evidence.
Historical verification remains dated; no obsolete no-GUI/no-Git statement is presented as current. Claims about live models, media review and remote sync require evidence at those respective layers.

#### Scenario: New editor capability
- **WHEN** a first-party capability changes
- **THEN** its spec, user documentation and relevant verification mapping are updated together

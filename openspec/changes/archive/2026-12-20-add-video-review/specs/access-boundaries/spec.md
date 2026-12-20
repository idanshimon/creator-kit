## ADDED Requirements

### Requirement: Explicit external reader permission
The review CLI MUST require both an absolute executable path and `--allow-cloud` to launch an external adapter.

#### Scenario: No consent
- **WHEN** `video analyze` receives `--adapter` without `--allow-cloud`
- **THEN** it refuses before executing the program.

#### Scenario: Trusted external reader selected
- **WHEN** the operator explicitly authorizes the adapter
- **THEN** it receives the source path and sampled intervals with JPEG paths, and only model identification and validated sample notes are accepted as annotations.

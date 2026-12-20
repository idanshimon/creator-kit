# Video review

## Purpose

`creator_tools/video.py` turns a local recording into a reusable shot review. The editor selects shot IDs for a validated cut; optional readers can describe footage but cannot set edit times or source paths.

## Requirements
### Requirement: On-demand local evidence
The CLI MUST work without inference by default and save evidence in a new review directory.

#### Scenario: Inspect dependencies
- **WHEN** `video capabilities` runs
- **THEN** it reports local executable paths or absence without contacting model services or promising access.

#### Scenario: Inspect a captioned recording
- **WHEN** `video analyze` processes local footage with source-timed captions
- **THEN** `review.json` associates overlapping cues with each interval, distinguishes cuts from time windows, records silence intervals and source digests, and references only successfully sampled JPEGs.

#### Scenario: Limit sampling
- **WHEN** the interval count exceeds `--max-frames`
- **THEN** the timeline retains unsampled intervals with null frames and uses no more than the selected budget (default 24, allowed 1–120).

### Requirement: Optional observations and graceful degradation
The reviewer MUST keep optional annotations distinct from measurements and retain local evidence if a reader fails.

#### Scenario: Local vision requested
- **WHEN** `--ollama` selects a supported installed local vision model
- **THEN** the reader submits sampled images to the loopback service, not audio, captions or a video stream.

#### Scenario: Reader unavailable or returns invalid IDs
- **WHEN** the optional reader fails or sends duplicate or unknown sample IDs
- **THEN** the review reports local mode with a warning and does not switch providers.

### Requirement: Reuse saved evidence
The CLI MUST derive descriptions and ranked candidates from the saved review without additional model calls.

#### Scenario: Compare shots
- **WHEN** `video describe` and `video highlights` read a completed review
- **THEN** descriptions retain shot IDs and any notes, while ranking uses overlapping cue count plus non-silent fraction, with zero audio contribution for video without audio and ties ordered by source time.

### Requirement: User-selected edit plans
The planner MUST export only selected intervals in the requested order as a validated version-1 edit plan, without rendering.

#### Scenario: Reverse two shots
- **WHEN** the operator requests `video plan` with `--pick 2 1`
- **THEN** shot 2 precedes shot 1, supplied captions are marked for retiming and annotations cannot override source paths or times.

#### Scenario: Stale or invalid selection
- **WHEN** the source or subtitle digest changes, a pick is unknown or repeated, or the timeline violates the editor limits
- **THEN** no new plan is written.

## ADDED Requirements

### Requirement: Match displayed orientation and distinguish detector errors
The shared media helpers MUST account for quarter-turn display matrices and reject failed FFmpeg detection passes.

#### Scenario: Portrait phone video
- **WHEN** a 320 by 240 stream has 90-degree display rotation
- **THEN** the probe reports a display width of 240 and height of 320.

#### Scenario: Detection fails
- **WHEN** silence or scene detection exits nonzero
- **THEN** the analyzer reports an error rather than treating it as a successful run with zero detections.

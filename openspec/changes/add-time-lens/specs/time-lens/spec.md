## ADDED Requirements

### Requirement: One shared time cursor
The page MUST move the map, reading, history, question counts and table together, and MUST restore that view from its link.

#### Scenario: Moving to an earlier period
- **WHEN** a reader moves the slider or selects a period in the history chart
- **THEN** every view shows that period and the address records it

### Requirement: Missing data stays missing
The renderer MUST keep null values as gaps and MUST NOT turn them into zero or fill them in.

#### Scenario: An item without a figure
- **WHEN** an item lacks a map figure for the period shown
- **THEN** it leaves the map, is named below it, and reads as a dash elsewhere

#### Scenario: Misleading input
- **WHEN** a series has the wrong length, a nonfinite number, an unknown metric or a negative size
- **THEN** validation fails before any file is created

### Requirement: Expectations are separate from results
The page MUST draw an expected range only after the last period and MUST label it as an expectation.

#### Scenario: Comparing items
- **WHEN** a reader compares items
- **THEN** the expected range is not drawn

### Requirement: Offline and repeatable
The output MUST be one self-contained HTML file, MUST NOT replace an existing file, and MUST record identically on repeat.

#### Scenario: Recording
- **WHEN** the page is recorded twice
- **THEN** both recordings step through the same states

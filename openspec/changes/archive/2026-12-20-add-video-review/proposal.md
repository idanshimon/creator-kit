# Review existing footage before editing

> Backfilled 2026-12-20 after implementation in `f586287` on the review branch. This change is not an announcement of a release.

## Why

Selecting shots should not require a model subscription or repeated uploads. A saved review lets the editor compare measurements and suggestions before choosing footage.

## What Changes

- Add `video capabilities`, `analyze`, `describe`, `highlights` and `plan` to the CLI.
- Detect phone rotation and report failed detectors instead of silently treating errors as empty results.

## Capabilities

### New Capabilities

- `video-review`: inspect local recordings, optionally annotate samples and plan a cut from selected IDs.

### Modified Capabilities

- `bounded-editing`: account for rotation and analysis errors in the shared media helpers.
- `access-boundaries`: require affirmative consent to run external footage readers.

## Impact

`creator.py`, `creator_tools/video.py`, `creator_tools/editing.py` and `tests/test_video.py`. No new mandatory packages, browser controls, scheduled requests or vendor upgrades.

## Safety Impact

Reviews contain local paths, images and possibly speech text. External executables are trusted by the operator, not sandboxed. They may upload the whole recording. Model output is not a timeline.

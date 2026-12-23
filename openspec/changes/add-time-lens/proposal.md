# Compare many items over time on one cursor

## Why

The kit can explain one number, monitor a pipeline or run a cockpit. It has no page for asking who is moving, and how items compare, across many periods.

## What Changes

- Add `time-lens validate` and `time-lens render` to the CLI, with optional `--video`.
- Add a synthetic example, a guide and a browser check.

## Capabilities

### New Capabilities

- `time-lens`: an offline page where one time cursor drives a map, a plain-words reading and a history chart.

## Impact

`creator.py`, `creator_tools/time_lens.py`, `templates/time-lens/`, `tests/test_time_lens.py` and `studio-ui/verify-time-lens.mjs`. No new package, network call or change to another renderer.

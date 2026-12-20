## Context

The existing FFmpeg editor accepts bounded version-1 plans. An editor needs source-time evidence and a way to select clips without delegating edit authority to a provider.

## Goals / Non-Goals

**Goals:** local analysis, inspectable files, optional notes and explicit selection. **Non-Goals:** new Studio UI, automated publishing, bundled cloud accounts, continuous monitoring, face tracking or exact model-derived timing.

## Decisions

1. Keep version-1 `review.json` and sampled JPEGs separate from the edit plan. Join captions by overlap. Distinguish scene cuts from time windows. Sample near interval midpoints, not every frame.
2. Use an explicitly selected loopback vision model for stills or one trusted external process for an operator-approved read. Retain measured intervals and warnings on reader failure. Do not retry via another service.
3. Rank by cue count plus fraction above the silence threshold, not subjective quality. Use explicit IDs and the existing validator for the timeline. Recheck input digests at plan creation.

## Risks / Trade-offs

- Samples miss short actions. Check the source before committing to a cut.
- SHA-256 detects input drift, not malicious review edits. Only use trusted review folders.
- Model output can be inaccurate. Do not substitute it for FFmpeg measurements or assume a still-image reader heard audio.

See [operator guide and adapter schema](../../../../docs/VIDEO.md).

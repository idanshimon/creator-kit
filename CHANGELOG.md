# Changelog

## Time Lens

- Add `time-lens validate|render`: one offline page where a shared time cursor drives a map of many items, a plain-words reading and a history chart, with questions, comparison, shareable links and exact video capture.

## 2026-12-20 — Video review

- Add local shot reviews, source-time captions, optional local vision or explicit external annotations, and selection-to-edit-plan export. No background model checks.
- Honor quarter-turn phone video display metadata and surface FFmpeg detector failures instead of reporting empty detections.

## Motion Lab

- Add `motion create --template lab` for an offline SVG micro-interaction gallery using the existing GSAP pin.

## Studio dependency refresh

- HyperFrames 0.9.46, OpenMontage 2e003e6, GSAP 3.15.1, React 19, and D3 7.9.2. Archify remains 3.2.0.
- Pin Kokoro 0.6.1 and provision the checksum-verified English model-files-v1.1 cache during full bootstrap.

## 2026-11-16 — Archify 3.2

- Archify 2.16.0 → 3.2.0 (new lock; redesigned reader, Route/Lens, node index, five more diagram types upstream).
- Chapters: Archify 3 no longer draws `meta.views`, so the kit adds its own chapter bar (All, chapters, Play, note;
  `window.CreatorChapters`) on `Archify.focus.setMany`, styled with Archify's theme variables. `story`,
  `presenter`, `full` and `--showcase-bridge` / `--video` use it.
- New `outline` part hides Archify 3's node index (hidden in every template except `full`).
- Wrapper sets the `meta.output` Archify 3 requires and runs it from the private temp dir.
- Verified: 241 unit tests, `verify-diagrams.mjs`, `verify-diagram-templates.mjs`, and a 1080p `--video` render whose frames show All → 1 → 2 → 3.

## 2026-11-13 — First release

- CLI (`creator.py`): narration (Kokoro, Qwen3-TTS, Chatterbox, F5, Azure Speech with key
  or Entra), GSAP motion, frame-exact page recording (`showcase`), Archify diagrams, data
  stories, Mission Control and Pipeline Control dashboards, living wall, 74 brand styles
  with `design-check`, edit plans with captions and music ducking, optional Azure OpenAI
  adapters.
- Browser Studio editor (`studio-ui`) with revisions, undo/redo, draft/final renders.
- `scripts/bootstrap.sh` installs everything at pinned revisions; `scripts/smoke.sh`
  proves narration → motion → MP4 end to end.
- Agent skills in `skills/` and a full bootstrap guide in `AGENTS.md`.

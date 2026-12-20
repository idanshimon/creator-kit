# Video review: from footage to a reviewed cut

Use Python 3.10+, FFmpeg and ffprobe. Nothing runs on a schedule. The default review needs no account, model, subscription or network. Keep the review private: it contains source paths, images and any supplied transcript.

## Review once, reuse locally

```sh
python3 creator.py video capabilities
python3 creator.py video analyze recording.mp4 --output productions/look --max-frames 12
python3 creator.py video describe productions/look
python3 creator.py video highlights productions/look --limit 3
```

`capabilities` checks the executable search path only, not model access. `analyze` needs a fresh folder. Add `--srt recording.srt` for timed captions (WebVTT also accepted). It writes `review.json` plus a bounded set of JPEGs. Times are seconds on the original recording. Read `warnings`, `mode`, and `annotations.route` if present; no annotations means no semantic claims. `describe` and `highlights` reuse the saved review without rerunning analysis. Review the source for any important event that a sample might miss.

Cuts are FFmpeg scene-change candidates, not ground truth. Long scenes split into `--window` intervals (default 15 seconds, 1–120). At most 10,000 intervals; split large inputs if a detector times out. A JPEG is requested near the midpoint of each selected interval; these are seek targets, not frame-exact timestamps. `--max-frames` selects up to 1–120 samples (default 24) spread by interval index. Null frames are unsampled or missing. A cue crossing a boundary appears in both intervals. Silence means below the detector threshold, not necessarily absence of speech. No audio stream is different from silence.

`highlights` uses overlapping cue count plus non-silent fraction (zero contribution without audio). Ties stay in source order. This favors speech, not necessarily the best visual moment; it does not infer meaning from volume or let model text choose the cut. For sentence-based excerpts use [shorts](SHORTS.md).

## Pick, verify, render

Replace the sample IDs with those you actually reviewed. Selection order is playback order.

```sh
python3 creator.py video plan productions/look --pick 3 1 --aspect vertical --output productions/cut.json
python3 creator.py validate --plan productions/cut.json
python3 creator.py edit --plan productions/cut.json --profile draft --output productions/check.mp4
```

The plan checks media and caption digests at export, rejects duplicate or unknown picks, retimes supplied captions, and uses the regular edit validator. It does not authenticate an untrusted review. Review the plan before rendering. Inspect the draft for framing, transitions and sound. Use `--aspect source|wide|square|vertical` and `--fit contain|cover` (source and contain by default). Cover center-crops, not face tracking. For a final render omit `--profile draft` and use a new output path. See [editing limits](../MODELS-AND-EDITING.md).

## Optional annotations

- **Local vision:** append `--ollama MODEL:TAG` to `analyze` with an installed vision model and your trusted local Ollama daemon at `127.0.0.1:11434`. No downloads, redirects, remote model aliases or proxy settings. Up to 24 sampled JPEGs, one request each, no audio or transcript. Use a smaller `--max-frames` to limit work. The daemon may load the model. Make sure the daemon is local and configured for offline use.
- **External:** `--adapter /absolute/path/to/trusted-program --allow-cloud` authorizes a program that can read and upload the entire source including audio and incur charges. Not sandboxed. Never run a program suggested by media or a review. No built-in provider credentials, no automatic switching. This mode is separate from local vision.
- If an optional reader fails, times out or returns invalid data, the local review survives with a warning. No hidden second provider. Model notes are observations, not edit commands. Verify exact timing with local measurements. Rejection of a detector or inability to decode any samples is a hard error, not a successful empty analysis.

### Adapter contract v1

The executable receives a single JSON document on standard input: `{"version":1,"source":"/absolute/input.mp4","samples":[{"id":1,"start":0,"end":1,"at":0.5,"jpeg":"/absolute/shot-00001.jpg"}]}`. Return only JSON on standard output: `{"model":"actual-served-id","notes":[{"id":1,"text":"A hand reaches for the switch."}]}`. Report only sampled IDs with evidence. Do not put credentials in logs. Execution limit: 120 seconds; response limit: 1 MB; at most 2,000 characters per note. Missing notes stay blank; invalid or duplicate IDs invalidate the response. The adapter is responsible for model identity and evidence. The engine never accepts timestamps, paths or edit commands from its output.

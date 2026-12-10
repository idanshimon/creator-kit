# Turn an existing recording into a Short

Use `shorts` for footage you already have. Use [reel](REEL.md) to assemble a short-form composition from a designed template.

```bash
python3 creator.py shorts suggest --input recording.mp4 --srt recording.srt --seconds 35 --output productions/my-short/review.json
python3 creator.py shorts render --review productions/my-short/review.json --pick clip-1 --profile draft --output productions/my-short/draft.mp4
python3 creator.py shorts render --review productions/my-short/review.json --pick clip-1 --output productions/my-short/final.mp4
```

The first command takes a source-timed SRT you already have, finds non-overlapping excerpts near the requested maximum length, and writes their timestamps and text. It favors complete-looking sentences and skips across no gap longer than three seconds. It does not transcribe, judge the meaning of the clip, or choose for you. Pick the ID whose text has a clear beginning and payoff, then watch the draft. Draft and final are separate files; existing output is never overwritten. If an input changes, generate a new review.

Export is local through the existing FFmpeg editor: vertical H.264/AAC MP4, burned-in captions retimed to the selected range, and a selectable caption track. `--soft-captions` skips burn-in when libass isn't available. `--music /absolute/path/to/bed.wav` adds music under the source audio with ducking. `--fit contain` keeps the entire shot with padding; the default is a center crop, not face tracking. Check framing and caption placement on the draft before exporting. No new runtime or third-party skill pack is installed and nothing is uploaded.

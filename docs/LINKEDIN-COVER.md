# LinkedIn personal profile cover

Create a PNG and an editable SVG from a short terminal prompt. The constellation is seeded, so you can change the pattern without changing the words. This is a local template renderer, not a cloud image model. It does not read or edit LinkedIn.

```sh
python3 creator.py linkedin cover --word execute --seed 17 --output productions/execute-cover
```

Requires `rsvg-convert` (librsvg) on PATH. Use a new directory. Upload `cover.png`, not `cover.svg`. [LinkedIn Help](https://www.linkedin.com/help/linkedin/answer/a568217) recommends **1584 × 396 pixels**, JPG or PNG, **under 8 MB** for a personal profile cover. Company Page covers and feed posts use different layouts. The prompt sits above the lower-left portrait area, but placement and cropping vary with the viewport: inspect the LinkedIn crop preview before saving.

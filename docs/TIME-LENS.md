# Time Lens (`creator.py time-lens`)

Explore many items over time with **one shared time cursor**. Move it and three linked views follow: a map of every item, a plain-words reading of the selected one, and its history. A sortable table keeps the full record.

Use it for a question like "who is growing, and who keeps the money", asked of companies, products, regions, teams or models: 2 to 60 items, 2 to 60 periods, at least 3 numbers each. For one number with its source, use a [data story](DATA-STORIES.md). For work moving through stages, use [Pipeline Control](PIPELINE-CONTROL.md).

```bash
python3 creator.py time-lens validate --input examples/time-lens/product-portfolio.lens.json
python3 creator.py time-lens render --input examples/time-lens/product-portfolio.lens.json \
  --output productions/<name>/lens.html [--style noir|claude|...] [--theme dark|light] [--video out.mp4]
python3 creator.py design-check --input productions/<name>/lens.html
```

The page is one offline HTML file with no libraries. The example is invented data.

## What is on the page

- **Questions**: buttons such as "Burning cash". Each lights up the matching items and filters the table. The count follows the period shown.
- **Map**: two metrics place an item, a third sizes it, its score colours it. Dashed lines mark the middle of the group. The selected item leaves a trail. Press play to watch the items move.
- **Lens**: score, change, a short reading, key figures and an optional shape of 3 to 6 parts scored 0 to 100. The words are built from the figures; no model writes them.
- **History**: one bar per period, or up to two rivals as lines. Comparing the size metric starts everyone at 100.
- **Link**: the address holds the item, period, question and rivals, so a copied link reopens the same view.

Keyboard: arrow keys move between items on the map, Enter selects, and the slider takes arrow, Home and End keys.

## Input (JSON)

| Field | Meaning |
|---|---|
| `title`, `question`, `noun`, `data_label`, `source {label, as_of}` | Page words. `data_label` shows as a pill, for example "Synthetic data" |
| `periods[]` | Labels, oldest first |
| `metrics[]` | `{id, label, prefix, suffix, decimals, scale, knee, clip}`. `scale: "asinh"` spreads a crowded middle and still fits outliers; `knee` is where it starts to tighten. `clip: [low, high]` pins outliers to the edge of the map with their real value printed |
| `map` | `{x, y: [1 to 3 metrics], size, corners: [top left, top right]}` |
| `score` | `{metric, bands: [{min, label, tone}]}`, highest first; the last band has no `min` |
| `parts[]`, `facts[]` | Metrics for the shape (0 to 100) and for the key figures |
| `compare` | `{periods, label}`, for example `{4, "in a year"}` for quarters |
| `questions[]` | `{id, label, note, metric, on: value or change, op, value}` |
| `items[]` | `{id, label, name, values {metric: [one per period]}, next {metric: [low, high]}, notes[]}` |
| `next_label`, `focus`, `style` | Name of the coming period, the item to open on, the default style |

## Rules for honest data

- **Missing is `null`, never 0.** A missing item leaves the map for that period and is named under it.
- **Fix bad readings before rendering.** One wrong value also spoils every growth rate and score built on it. Set all of them to `null`.
- **Line up periods yourself.** If items close their quarters in different months, group by the quarter that holds the middle of the period, and say so in the notes.
- **`next` is only for the period right after the last one.** Do not pass an old forecast; it is drawn as a range and labelled as an expectation.
- **The score is your formula.** Explain it where the page is used. It is not a prediction.

## Recording

`--video` plays the timeline, then up to two questions, then a comparison. Movement between two periods is drawn for the eye only; the figures always show a real period. Repeat recordings are identical.

## Check it

`node studio-ui/verify-time-lens.mjs OUT.html [shots]` drives the bundled example in Chrome: linked views, gaps, questions, links, keyboard, touch, label collisions at five widths, and recording. Look at the screenshots too.

# Plan and build a category-based publication

**Start with an editorial promise.** For a mixed technology and economics audience, try: *We explain how a technical choice works, what it costs, and when another choice makes sense.* This is a starting point, not a requirement that every article cover both topics. For a different publication, ask who reads it and what decision the writing helps them make.

## Plan the first issue

1. Choose recurring subjects readers will look for by name. Engineering covers implementation; Technology covers mechanisms and implications; Economics covers allocation, prices and trade-offs. Change those labels for your audience.
2. Pick an article treatment independently: `lab` for a hands-on sequence, `explainer` for a mechanism, `brief` for a decision. Cross-list an article when it answers a real question for both audiences.
3. Give each piece a small interaction that earns its space. In a lab, invite a prediction before revealing the next step. In a brief, ask what happens if a fixed fee is spread over fewer units. State units and assumptions before the reader guesses.
4. Keep one shared type system and navigation across desks. Use variation in headings, section rhythm and activities to distinguish formats. Don't make a reader relearn the site when they switch subjects.

## From request to edition

Use the [matching guide](../skills/blog-creator/references/theme-matching.md) and [brief template](../skills/blog-creator/templates/editorial-brief.md) to turn audience, reader goal and explicit style requests into a theme, article format and activity.

## Larger publications and video

Home and category listings show up to 24 articles at a time, in source order. Each archive is built from the full collection, including cross-listed articles. Page one keeps its URL; later pages use `page/2/index.html` and so on. Article links remain stable as the collection grows. In a paginated issue, Finding Reveal samples page one, not the entire archive.

Add a post's optional `videos` list for native MP4/WebM players, WebVTT captions, posters or external watch links. See the [video schema and offline playback notes](blog-video.md).

## Social profiles, article discussions and sharing

Add optional `social` links at the site level for the **Follow** footer, or to a post for its **Elsewhere** links. Both accept any named HTTPS destination, including federated instances; no platform registration or tracking widget is needed.

```json
{"base_url":"https://example.org/journal/","social":[{"label":"LinkedIn","url":"https://www.linkedin.com/company/example/"},{"label":"Mastodon","url":"https://social.example.org/@editor"}]}
```

These are optional fields in the existing publication spec. Set `base_url` to the actual hosted publication root to generate each article's canonical URL, Open Graph metadata, X summary-card metadata, X/Twitter and LinkedIn share links, and a selectable URL for other apps. Without a public root, no share action suggests distributing a local file URL. Links open the provider; they do not log in, post automatically, pull feeds, or promise a platform-specific preview.

## Pick a visual edition

`--theme paper` (default) keeps the original editorial layout. `--theme strata` uses an ink-dark reading surface and an optical topic index: each etched plate shows a category and its article count. Tap the plate or its label to open the archive. **Separate layers** increases spacing without changing the links. It works offline without JavaScript, and switches instantly for reduced-motion readers. Security, AI Systems, Decision and Cloud/Economics plates have distinct decorative signals on hover or keyboard focus: a radar lock, a folding orbital core, fragments that align into a keyhole, and a cloud pulse that reaches network endpoints. Matching uses the category slug and label; unmatched desks keep the optical etching. The drawings are navigation cues, not live measurements. Both editions render the same articles, categories, links and interactions.

`--theme strata-stack` adds the isometric glass stack as a separate edition. Hover lifts a visual copy of the glass into the light without moving its clickable edge. A reflection crosses once, then settles. Double-click or double-tap the empty stack background to separate or collapse the layers; with keyboard focus on the background, press Enter or Space. Press a plate or its topic chip once to bring it to the front with a single rim pulse, then press again to filter the homepage. Escape cancels the preview; **All** resets it. Without JavaScript each opens the corresponding archive. Try `examples/blog/signal-desk.json`. Choose `--theme strata-stack-light` for Daylight: warm paper, a ruled drafting surface and ink-edged glass. It shares the dark edition’s filters and pointer targets.

Three related editions use original interactive SVG covers, a numbered topic index with direct archive links, and the same content schema:

- `--theme orrery`: violet observatory, wireframe globe and tilting orbit; systems explainers.
- `--theme relief`: field atlas, lifted contours and numbered article index; economics or field research.
- `--theme pleat`: warm print journal, folding paper sculpture and bold headlines; design and opinion.

Each ships without JavaScript or external assets; they share `templates/blog/plate-layout.css` for the responsive frame and keyboard control.

To extend Strata, edit `templates/blog/strata/layer.css` (palette, elevation, spacing) or `cover.html` (cover artwork). To add a new edition, register its trusted template directory in `creator_tools.blog.THEMES`; the CLI picks up the name. Keep article data as plain text, never user-supplied theme HTML.

## Finding roulette (optional)

Add `--finding-reveal` to any blog build for an orbiting emerald/cyan/violet button on the home page. Each click spins the icon once and reveals a post’s actual `interaction.reveal` with its article link. Use it when the reveals make sense out of context; write complete findings rather than bare answers. The count comes from the input, the deck cycles without immediate repeats when possible, and reduced-motion readers see the result without animation. No JavaScript means no button; the article list still works.

## Build a local preview

From the Creator Kit root, with Python 3.10+:

```sh
python3 creator.py blog build --input examples/blog/site.json --output productions/blog-preview
```

Open `productions/blog-preview/index.html`. No account, web server or deployment is required. Choose a **new** output directory for each build; edit the JSON rather than the generated pages. A category archive lives at `categories/<slug>/index.html`; the article itself lives at `posts/<slug>/index.html`, independent of its categories. Share the whole output folder to preserve its links and stylesheet.

To add a desk, add a stable slug and a reader-facing label to `categories`. To add an article, append an entry to `posts` with its own permanent `slug`, `title`, `dek` (one-sentence introduction), `categories`, `format`, `sections` (heading and text), and `interaction` (prompt and reveal). Use plain text, not HTML. The build derives the home and archive listings; don't keep a second copy of an article or update category pages by hand.

This is an offline prototype workflow, not a CMS or an instruction to move an existing blog. For a published site, map existing permalinks and theme conventions before proposing a migration. For an individual article or a LinkedIn draft, start with the [blog creator skill](../skills/blog-creator/SKILL.md) instead of generating a new publication.

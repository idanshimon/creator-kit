---
name: blog-creator
description: Plan blogs, write articles and draft LinkedIn posts.
---

# Blog creator

Use for “build a blog”, “turn these notes into an article”, or “make this a LinkedIn post”. Choose the smallest useful deliverable: a post is not a website build, and a draft is not permission to publish.

## Start with the reader, not a theme

Read the request, any supplied sources, and (for an existing publication) its public home, navigation and two representative articles. Look for who reads it now, which topics are growing, and what URLs or branding must survive. State your editorial assumption in one sentence. If the direction is clear, proceed. If it would change the structure or writing, ask **one** useful question: “When a developer and an economics reader both open this, what question should they both leave able to answer?” For a new site with no context ask who the next three pieces are for and what those readers want to do. Don't turn discovery into a questionnaire.

## Match the request to a design

For a site or article request, use the [request-to-theme guide](references/theme-matching.md) and fill the [editorial brief template](templates/editorial-brief.md) before building. Quote the deciding cue, select the article format separately, and give the reader a concrete activity. For text-only social copy, skip visual selection.

## Pick the output before building

- **Publication:** draft a one-sentence promise, recurring categories with inclusion rules, three opening headlines, and one reader action for each. Keep one identity unless the audiences need substantially different promises. Prototype locally, not in the live site.
- **Article:** choose one reader, one question and one useful takeaway. Draft the opening and the worked example before the rest. Use the existing publication's voice and template; don't redesign its homepage to add a piece. A text-only request gets a text draft.
- **LinkedIn:** write a standalone plain-text draft around one finding. Open with the concrete tension, give one example with its limits intact, and end with the decision or a genuine question. Example opener: “The cheaper request can still produce the larger bill. What matters is how often you repeat it.” Link to the article only if its URL is known. Don't invent an author's experience, a public link, a company endorsement or a number. No composer, login or posting required.

## Keep subject and treatment independent

A category is a shelf a reader would browse; a format is how a reader learns. An inference-cost piece can live in both Engineering and Economics under a single post slug. Add a category when you can name future articles that belong there, not for every noun in the headline. Preserve published slugs if the title or category changes.

- **Lab (`lab`):** for someone trying to do something. Start with a concrete input, ask them to predict an output, then reveal the result and why. Use real runs for observed results and label toy examples as such.
- **Mechanism explainer (`explainer`):** for someone trying to understand how a system behaves. Start with a familiar symptom, trace one example through the mechanism, then change one assumption. Name where the analogy stops working.
- **Economics / decision brief (`brief`):** for someone weighing alternatives. Name the decision, unit and time horizon. Show a worked comparison, disclose assumptions and show what would reverse the conclusion. Separate historical data, forecasts and hypothetical prices.

Keep a source note for every changeable claim. For code, record the version and what actually ran; for economics, the date, units, denominator and source. If the evidence isn't available, qualify or remove the claim. Don't convert private material into public examples without permission.

## Category and action icons

Use the [icon designer](../icon-designer/SKILL.md) for original category marks. Keep the written desk or action label next to the mark. No emoji placeholders or decorative icon on every heading.

## Publication depth

For a futuristic publication, use `blog build --theme strata` (or `--theme strata-stack` / `strata-stack-light` for the fixed-hit-area 3D glass stack) on the same JSON, optionally paired with `--finding-reveal`. For related editions, use `orrery` for systems explainers, `relief` for an indexed field journal, or `pleat` for a bold print column. Keep 3D on the cover, with a reader-operated layer control. Keep the text plane stationary. Add future visual editions in the theme registry, not as new article formats.

Interactive craft rules for multi-domain publications:
- **Derive every count and discovery pool from one manifest.** Never hand-edit duplicate article/topic counts across widgets; when a post is added or edited, badges, filters, and finding reveals must update together.
- **Cut self-explanatory chrome.** Omit filler labels like "Plate 01", "Live Category Slideshow", or "Hover a plate"; let resting silhouettes, active states, and clean motion carry the affordance.
- **Keep hit targets stationary.** Lift a `pointer-events: none` optical projection clone (the `strata-stack` `.lens-plane` pattern) instead of translating a `:hover` anchor out from under the cursor, and keep footer controls on a single `flex-wrap: nowrap` row so hover hints never shift buttons.
- **Prefer bespoke inline SVG card diagrams over cropped social-card screenshots** so thumbnails explain the article at a glance in both dark and light themes.
- **Make filtering and ordering obvious.** Pair format filters with a chronological sort toggle (`Newest first` / `Oldest first`) and removable active filter chips instead of repeating topic rows in multiple places.

## Discovery button

When a user asks for an orbiting border, spinning reveal button or finding roulette, use `blog build --finding-reveal` with the chosen edition. Use complete, sourced reveal sentences; keep the result and count tied to the actual posts. Use motion on the control, not on the prose.

## Article card layout

For home and archive listings, align the title, excerpt and reading action across each row using shared tracks. Test a one-line and a wrapped headline together; equal outer heights do not prove their contents line up. Keep body text in a comfortable, stationary reading column. Put playfulness in the original format marks and hover/focus feedback, not in moving text.

## Build and hand off

Start with [the publication recipe](../../docs/BLOG.md) and [the editable example](../../examples/blog/site.json). Work in a new production directory. Build native, clearly labelled activities: “Reveal the next request” is better than “Click here”. The conclusion belongs in the prose; participation should deepen understanding, not be a prerequisite to reading. Use a comfortable narrow text column, larger body type, underlined links, visible keyboard focus and generous tap areas. Don't add motion just to fill space.

Verify the home → category → article → home path, including a cross-listed article from both categories. Open and close the activity by keyboard and tap. Check narrow-phone wrapping and inspect the desktop and mobile render. Hand over the draft or local preview, editable source, tests actually run, and any unresolved factual questions. Treat a migration, publication, analytics setup or social post as a separate action.

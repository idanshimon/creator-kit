# Match a request to an edition, not a topic to a colour

Use the reader's intended action to choose `lab` (try), `explainer` (understand), or `brief` (decide). Independently choose the publication treatment below. Explicit user direction wins over these defaults. An established publication keeps its theme when adding a post. A LinkedIn or text-only draft doesn't need one.

| Request cue | Edition and cover | Worked story idea / useful reveal |
|---|---|---|
| “Just the writing”; broad mixed audience; reference essay | **paper** — quiet editorial page, no 3D | Show two plausible interpretations of a number. Reveal the denominator that distinguishes them. |
| “Take it apart”; stages, stack, engineering teardown | **strata** — separate optical plates | Ask which stage adds delay. Reveal a measured stage breakdown, or a clearly labelled toy trace. |
| “Browse by interacting with the stack” | **strata-stack** (Night) or **strata-stack-light** (Daylight) — inspect a glass plate, then press again to filter | Use the same publication data for both editions. Daylight uses ink rims instead of glow. |
| “How does it fit together?”; relationships, cycles, feedback | **orrery** — tilt the orbital ring | Ask what happens downstream if one loop slows. Trace a worked example through the system. |
| “Help me compare”; economics, field notes, thresholds, decisions | **relief** — lift contours; numbered index | Compare two prices at a stated volume. Reveal where the ranking changes and why. |
| “Make an argument”; design critique, before/after, two sides of an idea | **pleat** — open a folded sheet | Show two treatments of the same headline. Reveal which reading order changes, not a fabricated conversion lift. |

**One topic, two valid choices.** “Explain cloud costs” is not enough to mandate a finance look. “Help an engineering manager choose reserved or on-demand” → `relief` + `brief`, categories Economics and Engineering, reveal a break-even calculation. “Trace a request through billing layers” → `strata` + `explainer`, same categories, reveal how each meter contributes. “Keep our Orrery site but add the pricing decision” → `orrery` + `brief`; don't redesign it.

If the wording is vague and a reversible preview suffices, state one assumption and build. Ask only when the ambiguity changes the deliverable: “Should the reader leave able to explain the bill or choose a plan?” After choosing, pass the edition slug to `python3 creator.py blog build --theme THEME --input SITE_JSON --output NEW_DIRECTORY`. No matching service or model API is required.

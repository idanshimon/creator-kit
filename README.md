<div align="center">

<img src="docs/assets/readme/hero.svg" alt="Creator Kit — animated banner" width="100%"/>

<a href="#quick-start">Quick start</a> · <a href="#review-footage-and-cut-a-draft">Video review</a> · <a href="#install-the-media-studio">Studio</a> · <a href="#build-an-interactive-publication">Interactive publications</a> · <a href="#what-you-can-make">Command guide</a>

<br/>

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FFmpeg](https://img.shields.io/badge/FFmpeg-render-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)
![GSAP](https://img.shields.io/badge/GSAP-motion-88CE02?style=for-the-badge&logo=greensock&logoColor=black)
![React](https://img.shields.io/badge/Studio-React-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![Local](https://img.shields.io/badge/100%25-local_by_default-ff3cac?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-ffd166?style=for-the-badge)

**Cut existing footage, make a narrated walkthrough, or build an interactive publication.**
<br/>Claude Code · GitHub Copilot CLI · Codex · Hermes — any agent that can read Markdown.

</div>

---

## Quick start

**Have a recording?** [Review footage and cut a draft](#review-footage-and-cut-a-draft) with Python 3.10+, FFmpeg and ffprobe. No account, model or Studio installation required. For example, pick `3 1` to play the third shot before the first. [Video guide](docs/VIDEO.md) · [OpenSpec](openspec/specs/video-review/spec.md)

**Starting from scratch?** Build a sample publication using just Git and Python 3.10+. The examples use `python3`; if yours is older, substitute a supported interpreter such as `python3.13`.

```bash
git clone https://github.com/idanshimon/creator-kit.git
cd creator-kit
python3 creator.py blog build --theme strata --finding-reveal --input examples/blog/site.json --output productions/first-issue
```

Open `productions/first-issue/index.html` in your browser. Select **Reveal a Surprising Finding**, follow its article link, then open a category from the header. To make it yours, copy [the example JSON](examples/blog/site.json), edit a title or finding, and build to a **new output directory**. Building writes local files; it does not publish them.

For the browser editor and narration tools, [install the media studio](#install-the-media-studio). For an agent-assisted setup, start with [AGENTS.md](AGENTS.md).

## Build an interactive publication

A publication has one homepage, an archive for each category, and one URL per article, even when it appears in several archives. Choose **what the reader does** (try a lab, understand an explainer, or weigh a decision brief) separately from **how the issue looks**:

| Edition on `main` | What the reader sees |
|---|---|
| `paper` | A quiet editorial layout without a 3D cover. |
| `strata` | Etched topic plates that open category archives. |
| `orrery` | An orbital ring the reader can tilt. |
| `relief` | A contour map with layers the reader can lift. |
| `pleat` | A folded sheet the reader can open. |

![The finding reveal on a generated publication, with the result and its article link](docs/assets/readme/finding-reveal.png)

[Publication schema and examples](docs/BLOG.md) · [Choose an edition](skills/blog-creator/references/theme-matching.md) · [Strata Stack development preview (PR #10)](https://github.com/idanshimon/creator-kit/pull/10)

**Sharing and video:** You can host the generated site on a static host and share its public article URLs. To turn an article into a short video for LinkedIn, Reels, TikTok, or Shorts, use the [reel renderer](docs/REEL.md). Rendering creates a file for you to post; it does not connect to or publish through your social accounts.

**Want icons instead?** Run `python3 creator.py icons build --input examples/icons/pressline.json --output productions/first-icons`, then open `productions/first-icons/index.html` to inspect the [Pressline family](skills/icon-designer/references/pressline.png) at four sizes.

## Maintain the kit with an agent

Tell your agent **“update creator-kit.”** The [upgrade skill](skills/kit-upgrade/SKILL.md) inventories tracked components, checks dependency and design guidance, and discovers available frontier models rather than relying on a fixed model name. Its report distinguishes what changed, what stayed, and what was deferred or blocked, with verification for each decision. A maintenance run does not publish your blog.

## The machine

<img src="docs/assets/readme/pipeline.svg" alt="script, narrate, scenes, render, verify, ship" width="100%"/>

Your agent writes the script, voices it, builds the scenes, renders a frame-exact MP4 and then
**checks its own work** (ffprobe, sampled frames, listening to the audio) before calling it done.

---

## Narrated walkthroughs — arrows, spotlight, cursor, captions

<div align="center">
<img src="docs/assets/readme/walkthrough.gif" alt="Narrated walkthrough with animated arrows and captions" width="92%"/>
</div>

Give it screenshots (or a URL) and a list of steps. It writes the script, **narrates it locally**, draws arrows that land on the exact element,
dims everything else, zooms in, moves a cursor and burns in captions synced word by word. Out comes an MP4 with voice and a README-ready GIF.

<sub><code>python3 creator.py walkthrough --spec examples/walkthrough/pipeline-control.walkthrough.json --output demo --gif</code></sub>

---

## GSAP motion templates — 6 seekable, frame-exact styles

<div align="center">
<img src="docs/assets/readme/motion-kinetic.gif" alt="Kinetic GSAP title: 3D letter flip, glitch, particle burst" width="92%"/>
</div>

Six offline GSAP templates — **`classic`**, **`kinetic`** (3D letter flip, glitch, particle burst), **`lower-third`** (broadcast overlay card), **`chapter`** (editorial section divider), **`spotlight`** (glowing feature launch), and [**`lab`**](docs/GSAP.md) (six SVG micro-interactions). Each ships with interactive Play/Pause, Seek, Reset and Speed controls (auto-hidden under `?render=1`) and renders **frame-exact** — same seed, same frames, every time.

<sub><code>python3 creator.py motion create --template kinetic --title "Creator Kit" --subtitle "Script · Voice · Motion" --output title</code></sub>

---

## Review footage and cut a draft

Already have a recording? With Python 3.10+, FFmpeg and ffprobe, review it locally without an account or model. Put `recording.mp4` in the repo root and choose fresh output paths. Inspect the JPEGs and timeline, then replace `1` with the shot IDs you want in playback order.

```bash
# Set PY to your Python 3.10+ interpreter, for example PY=python3.13.
PY=python3
"$PY" creator.py video capabilities
"$PY" creator.py video analyze recording.mp4 --output productions/look
"$PY" creator.py video describe productions/look
"$PY" creator.py video highlights productions/look --limit 3
"$PY" creator.py video plan productions/look --pick 1 --aspect vertical --output productions/cut.json
"$PY" creator.py validate --plan productions/cut.json
"$PY" creator.py edit --plan productions/cut.json --profile draft --output productions/check.mp4
```

`highlights` ranks by overlapping caption count plus the non-silent fraction, not by meaning. Check the images before picking: a silent visual joke can rank below a talking head. Add `--srt recording.srt` to `video analyze` for timed captions. The saved review can be reused without another model call. Optional `--ollama` describes sampled stills only; a trusted external `--adapter` requires `--allow-cloud` and can share the entire recording. Neither is required. See [video review](docs/VIDEO.md) for limits and fallback behavior, or [transcript-based Shorts](docs/SHORTS.md) for sentence-based excerpts.

## Reels, TikToks, Shorts — 10 vertical templates, ready to post

<div align="center">
<img src="docs/assets/readme/reel-kinetic.gif" width="13.5%" alt="kinetic hook reel"/>
<img src="docs/assets/readme/reel-pov.gif" width="13.5%" alt="POV reel"/>
<img src="docs/assets/readme/reel-countdown.gif" width="13.5%" alt="Top-N countdown reel"/>
<img src="docs/assets/readme/reel-before-after.gif" width="13.5%" alt="before/after wipe reel"/>
<img src="docs/assets/readme/reel-phone.gif" width="13.5%" alt="phone mockup punch-in reel"/>
<img src="docs/assets/readme/reel-terminal.gif" width="13.5%" alt="animated CLI terminal reel"/>
<img src="docs/assets/readme/reel-versus.gif" width="13.5%" alt="old way vs new way versus reel"/>
<br/><sub><b>hook</b> · <b>POV</b> · <b>top-N countdown</b> · <b>before / after</b> · <b>phone punch-in</b> · <b>terminal</b> · <b>versus</b> — plus quote, stat reveal and carousel</sub>
</div>

Ten short-form formats people actually post, made calm and premium instead of loud. 9:16, 1:1, 4:5 or 16:9.
Includes an interactive browser preview HUD (Play/Pause, beat jump, scrub, speed, live safe-zone overlay — hidden during `?render=1` recording).
Captions stay out of the TikTok / Reels / Shorts button areas (`--safe-zones` draws them). Word-by-word karaoke captions can sync to your narration.

<sub><code>python3 creator.py reel --spec examples/reel/countdown.json --platform tiktok --output my-reel --gif</code></sub>

---

## Dashboards and data, recorded frame-exact

### Every frame below is real output

> Each clip was rendered straight from the files in [`examples/`](examples/) with one `creator.py` command. No hand-editing.

<table>
<tr>
<td width="50%" valign="top">

### Mission Control cockpit
<img src="docs/assets/readme/mission-control.gif" alt="Mission Control orbital cockpit animation" width="100%"/>

Orbital fleet view, a 7-beat agent loop, an approval gate and live detail cards — from one typed JSON file.

<sub><code>python3 creator.py mission-control render --input examples/mission-control/finops-governance.mission.json --output mc.html --video mc.mp4</code></sub>

</td>
<td width="50%" valign="top">

### Prompt-Crawler galaxy
<img src="docs/assets/readme/prompt-crawler.gif" alt="Prompt crawler galaxy animation" width="100%"/>

Point it at any prompt or `SKILL.md`. A spider crawls every instruction and sorts it into **code / model / human**, then scores the spec.

<sub><code>python3 creator.py crawl --input skills/video-production/SKILL.md --output crawl --video --speed 9</code></sub>

</td>
</tr>
<tr>
<td width="50%" valign="top">

### Pipeline Control
<img src="docs/assets/readme/pipeline-control.gif" alt="Pipeline Control animation" width="100%"/>

Turns a CI run log into a flow line, "what changed" cards with baselines, and an agent approval card.

<sub><code>python3 creator.py pipeline-control render --input examples/pipeline-control/checkout-service.pipeline.json --output pc.html --video pc.mp4</code></sub>

</td>
<td width="50%" valign="top">

### Evidence data stories
<img src="docs/assets/readme/data-story.gif" alt="Data story guided tour" width="100%"/>

Reading pages where every number points back to its source. Recorded as a guided tour: lines draw, numbers count up to the real value.

<sub><code>python3 creator.py data-story render --input examples/data-story/synthetic-workshop.json --output story.html --video story.mp4</code></sub>

</td>
</tr>
</table>

---

## The superpowers

| | Power | One-liner |
|---|---|---|
| <img src="docs/assets/readme/glyphs/voice.svg" width="23" alt=""/> | **Five voice engines** | Kokoro, Qwen3, Chatterbox, F5 voice clone, Azure Speech → `narration.wav` + a synced `timeline.json` |
| <img src="docs/assets/readme/glyphs/motion.svg" width="23" alt=""/> | **GSAP motion** | 6 offline templates (`classic`, `kinetic`, `lower-third`, `chapter`, `spotlight`, `lab`) with interactive player controls |
| <img src="docs/assets/readme/glyphs/diagram.svg" width="23" alt=""/> | **Architecture diagrams** | Interactive Archify diagrams with an optional guided video tour |
| <img src="docs/assets/readme/glyphs/capture.svg" width="23" alt=""/> | **Record anything** | `creator.py showcase` turns any animated web page (D3, canvas, three.js) into a frame-exact MP4 |
| <img src="docs/assets/readme/glyphs/wall.svg" width="23" alt=""/> | **Hero wall** | Drifting columns with pause/density/theme toggles and keyboard lightbox navigation |
| <img src="docs/assets/readme/glyphs/style.svg" width="23" alt=""/> | **Brand styles + design QA** | Brand palettes, plus a browser gate for contrast, overflow and "AI-look" tells |
| <img src="docs/assets/readme/glyphs/edit.svg" width="23" alt=""/> | **Browser Studio** | Non-destructive editor with quick speed/volume/fade/aspect presets, drag-drop upload, light/dark themes and keyboard shortcuts |
| <img src="docs/assets/readme/glyphs/tour.svg" width="23" alt=""/> | **Walkthroughs** | Arrows, spotlight, zoom, cursor, synced captions and interactive step player over screenshots, narrated |
| <img src="docs/assets/readme/glyphs/reels.svg" width="23" alt=""/> | **Social reels** | 10 formats: hook, POV, countdown, before/after, phone punch-in, terminal, versus, quote, stat, carousel |
| <img src="docs/assets/readme/glyphs/privacy.svg" width="23" alt=""/> | **Safe by default** | Video review runs locally by default; external readers require `--allow-cloud` |

<details>
<summary><b>🤖 Talk to it like this</b></summary>

> *"Read AGENTS.md and bootstrap this repo."*
>
> *"Make a 60-second narrated explainer of how our checkout pipeline works, dark theme, Kokoro voice."*
>
> *"Crawl my SKILL.md and give me the galaxy video for LinkedIn."*
>
> *"Turn this run log into a Pipeline Control page and record it."*

</details>

---

## Using an AI agent? Paste this

**Already cloned or unzipped?** Hand the agent [AGENTS.md](AGENTS.md) and your task. `python3 scripts/context_index.py "trim clips"` returns the editor guide without loading the rest of the kit. No installation or model API is needed for lookup.

**1. Install the full media studio** (Claude Code, Hermes, GitHub Copilot CLI, Codex):

```text
Clone https://github.com/idanshimon/creator-kit into ~/projects/creator-kit, read AGENTS.md fully,
and bootstrap it. Ask me before installing missing prerequisites. Prove it works with
scripts/smoke.sh and show me the MP4 path. Then install the kit's skills for the agent you are
(docs/agent-guides/operator-handbook.md section 3) so you can use them in future sessions. Don't ask me for API keys unless
I want Azure voices.
```

**2. Use it.** Start with "Use Creator Kit to…" and say what you want. The agent picks the tool:

```text
Use Creator Kit to make a 60-second narrated walkthrough of <my app URL> with arrows and captions. Export MP4 and GIF.
Use Creator Kit to turn this repo's architecture into an interactive diagram with a short video tour.
Use Creator Kit to make a data story from <data.csv> with source-backed charts and a 45-second video.
Use Creator Kit to make a 9:16 reel from this blog post, 30 seconds, with captions.
Open the Creator Kit studio and help me trim my last video, add music and fade in/out.
```

## Install the media studio

From the cloned repository, run:

```bash
scripts/bootstrap.sh        # installs pinned tools; safe to re-run
scripts/smoke.sh            # checks every renderer, then renders a narrated MP4
python3 creator.py studio   # browser editor at http://127.0.0.1:4318
```

Using an agent? Point it at [AGENTS.md](AGENTS.md) and say *"read AGENTS.md and
bootstrap this repo"*. It contains the full setup, the rules and the workflows.

Prerequisites: Python 3.10+, Node 20+, npm, Git, FFmpeg/ffprobe, Bun (for HyperFrames)
and Google Chrome (for recording HTML to MP4). `scripts/bootstrap.sh` checks all of them
and tells you what to install. `--minimal` installs only the editor and CLI.

## What you can make

| Goal | Tool | Start here |
|---|---|---|
| Static publication with category archives | `creator.py blog build` | [docs/BLOG.md](docs/BLOG.md) |
| Original SVG icon family and proof sheet | `creator.py icons build` | [Icon designer](skills/icon-designer/SKILL.md) |
| Narrated explainer / product walkthrough video | HyperFrames + `creator.py narrate` | [skills/video-production](skills/video-production/SKILL.md) |
| Narration with many voices, synced timeline | `creator.py narrate` (Kokoro, Qwen3, Chatterbox, F5, Azure Speech) | [docs/VOICES.md](docs/VOICES.md) |
| Animated title cards and motion graphics | `creator.py motion` (GSAP) + `creator.py showcase` | [docs/GSAP.md](docs/GSAP.md), [docs/SHOWCASE.md](docs/SHOWCASE.md) |
| Interactive architecture diagram, optional video tour | `creator.py diagram` (Archify) | [docs/DIAGRAMS.md](docs/DIAGRAMS.md) |
| Data story with source-backed charts | `creator.py data-story` | [docs/DATA-STORIES.md](docs/DATA-STORIES.md) |
| Operator dashboards (cockpit, pipeline flow) | `creator.py mission-control`, `pipeline-control` | [docs/MISSION-CONTROL.md](docs/MISSION-CONTROL.md), [docs/PIPELINE-CONTROL.md](docs/PIPELINE-CONTROL.md) |
| Compare many items over time on one cursor | `creator.py time-lens` | [docs/TIME-LENS.md](docs/TIME-LENS.md) |
| Hero wall of past work | `creator.py wall` | [docs/WALL.md](docs/WALL.md) |
| Brand palettes + automatic design QA | `creator.py style`, `design-check` | [docs/STYLES.md](docs/STYLES.md) |
| Select shots from existing footage | `creator.py video` | [Video review](docs/VIDEO.md) |
| Turn a captioned recording into a vertical clip | `creator.py shorts` | [Shorts](docs/SHORTS.md) |
| Cut, trim, speed, fades, music ducking, captions | Browser Studio or `creator.py edit` | [docs/STUDIO.md](docs/STUDIO.md), [MODELS-AND-EDITING.md](MODELS-AND-EDITING.md) |
| Record any web page to frame-exact MP4 | `creator.py showcase` | [docs/SHOWCASE.md](docs/SHOWCASE.md) |
| Narrated walkthrough with arrows and captions | `creator.py walkthrough` | [docs/WALKTHROUGH.md](docs/WALKTHROUGH.md) |
| TikTok / Reels / Shorts / LinkedIn video | `creator.py reel` | [docs/REEL.md](docs/REEL.md) |

Run `python3 creator.py --help` for the full command list.

## How it fits together

```
your request ──► agent reads AGENTS.md + skills/
                     │
     script ──► creator.py narrate ──► narration.wav + timeline.json
                     │
     scenes ──► HyperFrames compositions / GSAP motion / Archify diagram
                     │
                     ▼
            render (HyperFrames or creator.py showcase) ──► MP4
                     │
                     ▼
     verify: ffprobe + sampled frames + listen ──► productions/<name>/
```

First-party code lives in `creator.py`, `creator_tools/` and `studio-ui/`. Three upstream
open-source projects are installed at pinned revisions by the bootstrap (they are not
copied into this repo): [HyperFrames](https://github.com/heygen-com/hyperframes),
[OpenMontage](https://github.com/calesthio/OpenMontage) and
[Archify](https://github.com/tt-a1i/archify). See [NOTICE.md](NOTICE.md).

## Repository map

| Path | What it is |
|---|---|
| `AGENTS.md` | Instructions for coding agents: bootstrap, workflows, rules |
| `skills/` | Agent skills (plain Markdown, work with any agent) |
| `creator.py`, `creator_tools/` | The CLI (Python standard library only) |
| `studio-ui/` | Browser editor (React) and browser verification scripts |
| `scripts/` | `bootstrap.sh`, `smoke.sh` |
| `docs/` | One page per feature; [docs/INDEX.md](docs/INDEX.md) lists them |
| `examples/` | Synthetic input files for each renderer |
| `templates/` | Reusable starting points (GSAP motion) |
| `integrations/` | Pinned locks, licenses, brand palettes, voice-model registry |
| `openspec/` | [Capability contracts and active changes](openspec/INDEX.md) |
| `tests/` | Full Python suite (`python3 -m pytest tests -q`) |
| `productions/` | Your work. Git-ignored; back it up yourself |

## Safety defaults

- `video plan` builds a local cut from shot IDs. The separate cloud `plan` command requires `--allow-cloud` and sends instructions and source metadata, including caption text if you supply `--srt`. Keep review folders private.
- Credentials live in `.env` (git-ignored); see [.env.example](.env.example).
- Commands refuse to overwrite existing outputs; pick a new path.
- The Studio listens on 127.0.0.1. `--host` with a private LAN address works but has
  **no login and no TLS**; never expose it to the internet.

## License

First-party code: [MIT](LICENSE). Upstream tools and vendored assets keep their own
licenses (AGPL-3.0, Apache-2.0, MIT, GSAP Standard License); see [NOTICE.md](NOTICE.md).


<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:ff3cac,50:784ba0,100:00f5d4&height=120&section=footer&text=Go%20make%20something%20loud&fontColor=ffffff&fontSize=28&animation=twinkling" width="100%"/>

</div>

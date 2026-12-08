# Creator Kit: agent entry point

Start with the user's deliverable. Do **not** load the README, every skill, or the full setup guide as background. From the repository root, run:

```sh
python3 scripts/context_index.py "describe the task in the user's words"
```

Open the first matching path. Other hits are alternatives, not prerequisites. Follow a reference only when needed; check flags with `python3 creator.py <command> --help`. Without a shell, choose one entry from [the topic index](docs/INDEX.md).

- **Install the full studio:** [operator handbook](docs/agent-guides/operator-handbook.md). Do not bootstrap video tools for a writing or lookup task.
- **“Update creator-kit”:** use [kit-upgrade](skills/kit-upgrade/SKILL.md).
- **Boundaries:** local by default; get consent for cloud calls. Never print or commit credentials or private inputs. Write to a new `productions/<name>/` path. Ask before deleting outputs, installing system packages or changing pins. Do not edit upstream checkouts. Keep Studio on loopback unless explicitly requested.
- **Verification:** run relevant tests and exercise the real output; inspect frames/audio or browser interactions as applicable. Report what you actually checked.
- **Maintainers:** after adding, moving or retitling guidance, run `python3 scripts/context_index.py --write` and `--check`. Keep examples under `examples/<feature>/`, rendering assets under `templates/<feature>/`, and specialized agent instructions under `skills/<task>/references/`.

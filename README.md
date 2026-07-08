# AI Agents Intro — Presentation Materials

Materials for a 60-minute team session introducing AI agents to Python developers already using GitHub Copilot.

## Quick Start (Presenter)

### Before the meeting

1. **NotebookLM deck (optional):** Upload [`presentation/notebooklm-source.md`](presentation/notebooklm-source.md) to [NotebookLM](https://notebooklm.google.com) and generate a slide deck / audio overview.
2. **Backup slides:** Render [`presentation/slides.md`](presentation/slides.md) with [Marp](https://marp.app/) if NotebookLM output isn't ready.
3. **Demo setup:**
   ```bash
   cd demo
   cp .env.example .env          # add your OPENROUTER_API_KEY
   uv sync
   uv run python reset_playground.py   # ensure bug is planted
   uv run python agent.py              # test live run (or --simulate for rehearsal)
   ```
4. **Print/share:** [`presentation/cheatsheet.md`](presentation/cheatsheet.md)

### During the meeting

| Time | What | Material |
|------|------|----------|
| 0:00–0:05 | Hook: "you already use an agent" + credit mystery | Slides 1–3 |
| 0:05–0:15 | Act 1: LLM basics (motor) | Slides 4–8 |
| 0:15–0:25 | Act 2: Agents (washing machine) | Slides 9–14 |
| 0:25–0:35 | Act 3a: Costs & billing | Slides 15–19 |
| 0:35–0:43 | Act 3b: Working effectively | Slides 20–23 |
| 0:43–0:58 | Live demo: build mini agent | `demo/agent_notebook.py` or `demo/agent.py` |
| 0:58–1:00 | Cheat sheet + Q&A | `presentation/cheatsheet.md` |

## Repo Structure

```
presentation/
  notebooklm-source.md    # Rich narrative → feed to NotebookLM
  slides.md               # Marp slide deck (backup)
  cheatsheet.md           # One-page do/don't leave-behind
demo/
  agent_notebook.py       # Marimo notebook (incremental live build)
  agent.py                # Plain-script agent (fallback)
  reset_playground.py     # Restore planted bug after demo
  transcript.md           # Pre-captured run output (demo fallback)
  playground/             # Sandbox with planted bug + failing test
```

## Live Demo Options

### Option A: Marimo notebook (recommended for incremental build)

```bash
cd demo
uv run marimo edit agent_notebook.py
```

Walk through cells 1→6 in order. Each cell maps to a slide concept.

### Option B: Plain script (simpler, terminal-based)

```bash
cd demo
uv run python agent.py
```

### Option C: Simulate mode (no API key / rehearsal / fallback)

```bash
cd demo
uv run python agent.py --simulate
```

Replays the tool-call sequence without calling OpenRouter. Use if Wi-Fi fails or you want a dry run.

### Demo fallback

If the live demo fails:
1. Walk through [`demo/transcript.md`](demo/transcript.md) line by line
2. Or run `--simulate` mode live (still shows real tool execution)
3. Point to the code in `agent.py` — the loop is only ~30 lines

## Reset After Demo

```bash
cd demo
uv run python reset_playground.py
```

## Rendering Marp Slides

```bash
# Install Marp CLI: npm install -g @marp-team/marp-cli
marp presentation/slides.md -o presentation/slides.pdf
# or
marp presentation/slides.md -o presentation/slides.html
```

## Key Talking Points

- **They already use an agent** — Copilot Agent mode is the same loop you'll build in the demo
- **Billing changed June 2026** — token-based AI Credits, not premium requests; agent mode is expensive because of fan-out
- **Washing machine metaphor** — motor (LLM) + drum (context) + program (loop) + meter (tokens)
- **Practical habits** — new chat per task, specific prompts, right model tier, always verify

## Environment

- Python 3.11+ (tested with 3.14)
- [uv](https://docs.astral.sh/uv/) for package management
- OpenRouter API key for live demo (optional with `--simulate`)

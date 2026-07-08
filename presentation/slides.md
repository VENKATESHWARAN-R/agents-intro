---
marp: true
theme: default
paginate: true
header: 'AI Agents — A Practical Introduction'
footer: 'July 2026 | Internal Team Session'
style: |
  section { font-size: 28px; }
  h1 { color: #1a1a2e; }
  h2 { color: #16213e; }
  blockquote { border-left: 4px solid #0f3460; font-style: italic; }
  table { font-size: 22px; }
---

<!-- _class: lead -->

# AI Agents
## A Practical Introduction for Developers

**You already use one every day.**
Let's understand what's under the hood.

---

## The Mystery

> It's the 12th of the month.
> Your Copilot AI credits are almost gone.
> You used it the same way you always do.
> **Where did the credits go?**

---

## Agenda (60 min)

| Time | Topic |
|------|-------|
| 0–5 | Hook: you already use an agent |
| 5–15 | Act 1: The Motor (LLM basics) |
| 15–25 | Act 2: The Machine (agents) |
| 25–35 | Act 3a: The Meter (costs) |
| 35–43 | Act 3b: Working effectively |
| 43–58 | Live demo: build a mini agent |
| 58–60 | Cheat sheet + Q&A |

---

<!-- _class: lead -->

# Act 1
## The Motor — What Is an LLM?

---

## An LLM Is a Prediction Engine

- Given text → predicts the **next token**
- Then the next. Then the next.
- Not thinking. Not understanding.
- Extraordinarily sophisticated **pattern matching**

```
def calculate_total(
  → model predicts: items, tax_rate=0.0):
```

**Copilot autocomplete = next-token prediction**

<!--
SPEAKER NOTES:
Use the autocomplete example live if possible. Type "def calculate_total(" in VS Code and show the ghost text. Emphasize: the model has no idea what your function should actually do — it's predicting what code typically follows this pattern.
-->

---

## Tokens: The Unit of Everything

- LLMs read **tokens**, not words
- ~0.75 words per token, or a few chars of code
- `authentication` ≈ 2-3 tokens
- 50-line Python function ≈ 200-400 tokens

**Everything is measured in tokens:**
input · output · context window · cost

---

## The Context Window = Short-Term Memory

- LLM has **no memory** between requests
- Every message resends the **entire conversation**
- Fixed-size whiteboard — when full, quality degrades

> The application (Copilot) reconstructs history.
> The model just sees whatever fits on the whiteboard.

---

## Hallucination Is a Feature

- Model predicts **plausible** text, not **correct** text
- Invents functions, APIs, file paths that don't exist
- Sounds confident even when wrong

**Rule: Never trust output blindly. Run the tests. Read the diff.**

---

<!-- _class: lead -->

# Act 2
## The Machine — What Makes an Agent?

---

## The Washing Machine Metaphor

| You need... | You use... | This is... |
|---|---|---|
| Raw power | Electric motor | **LLM** (text prediction) |
| Clean clothes | Washing machine | **Agent** (motor + drum + program) |
| Full control | Hand washing | Manual coding |

**The motor alone can't do laundry.**
**The LLM alone can't fix your code.**

---

## Inside the Washing Machine

| Part | Agent Equivalent | Role |
|---|---|---|
| Motor | LLM | Generates text, makes decisions |
| Drum | Context window | Holds conversation + files |
| Pipes & valves | Tools | Read files, run commands |
| Sensors | Tool results | File contents, test output |
| Control program | Harness / agent loop | Orchestrates the cycle |
| Cycle selector | Model tier | Quick wash vs heavy duty |
| Electricity meter | Token billing | Measures consumption |

---

## The Agent Loop

```
1. RECEIVE task from human
2. THINK  →  LLM decides next action
3. ACT    →  call a tool
4. OBSERVE →  read tool result
5. REPEAT 2-4 until done
6. RESPOND with summary
```

**This loop is the fundamental pattern behind every coding agent.**

---

## Tools: Hands and Eyes

A raw LLM can only produce text. Tools let it touch reality:

- `read_file` — see code
- `write_file` — change code
- `run_terminal` — execute commands, run tests
- `search_codebase` — find relevant files
- `get_diagnostics` — read linter errors

**Each tool call = another round trip through the LLM**

---

## The Harness

The software wrapping the LLM:

- Builds prompts (system + user + history + tools)
- Runs the agent loop
- Executes tools safely
- Manages context window
- Shows you what's happening in the UI

**Copilot in VS Code = Microsoft's harness.**
**Our demo = ~30 lines of Python.**

---

<!-- _class: lead -->

# Act 3a
## The Meter — How Costs Work

---

## Billing Changed (June 2026)

**Old:** Premium requests × model multiplier
- 1 prompt = 1 request (tool calls free)
- Opus = 27× per prompt

**New:** Token-based → AI Credits
- 1 AI Credit = $0.01 USD
- **Pro:** 1,500 credits/month ($10 plan)
- **Pro+:** 7,000 credits/month ($39 plan)
- Completions still **unlimited and free**

---

## Why Agent Mode Burns Credits

One "fix the tests" prompt → **5-15 LLM calls:**

1. "I need to read the file" → read
2. "I see the bug, fixing" → edit
3. "Running tests" → terminal
4. "Still failing, checking error" → read
5. "Applying fix" → edit
6. "Running tests again" → terminal
7. "All pass. Done." → respond

**Each call bills input + output tokens.**
**This is where your credits go.**

---

## Token Types

| Type | What | Cost |
|---|---|---|
| **Input** | Prompt + history + file contents | Moderate |
| **Output** | Response + tool calls + thinking | 3-5× input |
| **Cached** | Reused context from prior turns | ~90% discount |

**Thinking tokens:** frontier models "think" before answering.
You pay for every thinking token — even if hidden.

---

## Model Tiers = Wash Cycles

| Tier | Examples | Use For | Cost |
|---|---|---|---|
| **Fast** | GPT-5 mini, Haiku 4.5 | Lint, explain, simple edits | 1× |
| **Mid** | Sonnet 4.5, GPT-5.1 | Most coding tasks | 3-6× |
| **Frontier** | Opus 4.8, GPT-5.5 | Architecture, complex debug | 15-57× |

**Don't run delicates on heavy-duty cycle.**
**Don't use Opus to fix a typo.**

---

## Hidden Cost Multipliers

1. **Long conversations** — history resent every turn
2. **Large attachments** — whole files/repos in context
3. **Agent fan-out** — 1 prompt → many LLM calls
4. **Thinking tokens** — hidden reasoning, billed as output
5. **Cache invalidation** — new messages break cache
6. **Long-context surcharges** — >200K tokens = higher rates

---

<!-- _class: lead -->

# Act 3b
## Working Effectively

---

## Context Management

**Do:**
- New chat per task
- Attach only relevant files (@ mentions)
- One task per prompt
- Restart after 10-15 exchanges

**Don't:**
- One chat for the whole day
- Paste entire error logs unedited
- "Understand the whole codebase"

> Don't overstuff the drum — nothing gets clean.

---

## Prompting Formula

**Bad:** "Fix the tests"

**Good:** "Test `test_calculate_total` in `tests/test_calculator.py` fails with `AssertionError: expected 15, got 12`. Implementation in `src/calculator.py`. Fix the bug and verify all tests pass."

**Context + Task + Constraints + Acceptance Criteria**

---

## Which Mode When?

| Situation | Mode | Model |
|---|---|---|
| Typing code | Completions (free) | Auto |
| "What does this do?" | Chat, Ask | Fast |
| Single-file edit | Chat, Edit | Mid |
| Multi-file + tests | Chat, Agent | Mid |
| Architecture decision | Chat, Ask | Frontier |

---

## Cost-Conscious Checklist

Before every prompt, ask:

1. Right **mode**? (completion vs agent)
2. Right **model**? (not Opus for a typo)
3. Fresh **chat**? (not message #30)
4. **Specific** enough? (or will it guess and iterate?)
5. Only needed **files** attached?

---

<!-- _class: lead -->

# Live Demo
## Building a Mini Agent in Python

---

## Demo Arc

1. **Bare LLM** — it talks, can't act
2. **Show token usage** — the meter running
3. **Add tools** — read, write, run shell
4. **Add the loop** — think → act → observe
5. **Real task** — fix a bug, run tests
6. **Show the bill** — total tokens + cost

~80 lines of Python. Same loop as Copilot.

---

## Key Takeaways

1. LLM = prediction engine, not a brain
2. Agent = LLM + loop + tools
3. Harness decides what agent can see and do
4. Agent tasks cost more — many LLM round-trips
5. Fresh chats, specific prompts, right model
6. **Always verify — run the tests, read the diff**

---

<!-- _class: lead -->

# Questions?

**Cheat sheet coming your way.**

Demo repo: `agents-intro/demo/`

# AI Agents — Quick Reference Cheat Sheet

*Print this. Pin it. Share it with the team.*

---

## The Mental Model

```
LLM (motor)  +  Tools (hands)  +  Loop (brain)  +  Harness (machine)  =  Agent
```

- **LLM** predicts text — it does not "know" or "understand"
- **Agent** runs a loop: think → act → observe → repeat until done
- **Harness** (Copilot/VS Code) wraps the LLM, provides tools, manages context
- **You** are the operator — set the task, verify the result

---

## DO

| Practice | Why |
|---|---|
| Start a **new chat per task** | Avoids context bloat and cost escalation |
| Write **specific prompts** with file names, error messages, acceptance criteria | Fewer agent iterations = fewer LLM calls = lower cost |
| Use **fast/mid models** for routine work | Opus for a lint fix is like using a sledgehammer on a thumbtack |
| **Attach only relevant files** (@ mentions) | Smaller context = cheaper and more focused |
| **Run tests and read diffs** after every agent edit | LLMs hallucinate — verification is non-negotiable |
| Use **inline completions** for boilerplate | Free and unlimited on paid plans |
| Use **Ask mode** for questions, **Agent mode** for multi-step tasks | Right tool for the job |
| **Restart conversations** after 10-15 exchanges | Quality degrades as context fills up |

---

## DON'T

| Anti-pattern | Why it hurts |
|---|---|
| One chat open all day | Context grows → every message costs more → quality drops |
| "Fix the tests" (vague prompts) | Agent guesses, iterates, burns credits |
| Default to frontier models (Opus, GPT-5.5) | 15-57× more expensive than fast models |
| Attach entire directories or repos | Fills context window, increases cost per turn |
| Trust agent output without verification | Hallucinated APIs, wrong logic, broken tests |
| Use Agent mode for single-line edits | Massive overhead for a trivial task |
| Paste 500-line error logs | Trim to the relevant error — save tokens |
| Keep going when the agent is clearly stuck | Stop, refine your prompt, start fresh |

---

## Prompt Template

```
[Context]  The test `test_X` in `tests/test_Y.py` fails with:
           AssertionError: expected A, got B
[Task]     Fix the bug in `src/module.py`
[Scope]    Only change the calculate function, don't refactor
[Done when] All tests in tests/test_Y.py pass
```

---

## Model Selection Guide

| Task | Model Tier | Copilot Mode |
|---|---|---|
| Autocomplete, boilerplate | Fast (free completions) | Inline |
| "Explain this function" | Fast | Chat → Ask |
| Single-file edit | Mid | Chat → Edit |
| Multi-file fix + test | Mid | Chat → Agent |
| Architecture / design | Frontier | Chat → Ask |

---

## Cost Awareness (July 2026)

- **Billing:** Token-based → GitHub AI Credits (1 credit = $0.01)
- **Pro plan:** 1,500 credits/month | **Pro+:** 7,000 credits/month
- **Completions:** Free and unlimited on paid plans
- **Agent mode:** 1 prompt → 5-15 LLM calls → costs add up fast
- **Biggest levers:** model choice, conversation length, prompt specificity

---

## When Stuck

1. Is my prompt specific enough? (Add file names, error messages)
2. Am I in the right mode? (Ask vs Edit vs Agent)
3. Is this the right model? (Try stepping down a tier)
4. Is the conversation too long? (Start fresh)
5. Did I verify the output? (Run tests, read the diff)

---

*Questions? Ask in the team channel or check the full presentation materials in the `agents-intro` repo.*

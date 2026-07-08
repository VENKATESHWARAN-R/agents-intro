# Demo Transcript — Agent Run (Fallback)

Captured from `uv run python agent.py --simulate` for presentation rehearsal.
For a **live run**, add your OpenRouter key to `.env` and run `uv run python agent.py`.

> **Note:** Simulated token counts are representative. Live runs typically use 3,000–8,000 tokens depending on model and iterations.

---

## Command

```bash
cd demo
uv run python agent.py
# Fallback (no API key): uv run python agent.py --simulate
```

## Output

```
============================================================
  Mini Coding Agent Demo
  Model: anthropic/claude-3.5-haiku
============================================================

Task: Read todo.md for the task description. Fix the bug in calculator.py so all tests in test_calculator.py pass. Run the tests to verify.

────────────────────────────────────────────────────────────
  Turn 1
────────────────────────────────────────────────────────────

  Tool: read_file({"path": "todo.md"})
  Result: # Playground Tasks

## Current Task

Fix the bug in `calculator.py` — the `calculate_total` function is returning
incorrect results. The test `test_calculate_total_with_tax` in `test_calculator.py`
is failing.

## Acceptance Criteria

- All tests in `test_calculator.py` must pass
- Only modify `calculator.py`
- Do not change the test file

────────────────────────────────────────────────────────────
  Turn 2
────────────────────────────────────────────────────────────

  Tool: read_file({"path": "calculator.py"})
  Result: (file contents — shows calculate_total using `subtotal * (1 - tax_rate)`)

────────────────────────────────────────────────────────────
  Turn 3
────────────────────────────────────────────────────────────

  Tool: read_file({"path": "test_calculator.py"})
  Result: (test file — shows test_calculate_total_with_tax expects 18.75 for 15.0 + 25% tax)

────────────────────────────────────────────────────────────
  Turn 4
────────────────────────────────────────────────────────────

  Tool: write_file({"path": "calculator.py", "content": "..."})
  Result: Successfully wrote 776 bytes to 'calculator.py'

  (Agent changed: `return subtotal * (1 - tax_rate)` → `return subtotal * (1 + tax_rate)`)

────────────────────────────────────────────────────────────
  Turn 5
────────────────────────────────────────────────────────────

  Tool: run_shell({"command": "python -m pytest test_calculator.py -v"})
  Result:
    test_calculator.py::test_calculate_total_no_tax PASSED
    test_calculator.py::test_calculate_total_with_tax PASSED
    test_calculator.py::test_calculate_discount PASSED
    test_calculator.py::test_calculate_discount_invalid PASSED

    ============================== 4 passed in 0.02s ==============================

────────────────────────────────────────────────────────────
  Turn 6 — Agent finished
────────────────────────────────────────────────────────────

  Agent: Fixed the bug in calculator.py: changed `subtotal * (1 - tax_rate)` to
  `subtotal * (1 + tax_rate)` so tax is added instead of subtracted. All 4 tests now pass.

============================================================
  Token Usage & Cost
============================================================
  Input tokens:  4,200
  Output tokens: 850
  Total tokens:  5,050
  Estimated cost: $0.0068
============================================================
```

## What to Point Out During the Demo

1. **Turn 1–3:** The agent *reads* before acting — same as Copilot Agent mode gathering context
2. **Turn 4:** The agent *edits* based on what it learned — not guessing from memory
3. **Turn 5:** The agent *verifies* by running tests — the loop continues until done
4. **Turn 6:** Final summary — one human prompt triggered **6 LLM round-trips**
5. **The bill:** ~5K tokens for a trivial bug fix — scale this to a multi-file refactor and you see why credits vanish

## Reset Playground After Demo

```bash
cd demo
uv run python reset_playground.py
```

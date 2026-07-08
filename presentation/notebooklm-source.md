# AI Agents: A Practical Introduction for Developers

**Audience:** Python developers already using GitHub Copilot in VS Code  
**Duration:** 60 minutes (45 core + 15 buffer/demo)  
**Goal:** Build a mental model of LLMs and agents, understand why AI credits disappear mid-month, and learn how to work effectively with AI-assisted development  
**As of:** July 2026

---

## Opening Hook: You Already Use an Agent Every Day

Picture this: it's the 12th of the month. Someone on the team opens GitHub Copilot and sees a warning that most of their AI credits are already gone. They used Copilot the same way they always do — asked it to fix bugs, refactor modules, explain unfamiliar code. Nothing felt unusual. So where did the credits go?

This is the puzzle we're solving today. And here's the twist: **you're already using an AI agent.** When you open Copilot Chat in Agent mode and say "fix the failing tests in the auth module," you are not talking to a chatbot. You are delegating a task to an autonomous system that reads files, runs commands, edits code, checks errors, and loops until it thinks it's done.

The problem isn't that AI is broken. The problem is that most of us are driving a powerful machine without understanding what's under the hood — or what the meter is actually measuring.

Today we'll open the hood. Not to teach you how to build agents (that's a different session), but to give you a mental model that makes you a better, more efficient AI-assisted developer.

---

## Part 1: The Motor — What Is an LLM?

### The Prediction Engine

At the heart of every AI coding tool — Copilot, Cursor, ChatGPT, Claude — sits the same core technology: a **Large Language Model (LLM)**.

An LLM is a prediction engine. Given a sequence of text (your prompt, plus any context), it predicts the most likely next piece of text. Then the next. Then the next. One token at a time, until it decides to stop.

This is not thinking. This is not understanding. This is extraordinarily sophisticated pattern matching trained on enormous amounts of text — including billions of lines of code. The model has learned statistical patterns like "after `def calculate_total(`, Python code often continues with parameters and a return statement."

When Copilot autocompletes your function, it's doing exactly this: predicting the most likely continuation of what you've typed so far.

### Tokens: The Unit of Everything

LLMs don't read words — they read **tokens**. A token is roughly three-quarters of a word in English, or a few characters of code. The word "authentication" might be 2-3 tokens. A 50-line Python function might be 200-400 tokens.

Tokens matter because **everything is measured in tokens**:
- How much you send to the model (input tokens)
- How much the model generates (output tokens)
- How much context the model can hold (context window)
- How much you pay (cost per token)

A typical context window in 2026 ranges from 128K tokens (smaller models) to 1M+ tokens (frontier models). That sounds like a lot, but a medium-sized codebase snippet, a long conversation history, and a detailed system prompt can fill it faster than you'd expect.

### The Context Window: Short-Term Memory

Here's a critical fact that surprises most developers: **an LLM has no memory between requests.** Every time you send a message, the entire conversation history is sent again from scratch. The model doesn't "remember" your last chat — the application (Copilot, VS Code, the harness) reconstructs the conversation and sends it all back.

Think of the context window as the model's short-term memory — a fixed-size whiteboard. Everything on the whiteboard costs tokens. When the whiteboard fills up, something has to go: old messages get summarized, dropped, or truncated. Quality degrades. The model starts "forgetting" what you told it ten messages ago.

### Hallucination Is a Feature, Not a Bug

When an LLM generates text that sounds confident but is wrong — inventing a function that doesn't exist, citing a library API that was deprecated three years ago — we call it **hallucination**.

This isn't a malfunction. It's the model doing exactly what it was designed to do: predict plausible text. Code that *looks* right is statistically likely, even when it's factually wrong. The model has no way to verify its output against reality unless we give it tools to check (more on that soon).

**Key takeaway:** Never trust LLM output blindly. Always verify — run the tests, check the docs, read the diff.

---

## Part 2: The Machine — What Makes an LLM an Agent?

### The Washing Machine Metaphor

Imagine you need clean clothes. You have three options:

**Option A: The Motor.** You buy an electric motor. It's powerful — it spins fast. But it can't clean clothes by itself. You'd have to hold your shirt against the spinning motor and hope for the best. This is a raw LLM: powerful text prediction, but no ability to interact with the world.

**Option B: The Washing Machine.** The motor is inside a machine with a drum, water pipes, sensors, a timer, and a control program. You put clothes in, select a cycle (quick wash, heavy duty, delicates), press start, and walk away. The machine runs a loop: fill with water → agitate → rinse → spin → check if clean → repeat if needed → stop. This is an **agent**.

**Option C: You, Doing Laundry by Hand.** You scrub each item individually. Thorough, but slow. This is manual development without AI.

The motor (LLM) is necessary but not sufficient. What makes it useful is everything wrapped around it:

| Washing Machine Part | Agent Equivalent | What It Does |
|---|---|---|
| Electric motor | LLM | Provides the power — generates text, makes decisions |
| Drum | Context window | Holds the "load" — conversation, files, tool results |
| Water pipes & valves | Tools | Connect to the outside world — read files, run commands, search code |
| Sensors (water level, temperature) | Tool results | Feed information back — file contents, test output, error messages |
| Control program (timer, cycle logic) | Agent loop / harness | Orchestrates the cycle — decide → act → observe → repeat |
| Cycle selector (quick/heavy/delicate) | Model tier selection | Match power to task — fast model for lint fixes, frontier model for architecture |
| Electricity meter | Token billing | Measures consumption — input, output, cached tokens |

### The Agent Loop

An agent is an LLM wrapped in a loop:

```
1. RECEIVE task from human
2. THINK — LLM decides what to do next
3. ACT — call a tool (read file, edit code, run test)
4. OBSERVE — tool returns result (file content, test output, error)
5. REPEAT steps 2-4 until task is done or limits hit
6. RESPOND to human with summary
```

This loop is the fundamental pattern behind every coding agent: Copilot Agent mode, Cursor Agent, Devin, Claude Code, Codex. The LLM is the brain. The loop is what makes it autonomous.

### Tools: Hands and Eyes

A raw LLM can only produce text. Tools give it the ability to interact with reality:

- **read_file** — see what's in a file
- **write_file / edit_file** — change code
- **run_terminal_command** — execute shell commands, run tests
- **search_codebase** — find relevant files and symbols
- **get_diagnostics** — read linter/compiler errors

When you use Copilot in Agent mode and it "reads a file" or "runs pytest," those are tool calls. The LLM decided it needed that information, the harness executed the tool, and the result was fed back into the conversation for the next thinking step.

Each tool call in the loop means another round trip through the LLM. This is why agent tasks cost more than simple chat — it's not one LLM call, it's many.

### The Harness: Everything Around the LLM

The **harness** (also called the runtime, orchestrator, or agent framework) is the software that wraps the LLM and makes it an agent. It handles:

- **Prompt construction** — system prompt, user message, conversation history, tool descriptions
- **Tool registration and execution** — defining what tools exist, calling them safely
- **The agent loop** — running the think → act → observe cycle
- **Context management** — deciding what fits in the context window
- **Safety guardrails** — sandboxing terminal commands, confirming destructive actions
- **UI** — showing you what the agent is doing in real time

When you use Copilot in VS Code, the harness is Microsoft's Copilot extension + VS Code integration. When we build a demo agent in Python, we'll write a minimal harness ourselves — about 30 lines of loop logic.

You don't need to build harnesses. But understanding that they exist — and that they make critical decisions about what context to include, which tools to offer, and when to stop — helps you understand why agents behave the way they do.

### System Prompts: The Agent's Job Description

Every agent has a **system prompt** — instructions that tell the LLM how to behave. Copilot's system prompt (which you don't see) says something like: "You are a coding assistant. You have access to these tools. Always run tests after making changes. Prefer minimal edits."

The system prompt is set by the harness builder, not by you. But your **user prompt** is where you have control — and we'll cover how to write effective ones later.

---

## Part 3: The Meter — How Costs Work

### The Billing Shift (Important Context)

As of June 1, 2026, GitHub Copilot moved from **request-based billing** to **usage-based billing** using **GitHub AI Credits**. If you've been using Copilot since before June, your mental model might be outdated. Here's what changed:

**Old model (legacy, some annual subscribers still on this):**
- Each prompt = 1 premium request × model multiplier
- Agent tool calls did NOT add extra premium requests
- A prompt to Claude Opus might cost 27 premium requests; GPT-5 mini costs 0.33
- Copilot Pro included 300 premium requests/month

**New model (current, as of July 2026):**
- Everything measured in tokens → converted to AI Credits
- 1 AI Credit = $0.01 USD
- Copilot Pro ($10/month) includes 1,500 AI Credits (1,000 base + 500 flex)
- Copilot Pro+ ($39/month) includes 7,000 AI Credits
- Code completions remain unlimited and free on paid plans

### Why Agent Mode Burns Credits Faster

Under the old request model, agent mode felt "free" after the initial prompt — tool calls didn't count. Under token-based billing, **every LLM round-trip in the agent loop costs tokens.** A single agent task might involve:

1. LLM call: "I need to read the file" → tool call
2. LLM call: "I see the bug on line 42, I'll fix it" → edit tool call
3. LLM call: "Let me run the tests" → terminal tool call
4. LLM call: "Tests still fail, let me check the error" → read file again
5. LLM call: "I see the issue, applying fix" → edit tool call
6. LLM call: "Running tests again" → terminal tool call
7. LLM call: "All tests pass. Here's what I did." → final response

That's **7 LLM calls** for one task. Each call sends the growing conversation history (input tokens) and generates a response (output tokens). Under token billing, this is 7× more expensive than a single chat message.

**This is the answer to "where did my credits go."**

### Token Types and What They Cost

Every LLM interaction involves three token categories:

| Token Type | What It Is | Cost Level |
|---|---|---|
| **Input tokens** | Everything you send: system prompt, conversation history, file contents, tool results | Moderate |
| **Output tokens** | Everything the model generates: responses, tool call instructions, reasoning/thinking | Higher (often 3-5× input cost) |
| **Cached tokens** | Previously-sent context the provider stores and reuses | Cheapest (often 90% discount) |

**Thinking/reasoning tokens** deserve special mention. Frontier models like Claude Opus, GPT-5.4, and Gemini 3 Pro can "think" before responding — generating internal reasoning that you may or may not see. These thinking tokens are billed as output tokens. A model that "thinks" for 10,000 tokens before writing a 200-token answer costs you for all 10,200 output tokens.

### Model Tiers: Choosing the Right Cycle

Just like you wouldn't run a delicate sweater on a heavy-duty cycle, don't use a frontier model for a simple task:

| Tier | Examples | Best For | Relative Cost |
|---|---|---|---|
| **Fast / Lightweight** | GPT-5 mini, Claude Haiku 4.5, Gemini 3 Flash | Autocomplete, simple questions, lint fixes, explaining code | 1× (baseline) |
| **Mid-tier** | GPT-5.1, Claude Sonnet 4.5, Gemini 2.5 Pro | Most coding tasks, refactoring, writing tests | 3-6× |
| **Frontier / Reasoning** | Claude Opus 4.8, GPT-5.5, GPT-5.4 | Architecture decisions, complex debugging, multi-file refactoring | 15-57× |

**Practical rule:** Start with the cheapest model that can do the job. Escalate only when the cheaper model fails. Use Auto model selection when available (10% discount on paid plans).

### The Hidden Cost Multipliers

Beyond model choice, these factors silently inflate your bill:

1. **Long conversations.** Each new message re-sends the entire history. Message 20 costs more than message 1 because the input grows every turn.

2. **Large context attachments.** Attaching entire files, PDFs, or long logs fills the context window and increases input tokens on every subsequent turn.

3. **Agent fan-out.** One "fix the tests" prompt triggers 5-15 LLM calls. Each one bills independently.

4. **Thinking tokens.** Reasoning models generate thousands of hidden tokens. Powerful, but expensive.

5. **Cache invalidation.** When you change the conversation (new message, edited context), cached tokens may need to be re-written, incurring a one-time cache-write charge.

6. **Long-context surcharges.** Prompts exceeding ~200-272K tokens trigger higher per-token rates on some models.

### What's Still Free

- **Code completions** (inline suggestions as you type) — unlimited on all paid plans
- **Next edit suggestions** — unlimited on paid plans
- These use lightweight models and are optimized for speed, not billed per-token

---

## Part 4: Working Effectively — Practical Guide

### Context Management: Don't Overstuff the Drum

Remember the washing machine drum? It has a capacity. Overload it and nothing gets clean.

**Do:**
- Start a **new chat for each distinct task** — "fix auth bug" is one chat, "refactor database layer" is another
- **Attach only relevant files** — if the bug is in `auth.py`, don't attach the entire `src/` directory
- **Keep prompts focused** — one task per prompt, not "fix the bug, refactor the module, and update the docs"
- **Use @ mentions** to point to specific files rather than letting the agent search blindly
- **Summarize and restart** if a conversation exceeds 10-15 exchanges

**Don't:**
- Keep one chat open for your entire workday (context bloat + cost escalation)
- Paste entire error logs without trimming to the relevant section
- Ask the agent to "understand the whole codebase" — it can't, and it'll try anyway

### Prompting: Giving Good Instructions

An agent is only as good as its instructions. Vague prompts produce vague results — and cost the same (or more, because the agent has to guess and iterate).

**Bad prompt:**
> "Fix the tests"

**Good prompt:**
> "The test `test_calculate_total` in `tests/test_calculator.py` is failing with `AssertionError: expected 15, got 12`. The implementation is in `src/calculator.py`. Fix the bug and verify all tests pass."

**What makes the good prompt better:**
- **Specific location** — which test, which file
- **Error details** — the actual error message
- **Acceptance criteria** — "verify all tests pass"
- **Scope boundary** — fix the bug, don't refactor the module

**The formula:** Context + Task + Constraints + Acceptance Criteria

### When to Use Which Mode

| Situation | Recommended Approach |
|---|---|
| Autocomplete while typing | Inline completions (free, automatic) |
| "What does this function do?" | Copilot Chat, Ask mode, fast model |
| Single-file edit with clear instructions | Copilot Chat, Edit mode |
| Multi-file task with testing | Copilot Chat, Agent mode, mid-tier model |
| Complex architecture decision | Chat with frontier model, Ask mode (no tools needed) |
| Repetitive boilerplate | Inline completions or fast model |

### The Cost-Conscious Developer's Checklist

Before sending a prompt, ask yourself:

1. **Is this the right mode?** Could I do this with a completion instead of agent mode?
2. **Is this the right model?** Am I using Opus to fix a typo?
3. **Is this a fresh chat?** Or am I adding to a 30-message conversation?
4. **Is my prompt specific enough?** Will the agent need to guess and iterate?
5. **Did I attach only what's needed?** Or am I sending the whole repo?

---

## Part 5: Live Demo — Building a Mini Agent in Python

In the live demo, we'll build a minimal coding agent from scratch in about 80 lines of Python. No frameworks — just an LLM, three tools, and a loop. You'll see exactly what Copilot is doing under the hood.

**The demo arc:**
1. **Bare LLM call** — it can talk, but can't do anything
2. **Add tools** — read_file, write_file, run_shell
3. **Add the loop** — think → act → observe → repeat
4. **Run a real task** — fix a bug in a Python module and verify tests pass
5. **Show the bill** — total tokens used and estimated cost

This is the same pattern used by every coding agent in production. The harness is simpler, the tools are fewer, but the loop is identical.

---

## Key Takeaways

1. **An LLM is a prediction engine, not a brain.** It generates plausible text, not verified truth.

2. **An agent is an LLM in a loop with tools.** The loop (think → act → observe → repeat) is the fundamental pattern.

3. **The harness matters.** VS Code + Copilot, or our 80-line Python script — the harness decides what the agent can see, touch, and how it behaves.

4. **Everything costs tokens.** Under the current billing model (July 2026), agent tasks are expensive because they involve many LLM round-trips. Model choice and conversation length directly affect your bill.

5. **Work with the machine, not against it.** Fresh chats, specific prompts, right-sized models, focused context. These habits will make you faster AND save credits.

6. **Verify everything.** Run the tests. Read the diff. The agent is a powerful washing machine, but you still need to check that your clothes are actually clean.

---

## Glossary

| Term | Definition |
|---|---|
| **LLM** | Large Language Model — a neural network trained to predict text |
| **Token** | The basic unit of text for LLMs (~0.75 words or a few characters of code) |
| **Context window** | Maximum tokens an LLM can process in one request |
| **Agent** | An LLM running in a loop, using tools to accomplish tasks autonomously |
| **Tool** | A function the agent can call to interact with the world (read files, run commands) |
| **Harness** | The software wrapping the LLM — manages the loop, tools, context, and safety |
| **System prompt** | Hidden instructions defining the agent's role and behavior |
| **Agent loop** | The cycle: think → call tool → observe result → repeat until done |
| **Hallucination** | When the LLM generates confident but incorrect information |
| **AI Credits** | GitHub's billing unit for Copilot (1 credit = $0.01 USD) as of June 2026 |
| **Cached tokens** | Previously-sent context stored by the provider for cheaper reuse |
| **Thinking tokens** | Internal reasoning tokens generated by frontier models, billed as output |

---

## Recommended Further Reading

- GitHub Copilot billing docs: Usage-based billing for individuals
- VS Code blog: Introducing GitHub Copilot agent mode
- OpenRouter model pricing: openrouter.ai/models (for comparing model costs)
- Anthropic prompt engineering guide (applicable to all LLMs)

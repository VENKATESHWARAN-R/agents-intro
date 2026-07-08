#!/usr/bin/env python3
"""Minimal coding agent — plain-script fallback for the live demo.

Usage:
    cd demo
    cp .env.example .env   # add your OPENROUTER_API_KEY
    uv run python agent.py
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

PLAYGROUND = Path(__file__).parent / "playground"
MODEL = os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-haiku")
API_KEY = os.getenv("OPENROUTER_API_KEY")

# ---------------------------------------------------------------------------
# Token accounting
# ---------------------------------------------------------------------------
usage_totals = {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}

# Approximate OpenRouter pricing for demo model (per 1M tokens)
PRICING = {
    "anthropic/claude-3.5-haiku": {"input": 0.80, "output": 4.00},
    "default": {"input": 1.00, "output": 3.00},
}


def track_usage(usage) -> None:
    if usage is None:
        return
    usage_totals["input_tokens"] += usage.prompt_tokens or 0
    usage_totals["output_tokens"] += usage.completion_tokens or 0
    usage_totals["total_tokens"] += usage.total_tokens or 0


def estimate_cost() -> float:
    rates = PRICING.get(MODEL, PRICING["default"])
    inp = usage_totals["input_tokens"] / 1_000_000 * rates["input"]
    out = usage_totals["output_tokens"] / 1_000_000 * rates["output"]
    return inp + out


# ---------------------------------------------------------------------------
# Tools — the agent's hands and eyes
# ---------------------------------------------------------------------------
def read_file(path: str) -> str:
    target = (PLAYGROUND / path).resolve()
    if not str(target).startswith(str(PLAYGROUND.resolve())):
        return f"Error: path '{path}' is outside the playground sandbox"
    if not target.exists():
        return f"Error: file '{path}' not found"
    return target.read_text()


def write_file(path: str, content: str) -> str:
    target = (PLAYGROUND / path).resolve()
    if not str(target).startswith(str(PLAYGROUND.resolve())):
        return f"Error: path '{path}' is outside the playground sandbox"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content)
    return f"Successfully wrote {len(content)} bytes to '{path}'"


def run_shell(command: str) -> str:
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=PLAYGROUND,
        )
        output = ""
        if result.stdout:
            output += result.stdout
        if result.stderr:
            output += ("\n" if output else "") + result.stderr
        if result.returncode != 0:
            output += f"\n[exit code: {result.returncode}]"
        return output or "(no output)"
    except subprocess.TimeoutExpired:
        return "Error: command timed out after 30 seconds"


TOOL_FUNCTIONS = {
    "read_file": read_file,
    "write_file": write_file,
    "run_shell": run_shell,
}

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read the contents of a file in the playground directory",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Relative path within playground/ (e.g. 'calculator.py')",
                    }
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write content to a file in the playground directory",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Relative path within playground/"},
                    "content": {"type": "string", "description": "Full file content to write"},
                },
                "required": ["path", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_shell",
            "description": "Run a shell command in the playground directory (e.g. 'python -m pytest test_calculator.py -v')",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "Shell command to execute"},
                },
                "required": ["command"],
            },
        },
    },
]


def execute_tool(name: str, arguments: str) -> str:
    fn = TOOL_FUNCTIONS.get(name)
    if fn is None:
        return f"Error: unknown tool '{name}'"
    try:
        args = json.loads(arguments)
        return fn(**args)
    except Exception as e:
        return f"Error executing {name}: {e}"


# ---------------------------------------------------------------------------
# The agent loop — this IS the agent
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """You are a coding assistant with access to tools.
You can read files, write files, and run shell commands in a playground/ directory.

When given a task:
1. Read the relevant files to understand the problem
2. Make the necessary code changes
3. Run tests to verify your fix
4. If tests fail, read the errors and try again
5. When done, summarize what you did

Be concise. Only modify files that need changing."""


def run_agent(client: OpenAI, task: str, max_turns: int = 15) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": task},
    ]

    for turn in range(1, max_turns + 1):
        print(f"\n{'─' * 60}")
        print(f"  Turn {turn}")
        print(f"{'─' * 60}")

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOL_DEFINITIONS,
        )
        track_usage(response.usage)

        choice = response.choices[0]
        message = choice.message
        messages.append(message.model_dump(exclude_none=True))

        if choice.finish_reason == "stop" or not message.tool_calls:
            final = message.content or "(no response)"
            print(f"\n  Agent: {final}")
            return final

        for tool_call in message.tool_calls:
            fn_name = tool_call.function.name
            fn_args = tool_call.function.arguments
            print(f"\n  Tool: {fn_name}({fn_args})")

            result = execute_tool(fn_name, fn_args)
            preview = result[:300] + ("..." if len(result) > 300 else "")
            print(f"  Result: {preview}")

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result,
                }
            )

    return "Agent reached maximum turns without completing the task."


def run_agent_simulate(task: str) -> str:
    """Replay a scripted agent run without calling the LLM (rehearsal fallback)."""
    scripted_turns = [
        ("read_file", {"path": "todo.md"}),
        ("read_file", {"path": "calculator.py"}),
        ("read_file", {"path": "test_calculator.py"}),
        (
            "write_file",
            {
                "path": "calculator.py",
                "content": read_file("calculator.py").replace(
                    "return subtotal * (1 - tax_rate)",
                    "return subtotal * (1 + tax_rate)",
                ),
            },
        ),
        ("run_shell", {"command": "python -m pytest test_calculator.py -v"}),
    ]

    print("  [SIMULATE MODE — no API calls]")
    print(f"\nTask: {task}\n")

    for turn, (fn_name, fn_args) in enumerate(scripted_turns, 1):
        print(f"\n{'─' * 60}")
        print(f"  Turn {turn}")
        print(f"{'─' * 60}")
        args_json = json.dumps(fn_args)
        print(f"\n  Tool: {fn_name}({args_json[:120]}{'...' if len(args_json) > 120 else ''})")

        result = execute_tool(fn_name, json.dumps(fn_args))
        preview = result[:300] + ("..." if len(result) > 300 else "")
        print(f"  Result: {preview}")

    # Simulated token usage (typical for this task with haiku)
    usage_totals["input_tokens"] = 4200
    usage_totals["output_tokens"] = 850
    usage_totals["total_tokens"] = 5050

    final = (
        "Fixed the bug in calculator.py: changed `subtotal * (1 - tax_rate)` to "
        "`subtotal * (1 + tax_rate)` so tax is added instead of subtracted. "
        "All 4 tests now pass."
    )
    print(f"\n{'─' * 60}")
    print(f"  Turn 6")
    print(f"{'─' * 60}")
    print(f"\n  Agent: {final}")
    return final


def main() -> None:
    simulate = "--simulate" in sys.argv

    task = (
        "Read todo.md for the task description. "
        "Fix the bug in calculator.py so all tests in test_calculator.py pass. "
        "Run the tests to verify."
    )

    print("=" * 60)
    print("  Mini Coding Agent Demo")
    print(f"  Model: {MODEL}" + (" (simulated)" if simulate else ""))
    print("=" * 60)

    if simulate:
        result = run_agent_simulate(task)
    else:
        if not API_KEY:
            print("Error: set OPENROUTER_API_KEY in demo/.env (or use --simulate)")
            sys.exit(1)

        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=API_KEY,
        )
        print(f"\nTask: {task}\n")
        result = run_agent(client, task)

    print(f"\n{'=' * 60}")
    print("  Token Usage & Cost")
    print(f"{'=' * 60}")
    print(f"  Input tokens:  {usage_totals['input_tokens']:,}")
    print(f"  Output tokens: {usage_totals['output_tokens']:,}")
    print(f"  Total tokens:  {usage_totals['total_tokens']:,}")
    print(f"  Estimated cost: ${estimate_cost():.4f}")
    print(f"{'=' * 60}")
    print(f"\nFinal answer:\n{result}")


if __name__ == "__main__":
    main()

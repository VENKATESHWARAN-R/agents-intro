import marimo

__generated_with__ = "0.10.0"
app = marimo.App(width="medium")


@app.cell
def __():
    import marimo as mo

    mo.md(
        """
        # Building a Mini Coding Agent

        **Live demo for the AI Agents intro session.**

        We'll build an agent incrementally — the same pattern Copilot uses under the hood:

        1. **Bare LLM** — it can talk, but can't act
        2. **Token meter** — see what each call costs
        3. **Tools** — give it hands and eyes
        4. **The loop** — think → act → observe → repeat
        5. **Real task** — fix a bug and run tests
        6. **The bill** — total tokens and estimated cost
        """
    )
    return mo,


@app.cell
def __():
    import json
    import os
    import subprocess
    from pathlib import Path

    from dotenv import load_dotenv
    from openai import OpenAI

    load_dotenv()

    PLAYGROUND = Path(__file__).parent / "playground"
    MODEL = os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-haiku")
    API_KEY = os.getenv("OPENROUTER_API_KEY")

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=API_KEY,
    )

    usage_totals = {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}
    return (
        API_KEY,
        MODEL,
        PLAYGROUND,
        client,
        json,
        load_dotenv,
        os,
        subprocess,
        usage_totals,
        Path,
        OpenAI,
    )


@app.cell
def __(mo):
    mo.md(
        """
        ## Step 1: Bare LLM Call

        An LLM on its own can only produce text. It can't read files,
        run commands, or touch your codebase. Let's prove it.
        """
    )
    return


@app.cell
def __(API_KEY, MODEL, client, mo, usage_totals):
    if not API_KEY:
        mo.md("**Set `OPENROUTER_API_KEY` in `.env` to run this cell.**")
    else:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "user",
                    "content": "What is 2 + 2? Reply in one sentence.",
                }
            ],
        )
        usage_totals["input_tokens"] += response.usage.prompt_tokens
        usage_totals["output_tokens"] += response.usage.completion_tokens
        usage_totals["total_tokens"] += response.usage.total_tokens

        mo.md(
            f"""
            **LLM says:** {response.choices[0].message.content}

            **Tokens this call:** {response.usage.total_tokens}
            (input: {response.usage.prompt_tokens}, output: {response.usage.completion_tokens})

            The model answered from its training data. It has no access to your files,
            no ability to run code, and no memory of this conversation after we're done.
            """
        )
    return


@app.cell
def __(mo):
    mo.md(
        """
        ## Step 2: Tools — Hands and Eyes

        Tools let the LLM interact with the real world. We define three:

        | Tool | What it does |
        |------|-------------|
        | `read_file` | Read a file from the playground |
        | `write_file` | Write/update a file |
        | `run_shell` | Execute a shell command |
        """
    )
    return


@app.cell
def __(PLAYGROUND, json, subprocess):
    def read_file(path: str) -> str:
        target = (PLAYGROUND / path).resolve()
        if not str(target).startswith(str(PLAYGROUND.resolve())):
            return f"Error: path '{path}' is outside sandbox"
        if not target.exists():
            return f"Error: file '{path}' not found"
        return target.read_text()

    def write_file(path: str, content: str) -> str:
        target = (PLAYGROUND / path).resolve()
        if not str(target).startswith(str(PLAYGROUND.resolve())):
            return f"Error: path '{path}' is outside sandbox"
        target.write_text(content)
        return f"Wrote {len(content)} bytes to '{path}'"

    def run_shell(command: str) -> str:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=PLAYGROUND,
        )
        output = (result.stdout or "") + (result.stderr or "")
        if result.returncode != 0:
            output += f"\n[exit code: {result.returncode}]"
        return output or "(no output)"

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
                "description": "Read a file from the playground directory",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Relative path (e.g. 'calculator.py')"},
                    },
                    "required": ["path"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "write_file",
                "description": "Write content to a file in the playground",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string"},
                        "content": {"type": "string"},
                    },
                    "required": ["path", "content"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "run_shell",
                "description": "Run a shell command in the playground (e.g. 'python -m pytest test_calculator.py -v')",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "command": {"type": "string"},
                    },
                    "required": ["command"],
                },
            },
        },
    ]

    def execute_tool(name: str, arguments: str) -> str:
        fn = TOOL_FUNCTIONS.get(name)
        if not fn:
            return f"Error: unknown tool '{name}'"
        try:
            return fn(**json.loads(arguments))
        except Exception as e:
            return f"Error: {e}"

    return TOOL_DEFINITIONS, TOOL_FUNCTIONS, execute_tool, read_file, run_shell, write_file


@app.cell
def __(mo):
    mo.md(
        """
        ## Step 3: The Agent Loop

        This ~25-line loop **is** the agent. Everything else is plumbing.

        ```
        while the LLM wants to call tools:
            1. Send messages to LLM
            2. If LLM returns tool calls → execute them
            3. Feed results back to LLM
            4. Repeat
        When LLM stops calling tools → done
        ```
        """
    )
    return


@app.cell
def __(MODEL, TOOL_DEFINITIONS, client, execute_tool, mo, usage_totals):
    SYSTEM_PROMPT = """You are a coding assistant with tools to read/write files and run shell commands.
When given a task: read relevant files, fix the code, run tests, iterate if needed, then summarize."""

    def run_agent(task: str, max_turns: int = 15) -> tuple[str, list[str]]:
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": task},
        ]
        log: list[str] = []

        for turn in range(1, max_turns + 1):
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=TOOL_DEFINITIONS,
            )
            usage_totals["input_tokens"] += response.usage.prompt_tokens
            usage_totals["output_tokens"] += response.usage.completion_tokens
            usage_totals["total_tokens"] += response.usage.total_tokens

            message = response.choices[0].message
            messages.append(message.model_dump(exclude_none=True))

            if not message.tool_calls:
                final = message.content or "(done)"
                log.append(f"**Turn {turn} — Agent finished:** {final}")
                return final, log

            for tc in message.tool_calls:
                result = execute_tool(tc.function.name, tc.function.arguments)
                preview = result[:200] + ("..." if len(result) > 200 else "")
                log.append(
                    f"**Turn {turn} — `{tc.function.name}`**({tc.function.arguments[:80]}...)\n\n→ {preview}"
                )
                messages.append(
                    {"role": "tool", "tool_call_id": tc.id, "content": result}
                )

        return "Max turns reached", log

    return SYSTEM_PROMPT, run_agent


@app.cell
def __(mo):
    mo.md(
        """
        ## Step 4: Run the Real Task

        The playground has a `calculator.py` with a planted bug
        (tax is subtracted instead of added) and a failing test.

        **Click run on the next cell** and watch the agent loop in action.
        """
    )
    return


@app.cell
def __(API_KEY, MODEL, mo, run_agent, usage_totals):
    _task = (
        "Read todo.md for the task. Fix the bug in calculator.py "
        "so all tests in test_calculator.py pass. Run tests to verify."
    )

    if not API_KEY:
        _result = mo.md("**Set `OPENROUTER_API_KEY` in `.env` first.**")
    else:
        _final, _log = run_agent(_task)
        _log_text = "\n\n".join(_log)
        _result = mo.md(
            f"""
            ### Agent Log

            {_log_text}

            ---

            ### Final Answer

            {_final}
            """
        )
    return


@app.cell
def __(MODEL, mo, usage_totals):
  # Rough pricing for demo model
    _rates = {"input": 0.80, "output": 4.00}
    _cost = (
        usage_totals["input_tokens"] / 1_000_000 * _rates["input"]
        + usage_totals["output_tokens"] / 1_000_000 * _rates["output"]
    )

    mo.md(
        f"""
        ## Step 5: The Bill

        | Metric | Value |
        |--------|-------|
        | Model | `{MODEL}` |
        | Input tokens | {usage_totals["input_tokens"]:,} |
        | Output tokens | {usage_totals["output_tokens"]:,} |
        | Total tokens | {usage_totals["total_tokens"]:,} |
        | **Estimated cost** | **${_cost:.4f}** |

        This single bug-fix triggered multiple LLM round-trips (one per tool call).
        In Copilot Agent mode, the same pattern applies — which is why credits
        disappear faster than you'd expect.
        """
    )
    return


if __name__ == "__main__":
    app.run()

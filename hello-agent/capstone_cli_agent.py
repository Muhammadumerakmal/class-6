"""Capstone - a small CLI agent, Gemini-backed (Agent-level config), two tools.

Tools (neither is get_weather or add):
  * convert_units(value, from_unit, to_unit) - length / temperature conversion
  * text_stats(text)                         - word / char / sentence counts

Run modes:
  uv run capstone_cli_agent.py          -> interactive REPL (type 'exit' to quit)
  uv run capstone_cli_agent.py demo     -> runs the three test prompts and stops
"""

import asyncio
import os
import sys

from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel, Runner, function_tool
from dotenv import find_dotenv, load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule

load_dotenv(find_dotenv())

console = Console()

# --- Part 2 / Part 4: provider chosen at the AGENT level ---
external_client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)
llm_model = OpenAIChatCompletionsModel(
    model="gemini-3.5-flash-lite",
    openai_client=external_client,
)

# --- Part 5: @function_tool - name, docstring, type hints all matter ---
_LENGTH_TO_M = {"m": 1.0, "km": 1000.0, "mi": 1609.344, "ft": 0.3048}


@function_tool
def convert_units(value: float, from_unit: str, to_unit: str) -> str:
    """Convert a number between units.

    Supported length units: m, km, mi, ft.
    Supported temperature units: c, f.
    Use this for questions about distances, heights or temperatures.
    """
    a, b = from_unit.lower().strip(), to_unit.lower().strip()

    if a in _LENGTH_TO_M and b in _LENGTH_TO_M:
        result = value * _LENGTH_TO_M[a] / _LENGTH_TO_M[b]
        return f"{value} {a} = {result:.4g} {b}"

    if {a, b} == {"c", "f"}:
        result = value * 9 / 5 + 32 if a == "c" else (value - 32) * 5 / 9
        return f"{value}°{a.upper()} = {result:.4g}°{b.upper()}"

    # Part 13: return the error instead of raising, so the model can recover.
    return f"Error: can't convert {from_unit!r} to {to_unit!r}. Use length (m/km/mi/ft) or temp (c/f), not a mix."


@function_tool
def text_stats(text: str) -> str:
    """Report statistics about a piece of text the user provides.

    Returns word count, character count, sentence count and average word length.
    Use this when the user gives you some text and asks how long / how many words it is.
    """
    words = text.split()
    sentences = sum(text.count(ch) for ch in ".!?") or 1
    avg_len = sum(len(w) for w in words) / len(words) if words else 0
    return (
        f"words: {len(words)}, characters: {len(text)}, "
        f"sentences: {sentences}, avg word length: {avg_len:.1f}"
    )


agent = Agent(
    name="Toolbox",
    instructions=(
        "You are a concise assistant with two tools. "
        "Use convert_units for distance/height/temperature math. "
        "Use text_stats when the user hands you text and asks about its length. "
        "For anything else, just answer directly - do not force a tool."
    ),
    model=llm_model,
    tools=[convert_units, text_stats],
)


def _tools_fired(result) -> list[str]:
    return [i.raw_item.name for i in result.new_items if type(i).__name__ == "ToolCallItem"]


async def run_demo() -> None:
    prompts = [
        "How many miles is 5 kilometres?",
        "How many words are in: 'The quick brown fox jumps over the lazy dog'?",
        "What's an easy way to remember the difference between 'affect' and 'effect'?",
    ]
    for i, p in enumerate(prompts, start=1):
        result = await Runner.run(agent, p)
        console.print(Rule(f"[bold]test {i}[/]"))
        console.print(Panel(p, title="[bold]prompt[/]", border_style="cyan"))
        console.print(f"[yellow]tool fired:[/] {_tools_fired(result) or '[dim](none - answered directly)[/]'}")
        console.print(Panel(result.final_output, title="[bold]Toolbox[/]", border_style="green"))
        await asyncio.sleep(2)


async def repl() -> None:
    console.print("[bold]Toolbox CLI[/] - ask me to convert units or analyse text. Type 'exit' to quit.")
    history: list = []
    while True:
        try:
            user = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print()
            break
        if user.lower() in {"exit", "quit"}:
            break
        if not user:
            continue
        history.append({"role": "user", "content": user})
        result = await Runner.run(agent, history)
        fired = _tools_fired(result)
        if fired:
            console.print(f"[dim](used: {', '.join(fired)})[/]")
        console.print(f"[green]bot>[/] {result.final_output}")
        history = result.to_input_list()  # Part 12: carry the whole conversation forward


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        asyncio.run(run_demo())
    else:
        asyncio.run(repl())

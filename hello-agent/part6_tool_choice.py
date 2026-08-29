"""Part 6 - Model Settings: tool_choice.

Same weather-and-add agent as Part 5, same question, run three times - the only
thing that changes is model_settings=ModelSettings(tool_choice=...):

  "auto"     - the model decides whether to call a tool (this is the default)
  "required" - the model MUST call a tool before it may answer
  "none"     - the model sees the tool schemas but is forbidden to call them

Answers are printed side by side, with the list of tools each run actually
invoked.
"""

import asyncio
import os

from agents import (
    Agent,
    AsyncOpenAI,
    ModelSettings,
    OpenAIChatCompletionsModel,
    Runner,
    function_tool,
)
from dotenv import find_dotenv, load_dotenv
from openai import RateLimitError
from rich.console import Console
from rich.table import Table

load_dotenv(find_dotenv())

console = Console()

external_client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)
llm_model = OpenAIChatCompletionsModel(
    model="gemini-3.5-flash-lite",  # separate free-tier quota bucket from gemini-2.5-flash
    openai_client=external_client,
)


@function_tool
def get_weather(city: str) -> str:
    """Get the current weather for a given city."""
    return f"The weather in {city} is sunny and 25C."


@function_tool
def add(a: int, b: int) -> int:
    """Add two numbers together."""
    return a + b


PROMPT = "What's 42 plus 58, and what's the weather in Lahore?"


async def run_with(choice: str) -> tuple[str, list[str]]:
    """Run the agent once with a given tool_choice; return (answer, tools_called)."""
    agent = Agent(
        name=f"{choice} agent",
        instructions="You are a helpful assistant. Use tools when they help you answer.",
        model=llm_model,
        tools=[get_weather, add],
        model_settings=ModelSettings(tool_choice=choice),
    )
    result = await Runner.run(agent, PROMPT)
    tools_called = [
        getattr(item.raw_item, "name", "?")
        for item in result.new_items
        if type(item).__name__ == "ToolCallItem"
    ]
    return result.final_output, tools_called


async def main() -> None:
    choices = ("auto", "required", "none")
    results: list[tuple[str, list[str]]] = []
    for i, choice in enumerate(choices):
        console.print(f"[dim]running tool_choice={choice!r}...[/]")
        try:
            results.append(await run_with(choice))
        except RateLimitError:
            results.append(("[red]rate-limited - rerun this part[/]", []))
        if i < len(choices) - 1:
            await asyncio.sleep(15)  # stay under Gemini free tier: 5 requests/min

    table = Table(title=f'"{PROMPT}"', show_lines=True)
    for c in choices:
        table.add_column(f"tool_choice={c!r}", overflow="fold", ratio=1)

    table.add_row(*(", ".join(tools) or "[dim](none called)[/]" for _, tools in results))
    table.add_row(*(answer for answer, _ in results))
    console.print(table)


if __name__ == "__main__":
    asyncio.run(main())

"""Part 5 - Basic tool use with @function_tool.

Two tools:
  * get_weather(city: str) -> str   - returns a hardcoded string
  * add(a: int, b: int) -> int      - real arithmetic

Both are wired into the agent. One prompt asks for BOTH an arithmetic result
and a weather lookup, so we can watch the model pick both tools in one turn and
combine their results into a single answer.

Each tool prints when it actually runs, and after the run we replay
result.new_items so you can see the tool calls / tool outputs / final message
in order.
"""

import asyncio
import os

from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel, Runner, function_tool
from dotenv import find_dotenv, load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule

load_dotenv(find_dotenv())

console = Console()

external_client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)
llm_model = OpenAIChatCompletionsModel(
    model="gemini-2.5-flash",
    openai_client=external_client,
)


@function_tool
def get_weather(city: str) -> str:
    """Get the current weather for a given city."""
    console.log(f"[yellow]TOOL RUN[/] get_weather(city={city!r})")
    return f"The weather in {city} is sunny and 25C."


@function_tool
def add(a: int, b: int) -> int:
    """Add two numbers together."""
    console.log(f"[yellow]TOOL RUN[/] add(a={a}, b={b})")
    return a + b


agent = Agent(
    name="Assistant",
    instructions="You are a helpful assistant. Use tools when they help you answer.",
    model=llm_model,
    tools=[get_weather, add],
)

PROMPT = "What's 42 plus 58, and what's the weather in Lahore?"


async def main() -> None:
    console.print(Panel(PROMPT, title="[bold]Prompt[/]", border_style="cyan"))

    result = await Runner.run(agent, PROMPT)

    console.print(Rule("[bold]run items, in order[/]"))
    for item in result.new_items:
        kind = type(item).__name__
        raw = getattr(item, "raw_item", None)
        detail = ""
        if kind == "ToolCallItem":
            name = getattr(raw, "name", "?")
            args = getattr(raw, "arguments", "")
            detail = f"[cyan]{name}[/]({args})"
        elif kind == "ToolCallOutputItem":
            detail = f"-> {getattr(item, 'output', '')}"
        elif kind == "MessageOutputItem":
            detail = "final assistant message"
        console.print(f"  [bold]{kind}[/] {detail}")

    console.print(Rule("[bold]final answer[/]"))
    console.print(Panel(result.final_output, border_style="green"))


if __name__ == "__main__":
    console.print(Rule("[bold]hello-agent - Part 5 - tools[/]"))
    asyncio.run(main())

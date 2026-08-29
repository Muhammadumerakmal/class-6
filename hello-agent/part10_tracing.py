"""Part 10 - Tracing: seeing what your agent actually did.

Tracing is ON by default. The only wrinkle with Gemini: inference runs on
Gemini, but the trace dashboard is OpenAI's, so EXPORTING traces needs an
OpenAI key (it is used only to upload - inference never touches OpenAI).

  * no set_tracing_disabled(...) anywhere
  * set_tracing_export_api_key(<OpenAI key>) so the upload is authorised
  * two consecutive Runner.run calls wrapped in ONE `with trace(...)` block,
    so both show up as spans under a single trace instead of two separate ones
"""

import asyncio
import os

from agents import (
    Agent,
    AsyncOpenAI,
    OpenAIChatCompletionsModel,
    Runner,
    function_tool,
    set_tracing_export_api_key,
    trace,
)
from dotenv import find_dotenv, load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule

load_dotenv(find_dotenv())

console = Console()

# Inference runs on Gemini; this key is used ONLY to upload traces.
set_tracing_export_api_key(os.getenv("OPENAI_API_KEY", ""))

external_client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)
llm_model = OpenAIChatCompletionsModel(
    model="gemini-3.5-flash-lite",
    openai_client=external_client,
)


@function_tool
def get_weather(city: str) -> str:
    """Get the current weather for a given city."""
    return f"The weather in {city} is sunny and 25C."


agent = Agent(
    name="WeatherAgent",
    instructions="You are a helpful assistant.",
    model=llm_model,
    tools=[get_weather],
)


async def main() -> None:
    # A single trace wrapping BOTH runs. Everything inside becomes spans of it.
    with trace("Weather workflow") as t:
        console.print(f"[dim]trace_id: {t.trace_id}[/]")

        first = await Runner.run(agent, "What's the weather in Karachi?")
        console.print(Panel(first.final_output, title="[bold]run 1[/]", border_style="green"))

        second = await Runner.run(
            agent, f"Rate this weather report out of 10 and say why: {first.final_output}"
        )
        console.print(Panel(second.final_output, title="[bold]run 2[/]", border_style="green"))

    console.print(
        "\n[bold]Open https://platform.openai.com/traces and find 'Weather workflow'.[/]"
    )


if __name__ == "__main__":
    console.print(Rule("[bold]hello-agent - Part 10 - tracing[/]"))
    asyncio.run(main())

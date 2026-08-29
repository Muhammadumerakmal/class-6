"""Part 11 - Agents as Tools: one agent calling another.

A Writing Coach owns two specialists, each wrapped with .as_tool():
  * translate_to_spanish  <- a Spanish-translator agent
  * summarize_text        <- a summarizer agent

The coach stays in charge of the conversation. A specialist runs, returns its
text, and the coach writes the final answer around it - exactly the tool loop
from Part 5, with an agent where the Python function used to be.
"""

import asyncio
import os

from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel, Runner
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
    model="gemini-3.5-flash-lite",
    openai_client=external_client,
)

spanish = Agent(
    name="Spanish Translator",
    instructions="Translate what the user says into Spanish. Only output Spanish.",
    model=llm_model,
)

summarizer = Agent(
    name="Summarizer",
    instructions="Summarize the given text in 2 short bullet points.",
    model=llm_model,
)

coach = Agent(
    name="Writing Coach",
    instructions=(
        "You help users improve messages.\n"
        "- If they ask for Spanish, call translate_to_spanish.\n"
        "- If they ask for a summary, call summarize_text.\n"
        "- Otherwise, give a short writing tip yourself.\n"
        "Always reply to the user in your own voice, wrapping any specialist output."
    ),
    model=llm_model,
    tools=[
        spanish.as_tool(
            tool_name="translate_to_spanish",
            tool_description="Translate user text to Spanish.",
        ),
        summarizer.as_tool(
            tool_name="summarize_text",
            tool_description="Summarize text in 2 bullets.",
        ),
    ],
)

REQUESTS = [
    "Please translate to Spanish: I love hands-on examples.",
    (
        "Summarize this: The OpenAI Agents SDK lets you define an agent as a name plus "
        "instructions, give it tools, and run it with a Runner. Tools can be plain Python "
        "functions or other agents. The Runner drives a loop: call the model, run any tool "
        "calls, feed results back, repeat until a final text answer."
    ),
    "Quick tip: how do I make this sentence stronger? 'The meeting was good.'",
]


async def main() -> None:
    for i, request in enumerate(REQUESTS, start=1):
        result = await Runner.run(coach, request)

        tools_fired = [
            getattr(item.raw_item, "name", "?")
            for item in result.new_items
            if type(item).__name__ == "ToolCallItem"
        ]
        console.print(Rule(f"[bold]request {i}[/]"))
        console.print(Panel(request, title="[bold]user[/]", border_style="cyan"))
        console.print(f"[yellow]tool fired:[/] {tools_fired or '[dim](none - coach answered directly)[/]'}")
        console.print(
            Panel(result.final_output, title="[bold]Writing Coach (final)[/]", border_style="green")
        )
        await asyncio.sleep(2)


if __name__ == "__main__":
    console.print(Rule("[bold]hello-agent - Part 11 - agents as tools[/]"))
    asyncio.run(main())

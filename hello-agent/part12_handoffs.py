"""Part 12 - Handoffs: transferring the conversation.

Same two specialists as Part 11, but wired as HANDOFFS instead of as_tool().
Now the coach is a ROUTER: it does not wrap the specialist's output, it hands
the whole conversation over and the specialist answers the user directly.

For each request we print:
  * result.last_agent.name        - who actually produced the answer
  * any HandoffCallItem           - the router asking to transfer
  * any HandoffOutputItem         - the specialist accepting the transfer
"""

import asyncio
import os

from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel, Runner, handoff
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
    instructions="Translate the user's message into Spanish. Only output Spanish.",
    model=llm_model,
)

summarizer = Agent(
    name="Summarizer",
    instructions="Summarize the user's text in 2 short bullet points.",
    model=llm_model,
)

coach = Agent(
    name="Writing Coach",
    instructions=(
        "You route writing requests:\n"
        "- asks for Spanish / translation -> hand off to Spanish Translator.\n"
        "- asks for a summary -> hand off to Summarizer.\n"
        "- anything else -> answer with a short writing tip yourself, no handoff.\n"
        "After a handoff the specialist continues the conversation with the user."
    ),
    model=llm_model,
    handoffs=[spanish, handoff(summarizer)],  # bare agent OR handoff(agent) - both legal
)

REQUESTS = [
    "Please translate to Spanish: I love hands-on examples.",
    (
        "Summarize this: The OpenAI Agents SDK lets you define an agent as a name plus "
        "instructions, give it tools, and run it with a Runner. The Runner drives a loop: "
        "call the model, run any tool calls, feed results back, repeat until a final answer."
    ),
    "Quick tip: how do I make this sentence stronger? 'The meeting was good.'",
]


async def main() -> None:
    for i, request in enumerate(REQUESTS, start=1):
        result = await Runner.run(coach, request)

        console.print(Rule(f"[bold]request {i}[/]"))
        console.print(Panel(request, title="[bold]user[/]", border_style="cyan"))
        console.print(f"[bold yellow]result.last_agent.name:[/] {result.last_agent.name}")

        for item in result.new_items:
            kind = type(item).__name__
            if kind == "HandoffCallItem":
                name = getattr(item.raw_item, "name", "?")
                console.print(f"  [magenta]HandoffCallItem[/]   router called -> {name}")
            elif kind == "HandoffOutputItem":
                src = getattr(getattr(item, "source_agent", None), "name", "?")
                tgt = getattr(getattr(item, "target_agent", None), "name", "?")
                console.print(f"  [magenta]HandoffOutputItem[/] transfer accepted: {src} -> {tgt}")

        console.print(
            Panel(result.final_output, title=f"[bold]answered by {result.last_agent.name}[/]", border_style="green")
        )
        await asyncio.sleep(2)


if __name__ == "__main__":
    console.print(Rule("[bold]hello-agent - Part 12 - handoffs[/]"))
    asyncio.run(main())

"""Part 2 - Gemini Key Integration (a different provider).

Same Agent, same Runner as Part 1. The ONLY change is the model handed to the
Agent: instead of the SDK's default OpenAI model, we point an OpenAI-compatible
client at Gemini's endpoint and wrap it as a Chat Completions model.
"""

import os

from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel, Runner
from dotenv import find_dotenv, load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule

load_dotenv(find_dotenv())

console = Console()

# 1. Point an OpenAI-compatible HTTP client at Gemini's endpoint instead of OpenAI's.
#    AsyncOpenAI is just a client shaped for OpenAI's API contract; Gemini implements
#    that same contract at a different base_url, so the same class works unchanged.
external_client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

# 2. Wrap that client as a model object the SDK understands.
#    "Call this client using the Chat Completions format, with this model name."
llm_model = OpenAIChatCompletionsModel(
    model="gemini-2.5-flash",
    openai_client=external_client,
)

# 3. Hand that model to the Agent. Everything else is identical to Part 1.
agent = Agent(
    name="Assistant",
    instructions="You are a helpful assistant",
    model=llm_model,
)

PROMPT = "Write a haiku about recursion in programming."


def main() -> None:
    console.print(Rule("[bold magenta]hello-agent - Part 2 (Gemini)[/]"))
    console.print(Panel(PROMPT, title="[bold]Prompt[/]", border_style="magenta"))

    with console.status("[bold green]Thinking...[/]", spinner="dots"):
        result = Runner.run_sync(agent, PROMPT)

    console.print(
        Panel(
            result.final_output,
            title=f"[bold]{agent.name}[/] (gemini-2.5-flash)",
            border_style="green",
        )
    )


if __name__ == "__main__":
    main()

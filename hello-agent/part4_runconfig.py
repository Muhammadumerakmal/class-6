"""Part 4 - Model configuration at the RUN level (RunConfig).

Parts 2/3 set the model on the Agent itself (`Agent(model=...)`) - Agent-level
config. Here the Agent is left UNCONFIGURED, and the Gemini model is supplied
per-call through a RunConfig passed to Runner.run(..., run_config=...).

Same agent object, called twice:
  * once with no run_config  -> falls back to the SDK's default OpenAI model
  * once with the Gemini run_config -> that one call uses gemini-2.5-flash

Precedence, most specific wins:  Agent level > Run level > Global level.
"""

import asyncio
import os

from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel, Runner
from agents.run import RunConfig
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

# The agent carries NO model= . On its own it will use the SDK's default (OpenAI).
agent = Agent(
    name="Assistant",
    instructions="You are a helpful assistant.",
)

# The override lives here, not on the agent. It only applies to a run that is
# explicitly handed this object.
gemini_run_config = RunConfig(
    model=OpenAIChatCompletionsModel(
        model="gemini-2.5-flash",
        openai_client=external_client,
    ),
    tracing_disabled=True,  # OpenAI's trace dashboard expects an OpenAI key
)

QUESTION = "In one short sentence, say which company trained you."


async def main() -> None:
    console.print(f"[dim]agent.model on the object itself: {agent.model!r}[/]\n")

    # 1. No run_config -> Agent-level default -> SDK's built-in OpenAI model.
    default_result = await Runner.run(agent, QUESTION)
    console.print(
        Panel(
            default_result.final_output,
            title="[bold]run 1: no run_config[/]  (Agent default -> OpenAI)",
            border_style="green",
        )
    )

    # 2. Same agent, same prompt, but this ONE call is overridden to Gemini.
    gemini_result = await Runner.run(agent, QUESTION, run_config=gemini_run_config)
    console.print(
        Panel(
            gemini_result.final_output,
            title="[bold]run 2: run_config=gemini_run_config[/]  (Run-level -> gemini-2.5-flash)",
            border_style="magenta",
        )
    )

    console.print(
        f"\n[dim]agent.model after both runs: {agent.model!r}  "
        f"<- unchanged; the agent was never configured[/]"
    )


if __name__ == "__main__":
    console.print(Rule("[bold]hello-agent - Part 4 - Run-level model config[/]"))
    asyncio.run(main())

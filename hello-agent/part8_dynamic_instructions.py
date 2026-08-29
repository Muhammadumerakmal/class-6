"""Part 8 - Dynamic Instructions: a system prompt that changes.

Instead of a fixed string, `instructions` can be a callable that runs at the
start of every turn and returns the string to use as THAT turn's system prompt.
It must take exactly two parameters: (context_wrapper, agent).

  version 1 - a plain function that greets the user by name and names the agent
  version 2 - a callable class that also counts how many times it has run
"""

import asyncio
import os
from dataclasses import dataclass

from agents import (
    Agent,
    AsyncOpenAI,
    OpenAIChatCompletionsModel,
    RunContextWrapper,
    Runner,
)
from dotenv import find_dotenv, load_dotenv
from openai import RateLimitError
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
    model="gemini-3.5-flash-lite",  # gemini-2.5-flash free tier is 20 requests/day
    openai_client=external_client,
)


@dataclass
class UserInfo:
    name: str
    uid: int


# --------------------------------------------------------------------------
# version 1: instructions as a plain (context, agent) -> str function
# --------------------------------------------------------------------------
def dynamic_instructions(ctx: RunContextWrapper[UserInfo], agent: Agent) -> str:
    prompt = (
        f"You are {agent.name}, a helpful assistant. "
        f"The user's name is {ctx.context.name} (uid {ctx.context.uid}); "
        f"greet them by name, then answer their question in one short sentence."
    )
    # This runs immediately before the model call, so printing here shows the
    # exact system prompt the model is about to receive.
    console.print(Panel(prompt, title="[bold]resolved system prompt (v1)[/]", border_style="yellow"))
    return prompt


# --------------------------------------------------------------------------
# version 2: any callable works - a class instance keeps state between runs
# --------------------------------------------------------------------------
class CountingInstructions:
    def __init__(self) -> None:
        self.count = 0

    def __call__(self, ctx: RunContextWrapper[UserInfo], agent: Agent) -> str:
        self.count += 1
        if self.count == 1:
            prompt = (
                f"You are {agent.name}. This is your first interaction with "
                f"{ctx.context.name} - be warm and welcoming. One short sentence."
            )
        else:
            prompt = (
                f"You are {agent.name}. Interaction #{self.count} with "
                f"{ctx.context.name} - be brief and direct. One short sentence."
            )
        console.print(
            Panel(
                prompt,
                title=f"[bold]resolved system prompt (v2, call #{self.count})[/]",
                border_style="yellow",
            )
        )
        return prompt


async def main() -> None:
    user = UserInfo(name="Ali", uid=123)

    console.print(Rule("[bold]version 1: function[/]"))
    agent_v1 = Agent[UserInfo](
        name="Genius",
        instructions=dynamic_instructions,
        model=llm_model,
    )
    result = await Runner.run(agent_v1, "What is 17 * 23?", context=user)
    console.print(Panel(result.final_output, title="[bold]answer[/]", border_style="green"))

    console.print(Rule("[bold]version 2: counting class (3 runs)[/]"))
    agent_v2 = Agent[UserInfo](
        name="Genius",
        instructions=CountingInstructions(),
        model=llm_model,
    )
    for _ in range(3):
        try:
            result = await Runner.run(agent_v2, "Tell me about AI.", context=user)
            console.print(Panel(result.final_output, title="[bold]answer[/]", border_style="green"))
        except RateLimitError:
            console.print("[red]rate-limited - the prompt above still shows the counter working[/]")
        await asyncio.sleep(3)


if __name__ == "__main__":
    console.print(Rule("[bold]hello-agent - Part 8 - dynamic instructions[/]"))
    asyncio.run(main())

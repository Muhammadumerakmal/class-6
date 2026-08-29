"""Part 7 - Local Context: data your tools see and the LLM doesn't.

You define a plain object (a dataclass here), hand it to Runner.run(context=...),
and the SDK wraps it in a RunContextWrapper that every tool receives as its
first parameter. The context is NEVER sent to the model - proof at the bottom,
where we print the tool's generated JSON schema and it's empty.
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
    function_tool,
)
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


@dataclass
class UserInfo:
    name: str
    uid: int


@function_tool
async def fetch_user_age(wrapper: RunContextWrapper[UserInfo]) -> str:
    """Returns the age of the user."""
    # The name is read from the context object - it was never in the prompt.
    return f"User {wrapper.context.name} is 47 years old"


async def main() -> None:
    user_info = UserInfo(name="Ali", uid=123)

    # Agent[UserInfo]: every tool/hook/callback in this run shares this context type.
    agent = Agent[UserInfo](
        name="Assistant",
        instructions="You are a helpful assistant.",
        model=llm_model,
        tools=[fetch_user_age],
    )

    # Note: the prompt never mentions "Ali". The model asks for the user's age,
    # the SDK runs the tool, and the tool reads the name out of the context.
    result = await Runner.run(
        starting_agent=agent,
        input="What is the age of the user?",
        context=user_info,
    )
    console.print(Panel(result.final_output, title="[bold]final answer[/]", border_style="green"))

    console.print(Rule("[bold]fetch_user_age.params_json_schema[/]"))
    console.print(fetch_user_age.params_json_schema)


if __name__ == "__main__":
    console.print(Rule("[bold]hello-agent - Part 7 - local context[/]"))
    asyncio.run(main())

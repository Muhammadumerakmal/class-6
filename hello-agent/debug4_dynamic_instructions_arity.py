"""Debug-it #4 - dynamic instructions callable with the wrong number of params.

The SDK requires an `instructions` callable to accept EXACTLY two parameters:
(context_wrapper, agent). Here it takes only `ctx`. Run to see the exact
TypeError, then see the one-line fix.
"""

import asyncio
import os
from dataclasses import dataclass

from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel, RunContextWrapper, Runner
from dotenv import find_dotenv, load_dotenv

load_dotenv(find_dotenv())

external_client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)
llm_model = OpenAIChatCompletionsModel(
    model="gemini-3.5-flash-lite",
    openai_client=external_client,
)


@dataclass
class UserInfo:
    name: str
    uid: int


# FIXED: exactly two parameters, (context_wrapper, agent) - both required even
# if you don't use `agent`. Name them whatever you like; arity is what matters.
def dynamic_instructions(ctx: RunContextWrapper[UserInfo], agent: Agent) -> str:
    return f"You are {agent.name}, a helpful assistant. The user's name is {ctx.context.name}."


agent = Agent[UserInfo](
    name="Assistant",
    instructions=dynamic_instructions,
    model=llm_model,
)


async def main() -> None:
    user = UserInfo(name="Ali", uid=123)
    result = await Runner.run(agent, "Say hello to me by name.", context=user)
    print(result.final_output)


if __name__ == "__main__":
    asyncio.run(main())

"""Debug-it #7 - forget to pass context=user_info.

The tool is the same as Part 7: it reads wrapper.context.name. But the
Runner.run call no longer passes context=..., so there is nothing behind
wrapper.context. Run to see the exact error.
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


# failure_error_function=None -> the SDK does NOT swallow tool exceptions into a
# polite string for the model; the real exception propagates so we can see it.
@function_tool(failure_error_function=None)
async def fetch_user_age(wrapper: RunContextWrapper[UserInfo]) -> str:
    """Returns the age of the user."""
    return f"User {wrapper.context.name} is 47 years old"  # <-- this line


async def main() -> None:
    user_info = UserInfo(name="Ali", uid=123)

    agent = Agent[UserInfo](
        name="Assistant",
        instructions="You are a helpful assistant.",
        model=llm_model,
        tools=[fetch_user_age],
    )

    # BUG: context=user_info was removed
    result = await Runner.run(
        starting_agent=agent,
        input="What is the age of the user?",
    )
    print(result.final_output)


if __name__ == "__main__":
    asyncio.run(main())

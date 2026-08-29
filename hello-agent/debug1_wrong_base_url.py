"""Debug-it #1 - a deliberately WRONG base_url.

The correct Gemini OpenAI-compatible endpoint is:
    https://generativelanguage.googleapis.com/v1beta/openai/

Here we use "/v1/openai/" instead of "/v1beta/openai/" - a realistic typo
(Gemini's OpenAI-compat layer only lives under v1beta). The AsyncOpenAI client
POSTs to a path that doesn't exist, so the call fails.

Run this to see the exact error, then see the FIX walk-through.
"""

import asyncio
import os

from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel, Runner
from dotenv import find_dotenv, load_dotenv

load_dotenv(find_dotenv())

# WRONG: "v1" instead of "v1beta"
external_client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1/openai/",
)

llm_model = OpenAIChatCompletionsModel(
    model="gemini-3.5-flash-lite",  # fresh quota, so the base_url bug isn't masked by a 429
    openai_client=external_client,
)

agent = Agent(name="Assistant", instructions="You are a helpful assistant.", model=llm_model)


async def main() -> None:
    result = await Runner.run(agent, "Say hello.")
    print(result.final_output)


if __name__ == "__main__":
    asyncio.run(main())

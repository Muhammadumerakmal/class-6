"""Debug-it #2 - rename the tool function, leave references to the old name.

The function is now `fetch_weather`, but:
  * the docstring still talks about "get_weather"
  * the tools list still says   tools=[get_weather]
  * the instructions still tell the model to call "get_weather"

Run it to see what breaks first, then see the FIX walk-through.
"""

import asyncio
import os

from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel, Runner, function_tool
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


@function_tool
def fetch_weather(city: str) -> str:
    # Docstring still names the old function - harmless: the docstring only
    # becomes the tool DESCRIPTION, never the tool NAME. (Worth cleaning anyway.)
    """get_weather returns the current weather for a given city."""
    return f"The weather in {city} is sunny and 25C."


agent = Agent(
    name="Weather Assistant",
    # instructions STILL say the old name on purpose - to show it doesn't matter
    instructions="You are a helpful assistant. Always call get_weather to answer weather questions.",
    model=llm_model,
    tools=[fetch_weather],  # FIX 1: reference the real object
)


async def main() -> None:
    # The tool's REGISTERED name is derived from the function name:
    print("registered tool name:", fetch_weather.name)  # -> 'fetch_weather'

    result = await Runner.run(agent, "What's the weather in Lahore?")
    print(result.final_output)

    tool_calls = [
        i.raw_item.name for i in result.new_items if type(i).__name__ == "ToolCallItem"
    ]
    print("tool actually called:", tool_calls)  # -> ['fetch_weather'], not 'get_weather'


if __name__ == "__main__":
    asyncio.run(main())

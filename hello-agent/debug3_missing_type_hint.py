"""Debug-it #3 - remove the type hint from a tool parameter.

`city` has no `: str` annotation now. Does @function_tool still build a usable
tool? What does the generated schema look like? Run to find out.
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
def get_weather(city) -> str:  # <-- no type hint on `city`
    """Get the current weather for a given city."""
    return f"The weather in {city} is sunny and 25C (type received: {type(city).__name__})"


agent = Agent(
    name="Weather Assistant",
    instructions="You are a helpful assistant. Use the weather tool for weather questions.",
    model=llm_model,
    tools=[get_weather],
)


async def main() -> None:
    print("params_json_schema:", get_weather.params_json_schema)
    print("strict_json_schema:", getattr(get_weather, "strict_json_schema", "n/a"))
    print("-" * 60)

    result = await Runner.run(agent, "What's the weather in Lahore?")
    raw_tool_output = next(
        (i.output for i in result.new_items if type(i).__name__ == "ToolCallOutputItem"),
        None,
    )
    print("raw tool output:", raw_tool_output)
    print("final:", result.final_output)


if __name__ == "__main__":
    asyncio.run(main())

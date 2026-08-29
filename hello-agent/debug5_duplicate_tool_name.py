"""Debug-it #5 - two as_tool specialists sharing one tool_name.

Both the Spanish translator and the summarizer are wrapped as "process_text".
Run the coach and see what happens, then see the fix.
"""

import asyncio
import os

from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel, Runner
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

spanish = Agent(
    name="Spanish Translator",
    instructions="Translate the user text into Spanish. Only output Spanish.",
    model=llm_model,
)
summarizer = Agent(
    name="Summarizer",
    instructions="Summarize the user text in 2 short bullet points.",
    model=llm_model,
)

coach = Agent(
    name="Writing Coach",
    instructions=(
        "If the user wants Spanish, call the translate tool. "
        "If they want a summary, call the summarize tool. "
        "Wrap the result in your own reply."
    ),
    model=llm_model,
    tools=[
        # FIX: one unique name per specialist
        spanish.as_tool(tool_name="translate_to_spanish", tool_description="Translate user text to Spanish."),
        summarizer.as_tool(tool_name="summarize_text", tool_description="Summarize text in 2 bullets."),
    ],
)


async def main() -> None:
    tool_names = [t.name for t in coach.tools]
    print("coach.tools names:", tool_names)

    for request in (
        "Please translate to Spanish: I love hands-on examples.",
        "Summarize this: Agents call tools in a loop until they produce a final answer.",
    ):
        result = await Runner.run(coach, request)
        fired = [i.raw_item.name for i in result.new_items if type(i).__name__ == "ToolCallItem"]
        print(f"\nrequest: {request}")
        print(f"tool fired: {fired}")
        print(f"answer: {result.final_output}")


if __name__ == "__main__":
    asyncio.run(main())

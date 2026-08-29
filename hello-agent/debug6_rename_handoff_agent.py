"""Debug-it #6 - rename a handoff target, leave the old tool name in the router.

"Fitness Coach" was renamed to "Running Coach". The handoff tool name is
GENERATED from the agent's name, so it changed too:
    "Fitness Coach"  -> transfer_to_fitness_coach
    "Running Coach"  -> transfer_to_running_coach
...but the router's instructions still say transfer_to_fitness_coach.

We run the STALE version, then the FIXED version, and print what each routed to.
"""

import asyncio
import os

from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel, Runner, handoff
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

# was: name="Fitness Coach"
running_coach = Agent(
    name="Running Coach",
    instructions="You're a running coach. Give a short, encouraging weekly plan. No medical advice.",
    model=llm_model,
)
study_coach = Agent(
    name="Study Coach",
    instructions="You're a study planner. Give a small, doable one-week schedule.",
    model=llm_model,
)

STALE_RULES = (
    "Route the user. For running/workout/stamina, call `transfer_to_fitness_coach`. "  # STALE NAME
    "For exams/study/focus, call `transfer_to_study_coach`. Always route, never answer yourself."
)
FIXED_RULES = (
    "Route the user. For running/workout/stamina, hand off to the running coach. "  # name-free
    "For exams/study/focus, hand off to the study coach. Always route, never answer yourself."
)


def make_router(rules: str) -> Agent:
    return Agent(
        name="Coach Router",
        instructions=rules,
        model=llm_model,
        handoffs=[running_coach, study_coach],
    )


async def route(rules: str, label: str) -> None:
    result = await Runner.run(make_router(rules), "I want to run 5km in 8 weeks. Can you help?")
    handoff_calls = [
        i.raw_item.name for i in result.new_items if type(i).__name__ == "HandoffCallItem"
    ]
    print(f"[{label}] handoff calls: {handoff_calls or 'NONE - router answered itself'}")
    print(f"[{label}] answered by : {result.last_agent.name}")


async def main() -> None:
    # Where the name comes from - generated from agent.name, not chosen by you:
    print("handoff(running_coach).tool_name =", handoff(running_coach).tool_name)
    print("router instructions still say     = transfer_to_fitness_coach  (no such tool)")
    print("-" * 60)

    await route(STALE_RULES, "STALE")
    await asyncio.sleep(2)
    await route(FIXED_RULES, "FIXED")


if __name__ == "__main__":
    asyncio.run(main())

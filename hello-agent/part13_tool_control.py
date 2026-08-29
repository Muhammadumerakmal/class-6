"""Part 13 - Advanced Tool Control: stopping, gating, failing well.

Three controls in one agent:

  1. StopAtTools(["finalize_answer"]) - when the model calls finalize_answer,
     that tool's raw output becomes the final answer; the LLM loop stops there.

  2. max_turns=2 wrapped in try/except MaxTurnsExceeded - the loop may call the
     LLM at most twice, then the SDK raises instead of looping forever.

  3. @function_tool(is_enabled=premium_only) on deep_research - the tool is only
     OFFERED to the model when context.subscription_tier is premium/enterprise.
     A disabled tool is never mentioned to the model at all.

We run agent.get_all_tools(ctx) with a free context and a premium context to
show exactly which tools each user's model would be offered.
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
    StopAtTools,
    function_tool,
)
from agents.exceptions import MaxTurnsExceeded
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
    model="gemini-3.5-flash-lite",
    openai_client=external_client,
)


@dataclass
class UserContext:
    user_id: str
    subscription_tier: str = "free"


def premium_only(ctx: RunContextWrapper[UserContext], agent: Agent) -> bool:
    """is_enabled predicate: only premium/enterprise users get this tool."""
    return ctx.context.subscription_tier in ("premium", "enterprise")


@function_tool
def search_web(query: str) -> str:
    """Do a quick web search for a query."""
    return f"Top result for {query!r}: (stub) agents are LLMs that can call tools."


@function_tool(is_enabled=premium_only)
def deep_research(topic: str) -> str:
    """Run an expensive, in-depth research pass on a topic. Premium only."""
    return f"Deep research on {topic!r}: (stub) 12 sources synthesised."


@function_tool
def finalize_answer(text: str) -> str:
    """Submit the finished answer to the user. Call this exactly once, last."""
    return f"FINAL: {text}"


agent = Agent[UserContext](
    name="Researcher",
    instructions=(
        "Answer the user's request. Call exactly one tool per turn. "
        "When you have enough to answer, call finalize_answer with the full answer."
    ),
    model=llm_model,
    tools=[search_web, deep_research, finalize_answer],
    tool_use_behavior=StopAtTools(stop_at_tool_names=["finalize_answer"]),
)


async def offered_tool_names(tier: str) -> list[str]:
    """Which tools would this user's model actually be offered?"""
    ctx = RunContextWrapper(UserContext(user_id="u1", subscription_tier=tier))
    tools = await agent.get_all_tools(ctx)
    return [t.name for t in tools]


async def main() -> None:
    # ---- 3. is_enabled: free vs premium tool visibility ----
    console.print(Rule("[bold]tools the model is offered[/]"))
    free_tools = await offered_tool_names("free")
    premium_tools = await offered_tool_names("premium")
    console.print(f"[cyan]free[/]    -> {free_tools}")
    console.print(f"[green]premium[/] -> {premium_tools}")
    console.print(
        f"[yellow]difference:[/] premium additionally gets "
        f"{sorted(set(premium_tools) - set(free_tools))}"
    )

    # ---- 1. StopAtTools: finalize_answer ends the loop ----
    console.print(Rule("[bold]StopAtTools - loop ends on finalize_answer[/]"))
    result = await Runner.run(
        agent,
        "In one sentence, what is an AI agent? Then finalize.",
        context=UserContext(user_id="u1", subscription_tier="free"),
    )
    console.print(Panel(str(result.final_output), title="[bold]final_output (raw tool output)[/]", border_style="green"))
    console.print(f"last item type: [bold]{type(result.new_items[-1]).__name__}[/]  (no assistant message after it)")

    # ---- 2. max_turns=2 -> MaxTurnsExceeded ----
    console.print(Rule("[bold]max_turns=2 - forced to exceed[/]"))
    try:
        await Runner.run(
            agent,
            "Search the web, THEN run deep research on the result, THEN finalize.",
            context=UserContext(user_id="u1", subscription_tier="premium"),
            max_turns=2,
        )
    except MaxTurnsExceeded as e:
        console.print(f"[red]MaxTurnsExceeded[/]: {e}")
        console.print("[dim]turn 1 = search_web, turn 2 = deep_research, turn 3 would be finalize -> stopped[/]")


if __name__ == "__main__":
    console.print(Rule("[bold]hello-agent - Part 13 - advanced tool control[/]"))
    asyncio.run(main())

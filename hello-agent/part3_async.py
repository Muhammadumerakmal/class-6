"""Part 3 - Runner and asyncio.

Part 1/2 used Runner.run_sync, a convenience wrapper that is literally
    asyncio.run(Runner.run(...))
under the hood. Here we open that up:

  * version 1 - one prompt, awaited inside `async def main()`, run via asyncio.run()
  * version 2 - two prompts fired at the SAME agent concurrently with asyncio.gather

An LLM call is network I/O: the program sends an HTTP request and then just
waits. `await` lets the event loop run *other* awaitables during that wait, so
two calls can be in flight at once instead of one-then-the-other.
"""

import asyncio
import os
import time

from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel, Runner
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

agent = Agent(
    name="Assistant",
    instructions="You are a helpful assistant. Answer in one short sentence.",
    model=llm_model,
)


# --------------------------------------------------------------------------
# Version 1: the async version of Part 1, properly
# --------------------------------------------------------------------------
async def main() -> None:
    """One prompt, awaited. This is what run_sync was doing for us."""
    prompt = "Write a haiku about recursion in programming."

    # `await` pauses main() here until the LLM responds, without freezing
    # the whole program (the event loop is free to run other tasks).
    result = await Runner.run(agent, prompt)

    console.print(Panel(result.final_output, title="[bold]single run[/]", border_style="green"))


# --------------------------------------------------------------------------
# Version 2: two prompts at the same agent, concurrently
# --------------------------------------------------------------------------
async def concurrent() -> None:
    prompts = [
        "What is Python? Answer in one sentence.",
        "What is an AI agent? Answer in one sentence.",
    ]

    # --- sequential baseline: await one, THEN await the next ---
    t0 = time.perf_counter()
    seq_results = []
    for p in prompts:
        seq_results.append(await Runner.run(agent, p))
    seq_time = time.perf_counter() - t0

    # --- concurrent: both requests leave together, we await the pair ---
    t0 = time.perf_counter()
    con_results = await asyncio.gather(
        Runner.run(agent, prompts[0]),
        Runner.run(agent, prompts[1]),
    )
    con_time = time.perf_counter() - t0

    for p, r in zip(prompts, con_results):
        console.print(Panel(r.final_output, title=f"[bold]{p}[/]", border_style="cyan"))

    console.print(
        Panel(
            f"sequential (await one, then the next) : [yellow]{seq_time:.2f}s[/]\n"
            f"concurrent (asyncio.gather)           : [green]{con_time:.2f}s[/]\n"
            f"speed-up                              : [bold]{seq_time / con_time:.1f}x[/]",
            title="[bold]timing[/]",
            border_style="magenta",
        )
    )


if __name__ == "__main__":
    console.print(Rule("[bold]hello-agent - Part 3 - version 1: async single run[/]"))
    asyncio.run(main())

    console.print(Rule("[bold]hello-agent - Part 3 - version 2: concurrent runs[/]"))
    asyncio.run(concurrent())

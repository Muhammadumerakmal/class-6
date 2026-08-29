"""Part 1 - OpenAI Key Integration (the SDK's default provider).

The simplest possible agent: no client wiring, no model= override. The SDK
picks up OPENAI_API_KEY from the environment and uses its built-in default
OpenAI model.
"""

from agents import Agent, Runner
from dotenv import load_dotenv, find_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule

# Loads .env so OPENAI_API_KEY is available as an environment variable.
# find_dotenv() walks up from this file until it finds a .env, so it works
# no matter which directory you run the script from.
load_dotenv(find_dotenv())

console = Console()

# 1. Define WHO the agent is: a name + a system prompt (instructions).
#    No model= is passed, so the Agent uses the SDK's built-in default OpenAI model.
agent = Agent(
    name="Assistant",
    instructions="You are a helpful assistant",
)

PROMPT = "Write a haiku about recursion in programming."


def main() -> None:
    console.print(Rule("[bold cyan]hello-agent - Part 1[/]"))
    console.print(Panel(PROMPT, title="[bold]Prompt[/]", border_style="cyan"))

    # 2. Actually send the prompt to the LLM and wait for the result.
    #    run_sync blocks until the whole run is finished.
    with console.status("[bold green]Thinking...[/]", spinner="dots"):
        result = Runner.run_sync(agent, PROMPT)

    # 3. result.final_output is the agent's final text response.
    console.print(
        Panel(
            result.final_output,
            title=f"[bold]{agent.name}[/]",
            border_style="green",
        )
    )


if __name__ == "__main__":
    main()

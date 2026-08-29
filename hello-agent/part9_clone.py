"""Part 9 - Cloning agents: one base, many variants.

agent.clone(**overrides) is dataclasses.replace under the hood: it builds a new
Agent, copying every field you DON'T name straight across as the SAME object
(a shallow copy), and replacing the ones you DO name.

This file proves, with `is` comparisons, exactly which attributes a clone
shares with its base and which it doesn't - including the shallow-copy trap
where base and clone end up pointing at one shared tools list.

No LLM calls here - it's pure object inspection.
"""

from agents import Agent, ModelSettings, function_tool
from rich.console import Console
from rich.rule import Rule
from rich.table import Table

console = Console()


@function_tool
def get_weather(city: str) -> str:
    """Get the current weather for a given city."""
    return f"The weather in {city} is sunny and 25C."


# Base: temperature 0.7 and one tool.
base = Agent(
    name="BaseAssistant",
    instructions="You are a helpful assistant.",
    model="gpt-4o-mini",  # a plain string, so identity comparisons are meaningful
    tools=[get_weather],
    model_settings=ModelSettings(temperature=0.7),
)

# Two variants. Each overrides name + instructions + model_settings only.
creative = base.clone(
    name="CreativeAssistant",
    instructions="You are a creative writing assistant. Use vivid language.",
    model_settings=ModelSettings(temperature=0.9),
)
precise = base.clone(
    name="PreciseAssistant",
    instructions="You are a precise, factual assistant.",
    model_settings=ModelSettings(temperature=0.1),
)

# A clone that overrides NOTHING - to show what "carried over" means.
plain_clone = base.clone()

# A clone that deliberately passes a FRESH tools list.
independent = base.clone(name="Independent", tools=[*base.tools])


def show(title: str, rows: list[tuple[str, bool, str]]) -> None:
    table = Table(title=title, show_lines=False)
    table.add_column("is-comparison", style="cyan", no_wrap=True)
    table.add_column("result", justify="center")
    table.add_column("why")
    for expr, result, why in rows:
        colour = "green" if result else "red"
        table.add_row(expr, f"[{colour}]{result}[/]", why)
    console.print(table)


console.print(Rule("[bold]hello-agent - Part 9 - clone identity[/]"))

show(
    "temperatures (sanity check - these are separate objects)",
    [
        (f"base.model_settings.temperature == {base.model_settings.temperature}", True, ""),
        (f"creative.model_settings.temperature == {creative.model_settings.temperature}", True, ""),
        (f"precise.model_settings.temperature == {precise.model_settings.temperature}", True, ""),
    ],
)

show(
    "NOT shared - the clone is its own object / has overridden fields",
    [
        ("base is creative", base is creative, "clone() builds a brand-new Agent"),
        (
            "base.model_settings is creative.model_settings",
            base.model_settings is creative.model_settings,
            "creative passed its own ModelSettings -> replaced, not merged",
        ),
        (
            "base.instructions is creative.instructions",
            base.instructions is creative.instructions,
            "creative passed a different instructions string",
        ),
        (
            "base.tools is independent.tools",
            base.tools is independent.tools,
            "independent passed tools=[*base.tools] -> a fresh list",
        ),
    ],
)

show(
    "SHARED - fields the clone did NOT override point at the SAME object",
    [
        ("base.model is creative.model", base.model is creative.model, "not overridden -> carried across"),
        (
            "base.tools is creative.tools",
            base.tools is creative.tools,
            "THE TRAP: tools not overridden -> base and clone share ONE list",
        ),
        (
            "base.tools is plain_clone.tools",
            base.tools is plain_clone.tools,
            "plain_clone overrode nothing -> everything shared",
        ),
        (
            "base.model_settings is plain_clone.model_settings",
            base.model_settings is plain_clone.model_settings,
            "not overridden -> same ModelSettings object",
        ),
        (
            "base.tools[0] is creative.tools[0]",
            base.tools[0] is creative.tools[0],
            "the tool object itself is shared either way",
        ),
    ],
)

# --- the shallow-copy trap, demonstrated by mutation ---
console.print(Rule("[bold]mutating base.tools after cloning[/]"))


@function_tool
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


before = (len(base.tools), len(creative.tools), len(independent.tools))
base.tools.append(add)  # append through the ORIGINAL list
after = (len(base.tools), len(creative.tools), len(independent.tools))

console.print(f"tool counts (base, creative, independent) before: {before}")
console.print(f"tool counts (base, creative, independent) after base.tools.append(add): {after}")
console.print(
    "[yellow]creative grew too[/] (shared list); "
    "[green]independent didn't[/] (its own list). "
    "Rule: pass tools=[*base.tools, extra] whenever you want independence."
)

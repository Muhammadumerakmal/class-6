# Agents SDK in Plain Words

All fourteen core ideas of the OpenAI Agents SDK, each explained like you are five,
then the real details underneath. Read them in order — each builds on the last.

---

## 00 — Setup

**In plain words:** Get your desk ready *before* starting the homework.

- `uv` is a fast tool that installs Python and your packages: `openai-agents` and `python-dotenv`.
- A `.env` file holds your secret API keys, like house keys. It never goes into git.
- You fill in `OPENAI_API_KEY` and `GEMINI_API_KEY` as you go.

---

## 01 — OpenAI key: the default brain

**In plain words:** An **Agent** is a character you describe. A **Runner** is the "press play" button.

- `Agent(name, instructions)` — who the agent is (a name plus a system prompt).
- `Runner.run_sync(agent, "...")` — sends the prompt to the AI and waits.
- `result.final_output` — the text it said back.
- OpenAI is the default provider. No client wiring needed — the SDK finds your key by itself.

---

## 02 — Gemini key: a different brain

**In plain words:** Swap the brain without changing any of your agent code.

- It works because Gemini speaks the **same API language** as OpenAI, just at a different web address.
- Point an `AsyncOpenAI` client at Gemini's `base_url` with your Gemini key.
- Wrap it in `OpenAIChatCompletionsModel(model="gemini-2.5-flash", openai_client=...)`.
- Hand that to `Agent(model=...)`. `Agent`, `Runner`, `.final_output` are all identical — the provider is a swappable part.

---

## 03 — Runner and asyncio

**In plain words:** Every AI call is your program standing still, waiting for the internet. `asyncio` lets it do other things meanwhile.

- `Runner.run_sync(...)` — quick scripts and notebooks; it starts the loop and blocks for you.
- `Runner.run(...)` — inside a real `async def` app (a server, or many agents at once).
- `Runner.run_streamed(...)` — show words as they arrive instead of waiting for the whole answer.
- `asyncio.gather(...)` fires several prompts at the same time; `run_sync` is just `asyncio.run(Runner.run(...))`.

---

## 04 — Model configuration: three levels

**In plain words:** Three places to choose which brain runs an agent.

- **Agent level** — `Agent(model=...)`. Each agent picks its own. This course always uses this one.
- **Run level** — `RunConfig(model=...)` for one `Runner.run` call. Good for A/B testing a model.
- **Global level** — `set_default_openai_client(...)`. Every agent made afterward uses it.

> **Precedence** — most specific wins: **Agent > Run > Global.**

---

## 05 — Basic tool use with `@function_tool`

**In plain words:** A tool gives the talking agent **hands** — it can now call a Python function and use the result.

- The decorator reads your function: name → tool name, docstring → when to use it, type hints → parameter shape.
- The loop: AI says "call `get_weather(city="Karachi")`" → SDK runs your real function → sends the return value back → AI writes the final answer.
- `run_sync` only returns once that whole loop is done. The agent decides which tools to call, and can chain several in one turn.

---

## 06 — Model settings: the behaviour knobs

**In plain words:** Part 4 picked *which* brain. `ModelSettings` tunes *how it acts*.

- `temperature` — creativity dial. Low = focused and repeatable (maths, facts); high = varied (brainstorming).
- `tool_choice` — `"auto"` (model decides), `"required"` (must call a tool first), `"none"` (sees the tool but may not call it).
- `max_tokens` — a hard length ceiling.

> **Gotcha** — `max_tokens` chops the answer off mid-sentence; it does not ask the model to be brief. For brevity, say "answer in two sentences" in the instructions.

---

## 07 — Local context: data tools see, the AI doesn't

**In plain words:** A secret note you slip to your tools that the AI never reads.

- Make a plain object (a `@dataclass`), pass it as `Runner.run(..., context=user_info)`.
- Every tool receives it as its first parameter via `RunContextWrapper`; read `wrapper.context.name`.
- It is stripped from the schema, so the model calls the tool with no arguments and can't see or invent it.

> **Two rules** — every tool in one run shares the same context type (hence `Agent[UserInfo]`). If you want the AI to *know* something, put it in `instructions` or the input, not context.

---

## 08 — Dynamic instructions: a prompt that changes

**In plain words:** Instead of a fixed script, a function that writes the system prompt fresh at the start of every turn.

- It must take **exactly two** parameters: `(context_wrapper, agent)`. One or three → `TypeError`.
- It can be `async`, and it can be a **callable class** to keep state between runs (e.g. count turns and get terser).
- The context carries `.context`, `.usage`, `.turn_input` — but **no** message history. Count conversation length yourself.

---

## 09 — Cloning agents: one base, many variants

**In plain words:** Photocopy an agent you like and change just a couple of fields.

- `agent.clone(name=..., instructions=...)` — anything you don't pass is carried over from the base.
- This is how you build a router, a reasoner and a summariser from one definition.

> **Shallow-copy trap** — a list you don't override is *shared*; appending to the base's `tools` also grows the clone's. Pass a fresh list: `tools=[*base.tools, extra]`. And `ModelSettings` is replaced *whole*, not merged — use `dataclasses.replace` to keep the other fields.

---

## 10 — Tracing: seeing what the agent did

**In plain words:** A flight recorder for a run. It is **on by default**.

- A **trace** is one whole workflow (prompt → final output); a **span** is one step inside it (an LLM call, a tool call, one agent's turn).
- With Gemini you still need an OpenAI key just to *upload* traces: `set_tracing_export_api_key(...)`. Inference never touches OpenAI.
- Wrap several runs in `with trace("name"):` to group them into one story. Disable with `set_tracing_disabled(True)`.

---

## 11 — Agents as tools: consulting a specialist

**In plain words:** You ask a specialist for input, then answer the user **in your own voice**. You keep the mic.

- `specialist.as_tool(tool_name=..., tool_description=...)` wraps an agent so another agent can call it.
- The generated tool takes a single string `input` that the orchestrator writes itself.
- Each specialist keeps its own model and settings — a cheap model can translate while a strong one orchestrates.

---

## 12 — Handoffs: transferring the conversation

**In plain words:** You pass the mic. The specialist takes over and talks to the user directly.

- List them in `handoffs=[study_coach, handoff(fitness_coach)]`. The SDK turns each into a `transfer_to_<name>` tool.
- `result.last_agent` tells you who actually answered — that's how you prove routing worked.
- Continue with the specialist: `result.to_input_list() + [new message]`, then `Runner.run(result.last_agent, ...)`.

> **Gotcha** — the handoff tool name comes from the agent's name. Rename the agent and you silently rename its tool, breaking any instructions that referenced the old name.

---

## 13 — Advanced tool control: stop, gate, fail well

**In plain words:** The settings that separate a demo from something other people can safely run.

- `tool_use_behavior` — default loops the tool result back to the AI; `"stop_on_first_tool"` or `StopAtTools([...])` make the tool's raw output the final answer.
- `max_turns` — caps how many times the loop calls the AI, then raises `MaxTurnsExceeded` instead of burning quota in a circle.
- `@function_tool(is_enabled=...)` — hides a tool per run (this is how you build permission tiers). A hidden tool is never mentioned to the model.
- **Fail well** — a tool that `raise`s kills the run; a tool that *returns* its error string keeps the conversation alive and lets the model recover.

---

## 14 — Practice with Claude Code

**In plain words:** Reading code is not building it.

- Work the per-part prompts in order; read every diff and ask "why did you do it that way?" before moving on.
- Then the debug-it prompts: break things on purpose (wrong `base_url`, renamed tool, missing type hint, missing `context=`) and fix them.
- Then the capstone: build a fresh Gemini CLI agent with two tools of your own and explain every line without asking "why."

---

## The whole thing in one breath

An **Agent** is a described character; **Runner** runs it; it is **async** because AI calls
are network waits. You pick the **model** at agent, run, or global scope (agent wins).
**`@function_tool`** gives it hands; **`ModelSettings`** tunes behaviour; **local context**
feeds tools private data the AI never sees; **dynamic instructions** rebuild the prompt each
turn; **`clone()`** spins off variants; **tracing** records every step; **`as_tool`** consults
a specialist while you keep the mic; **handoffs** give the specialist the mic; and
**tool-control** settings decide when the loop stops, which tools exist, and what happens
when one fails.

*Type the code yourself — it sticks better.*

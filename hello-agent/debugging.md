# Debugging Log — hello-agent

Learn-by-breaking notes for the OpenAI Agents SDK. Each entry: the break, the
exact error, how it was diagnosed, and the fix.

---

## #1 — Wrong `base_url` on the Gemini client

**File:** `debug1_wrong_base_url.py`

**The break:** `base_url` set to `https://generativelanguage.googleapis.com/v1/openai/`
— should be **`v1beta`**, not `v1`. Gemini's OpenAI-compatibility layer is only
mounted under `v1beta`.

```python
external_client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1/openai/",   # WRONG
)
```

### The exact error

```
openai.NotFoundError: Error code: 404
```

Traceback tail:

```
  File ".../agents/models/openai_chatcompletions.py", line 734, in _fetch_response
    ret = await self._get_client().chat.completions.create(**create_kwargs)
  File ".../openai/_base_client.py", line 1764, in request
    raise self._make_status_error_from_response(err.response) from None
openai.NotFoundError: Error code: 404
```

The 404 body is HTML from Google's front-end, not JSON, so there is no
`- {'error': ...}` detail appended (unlike a bad *model name*, which returns a
JSON 404 with a message).

### How it was diagnosed

1. **Read the exception type, not the text.** The OpenAI client maps HTTP status
   codes to specific exception classes — that mapping *is* the diagnosis:

   | Exception | HTTP | Meaning |
   |---|---|---|
   | `APIConnectionError` / `APITimeoutError` | — | DNS/TLS/socket failed — host wrong or unreachable, request never landed |
   | `AuthenticationError` | 401 | reached the server, but the key is bad / missing / for the wrong provider |
   | `PermissionDeniedError` | 403 | key valid but not allowed to do this |
   | `NotFoundError` | **404** | reached the server, auth accepted, but **the URL path doesn't exist** |
   | `RateLimitError` | 429 | wiring is fine; just over quota |

2. **Locate where it's raised.** Traceback ends in `_base_client.py …
   _make_status_error_from_response` after `chat.completions.create` → a real HTTP
   response came back. Not a connection failure, not an SDK bug.

3. **Reason from 404 specifically.** Host resolved, TLS completed, not rejected for
   auth (401) or quota (429) — the server just has no route for the path we POSTed
   to. The path is `{base_url}/chat/completions`, so `base_url` is the suspect.

4. **Diff against the known-good value** (from `part2_gemini.py` / the guide):

   ```
   broken : https://generativelanguage.googleapis.com/v1/openai/
   correct: https://generativelanguage.googleapis.com/v1beta/openai/
                                                      ^^^^^
   ```

5. **Confirm the boundary.** `.env` loaded, client built, `Agent`/`Runner` ran —
   failure is exactly at the first outbound HTTP call, which pins it to the
   client's URL, not the agent code.

### The fix

```python
external_client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",  # v1beta + trailing slash
)
```

Re-run → `Hello! How can I help you today?`

### Takeaways

- **404 = path problem (`base_url`); 401 = key problem (`api_key`);
  `APIConnectionError` = host problem (typo in the domain).** The exception class
  tells you which knob to turn before reading the body.
- The trailing `/` matters — the client joins `chat/completions` onto `base_url`.
- Not every wrong URL fails loudly: dropping `/openai/` entirely (`.../v1beta/`)
  currently still works because Google tolerates it. `v1` vs `v1beta` is the one
  that 404s cleanly.
- Quick isolation: `curl .../v1beta/openai/models` with your key. JSON back → URL
  is good, look elsewhere.

---

## #2 — Renamed the tool function, left the old name behind

**File:** `debug2_rename_tool.py`

**The break:** function renamed `get_weather` → `fetch_weather`, but the old name
was left in three places: the docstring, `tools=[get_weather]`, and the agent
`instructions`.

### What breaks first — plain Python, at import

```
  File ".../debug2_rename_tool.py", line 39, in <module>
    tools=[get_weather],
           ^^^^^^^^^^^
NameError: name 'get_weather' is not defined. Did you mean: 'fetch_weather'?
```

`tools=[get_weather]` is evaluated when the module loads, before the SDK or the
model is involved at all. `get_weather` is now an undefined name. Nothing
Agents-SDK-specific here — it's the same error as any stale reference.

### What happens after that's fixed — the SDK-level part

Fix only the list (`tools=[fetch_weather]`) and run again, leaving the docstring
**and** the instructions still saying "get_weather":

```
registered tool name: fetch_weather
The weather in Lahore is currently sunny and 25C.
tool actually called: ['fetch_weather']
```

It just works. The model calls `fetch_weather`, not `get_weather` — because the
instructions and docstring are only prose. The binding key is the tool's
**registered name**, and `@function_tool` derives that from `function.__name__`.

### Why the SDK cares about the function name

`@function_tool` builds the tool spec from the function object:

| Source | Becomes |
|---|---|
| `function.__name__` | the tool **name** (unless `name_override=`) |
| docstring | the tool **description** |
| type hints | the parameters **JSON schema** |

That name is what the SDK puts in the schema list sent to the model, and it is
the exact string the model must echo back in its tool call. When a tool-call
response comes in, the SDK matches `call.name` against its registered tools by
that string to decide which Python function to run. So the name is the identity
of the tool on the wire — the docstring and your instructions never enter that
lookup.

Consequences:

- Renaming the function silently renames the tool. Any instruction that told the
  model to "call get_weather" now points at nothing (the model usually recovers
  by reading the schema, but don't rely on it — and a `tool_use_behavior` /
  `StopAtTools` list that named the old string breaks silently).
- To rename the function without changing the tool contract, pin the name:
  `@function_tool(name_override="get_weather")`.
- Keep instructions referring to tools by their real registered name, or better,
  by capability ("use the weather tool") so a rename can't strand them.

### The fix

```python
@function_tool
def fetch_weather(city: str) -> str:
    """Get the current weather for a given city."""   # clean the description too
    return ...

agent = Agent(..., tools=[fetch_weather])             # real object
# instructions: refer to it by role, not the stale name
```

---

## #3 — Removed the type hint from a tool parameter

**File:** `debug3_missing_type_hint.py`

**The break:** `def get_weather(city) -> str:` — `city` has no `: str` annotation.

### Does it still work? Yes.

```
params_json_schema: {'properties': {'city': {'title': 'City'}},
                     'required': ['city'], 'title': 'get_weather_args',
                     'type': 'object', 'additionalProperties': False}
strict_json_schema: True
raw tool output: The weather in Lahore is sunny and 25C (type received: str)
final: The weather in Lahore is currently sunny with a temperature of 25C.
```

No error at decoration time, no error at run time. The agent calls the tool and
answers normally.

### What the SDK does differently without a hint

`@function_tool` generates the parameter JSON schema with Pydantic. A type hint
drives the `type` of that property:

| Signature | schema for `city` |
|---|---|
| `city: str` | `{'type': 'string', 'title': 'City'}` |
| `city`      | `{'title': 'City'}`  ← no `type` key at all |

With no hint the parameter is treated as **`Any`**, so the schema places **no
type constraint** on it. What still holds:

- It stays in `properties` and stays **`required`** — that comes from the
  *absence of a default value*, not from the hint.
- `strict_json_schema` is still `True`; an unconstrained property is allowed, an
  unknown/extra property is not.

What you lose:

- **No validation / no coercion.** With `city: int` the SDK would reject a
  non-integer (or coerce `"5"` -> `5`) before your function runs. With `Any`,
  whatever JSON the model emits is passed straight through. Here the model
  naturally sent a string so `type received: str`, but nothing guarantees that —
  a dict or number would arrive unchanged and blow up inside your function.
- **Weaker signal to the model.** The model picks argument values partly from the
  schema `type`. `"string"` tells it to send `"Lahore"`; nothing tells it that,
  so it's guessing from the parameter name and description alone.

### The fix

Put the hint back:

```python
def get_weather(city: str) -> str:
```

Type hints are one of the three things `@function_tool` reads (name -> tool name,
docstring -> description, hints -> parameter schema). Skipping them doesn't break
the tool, but it removes the guardrail that keeps bad arguments out of your code.

---

## #4 — Dynamic-instructions callable with the wrong arity

**File:** `debug4_dynamic_instructions_arity.py`

**The break:** the `instructions` function takes one parameter (`ctx`) instead of
the required two, `(context, agent)`.

```python
def dynamic_instructions(ctx: RunContextWrapper[UserInfo]) -> str:   # only 1 param
    return f"... {ctx.context.name} ..."
```

### The exact error

```
  File ".../agents/run_internal/run_loop.py", line 2406, in run_single_turn
    system_prompt, prompt_config = await gather_with_cancel(
  File ".../agents/agent.py", line 1052, in get_system_prompt
    raise TypeError(
TypeError: 'instructions' callable must accept exactly 2 arguments (context, agent), but got 1: ['ctx']
```

### Notes

- **Where it fires:** not at import, not when the `Agent` is constructed — at the
  **start of the first turn**, in `Agent.get_system_prompt`, when the SDK tries
  to resolve the callable into the turn's system prompt string. A string
  `instructions` skips this path entirely.
- The SDK inspects the callable's signature and enforces arity **exactly 2**. One
  or three parameters both raise; the message even lists the names it found
  (`['ctx']`).
- Parameter *names* don't matter — call them `ctx, agent` or `a, b`. Both must be
  present even if you ignore `agent` in the body.
- The callable may be `async def`, and it may be any callable object (a class with
  `__call__(self, ctx, agent)` — `self` doesn't count toward the two).

### The fix

```python
def dynamic_instructions(ctx: RunContextWrapper[UserInfo], agent: Agent) -> str:
    return f"You are {agent.name}, a helpful assistant. The user's name is {ctx.context.name}."
```

Run -> `Hello, Ali! How can I help you today?`

---

## #5 — Two `as_tool` specialists sharing one `tool_name`

**File:** `debug5_duplicate_tool_name.py`

**The break:** both `spanish.as_tool(...)` and `summarizer.as_tool(...)` were
given `tool_name="process_text"`.

### What happens

No exception. The SDK logs a warning, repeatedly, and carries on:

```
Tool name collision detected. Assign unique routed tool names or enable tool data logging for details.
coach.tools names: ['process_text', 'process_text']
```

`coach.tools` keeps **both** entries, both named `process_text`. Routing then
becomes unreliable:

- Across runs the same request sometimes produced the translation, sometimes the
  summary, sometimes no clean output at all.
- Controlled check with two plain `@function_tool`s both named `doit`
  (`tool_choice="required"`): the call always dispatched to **`RAN_TOOL_B`** — the
  *last* registered tool shadows the earlier one in the name -> handler lookup, so
  the first specialist is unreachable.

Either way the behaviour is not something to rely on.

### Why - how the model tells two tools apart

Each tool goes to the model as a JSON object roughly:

```json
{ "type": "function",
  "function": { "name": "process_text",
                "description": "Translate user text to Spanish.",
                "parameters": { ... } } }
```

- **`name`** is the tool's *identifier*. It is the exact string the model must put
  in its tool call, and the key the SDK dispatches on when the call comes back.
- **`description`** (and the parameter schema) is what the model *reads to
  choose* between tools - same role as a docstring.

When two tools share a `name`, the model is handed two entries with the same
identifier. Its tool call can only say `"name": "process_text"` - there is no
field in the protocol for "the second one". So the model literally cannot express
which it wants, and the SDK is left resolving an ambiguous key. Different
descriptions don't help: descriptions inform the *decision*, they are not part of
the *address*.

### The fix

One unique `tool_name` per specialist:

```python
tools=[
    spanish.as_tool(tool_name="translate_to_spanish", tool_description="Translate user text to Spanish."),
    summarizer.as_tool(tool_name="summarize_text",   tool_description="Summarize text in 2 bullets."),
]
```

Run -> no warning, `translate_to_spanish` fires for the translate request and
`summarize_text` for the summary request, every time.

Rule: tool names must be unique within one agent. Make them verbs that name the
capability; put the nuance in the description.

---

## #6 — Renamed a handoff agent, left the old tool name in the router

**File:** `debug6_rename_handoff_agent.py`

**The break:** `Agent(name="Fitness Coach")` renamed to `Agent(name="Running Coach")`,
but the router's instructions still say `call transfer_to_fitness_coach`.

### Where that tool name comes from

You never write it. When an agent appears in another agent's `handoffs=[...]`,
the SDK generates a transfer tool whose name is derived from the target agent's
`name`:

```
transfer_to_ + snake_case(agent.name)
```

So:

```
handoff(Agent(name="Fitness Coach")).tool_name  -> "transfer_to_fitness_coach"
handoff(Agent(name="Running Coach")).tool_name  -> "transfer_to_running_coach"
```

Rename the agent and the generated tool name moves with it. `transfer_to_fitness_coach`
now refers to **no tool at all** - it's gone from the schema the model sees.

### How the routing degrades

Observed here (gemini-3.5-flash-lite, ~6 runs, even with instructions that
*insist* on the literal stale name): the model **self-corrected** every time -
it read the live tool list, saw only `transfer_to_running_coach`, and called
that. Routing survived.

That is luck, not design. The instruction and the tool list disagree, and how
that resolves is up to the model:

- **Capable model:** ignores the stale name, routes by the real schema (what we saw).
- **More literal / weaker / older model:** emits `transfer_to_fitness_coach`
  verbatim. The SDK has no such tool -> `ModelBehaviorError` ("tool ... not
  found"); the turn is wasted, and repeated attempts can trip `MaxTurnsExceeded`.
- **Ambiguous case:** the model gives up routing and answers itself - the router
  keeps the mic, `result.last_agent` stays `Coach Router`, the specialist never runs.
- **Two plausible targets:** it may route to the *wrong* remaining coach.

None of these raise at import or agent construction - the mismatch only shows as
flaky behaviour at run time.

### The fix

Don't put literal tool names in instructions. Route by capability:

```python
instructions="For running/workout/stamina, hand off to the running coach. ..."
```

If you must name the tool (or want it stable across renames), pin it:

```python
handoffs=[handoff(running_coach, tool_name_override="transfer_to_fitness_coach")]
```

Then the agent name and the tool name are decoupled and a rename can't strand
the router.

---

## #7 — Removed `context=user_info` from `Runner.run`

**File:** `debug7_missing_context.py`

**The break:** the Part 7 tool is untouched (it reads `wrapper.context.name`),
but `Runner.run(...)` is called with no `context=`.

### What you see by default

Nothing crashes. `@function_tool` wraps tool exceptions into a polite string and
hands it back to the model, so the run finishes with:

```
I'm sorry, but I encountered an error when trying to fetch your age. Please try again later!
```

The real error is hidden. To surface it, disable the swallow with
`@function_tool(failure_error_function=None)`.

### The exact error (with the swallow disabled)

```
  File ".../debug7_missing_context.py", line 45, in fetch_user_age
    return f"User {wrapper.context.name} is 47 years old"  # <-- this line
                   ^^^^^^^^^^^^^^^^^^^^
AttributeError: 'NoneType' object has no attribute 'name'

The above exception was the direct cause of the following exception:
...
agents.exceptions.UserError: Error running tool fetch_user_age: 'NoneType' object has no attribute 'name'
```

### Which line blew up and why

Line 45: `wrapper.context.name`.

- `wrapper` is fine — the SDK **always** injects a `RunContextWrapper` as the
  tool's first argument.
- `wrapper.context` is **`None`**. When `Runner.run` is called without
  `context=`, the SDK sets the run context to `None`. There is no `UserInfo`
  behind it.
- So the expression evaluates `None.name` -> `AttributeError: 'NoneType' object
  has no attribute 'name'`. It fails at the **first attribute access on
  `.context`**, mid f-string, before anything is returned.
- The SDK catches that `AttributeError` and re-raises it as
  `agents.exceptions.UserError: Error running tool fetch_user_age: ...` (or, with
  the default handler, converts it to the model-facing apology above).

The tool is not wrong — it assumes the context object it was written against is
present. The contract broke at the **call site** (`Runner.run`), but the symptom
appears **inside the tool**, on the line that first touches `wrapper.context`.

Note: `Agent[UserInfo]` is only a type-checker hint. It does **not** enforce at
runtime that a `UserInfo` was actually passed, so a missing `context=` slips
through to this `AttributeError`.

### The fix

```python
result = await Runner.run(
    starting_agent=agent,
    input="What is the age of the user?",
    context=user_info,          # <-- put it back
)
```

Defensive option if context is genuinely optional:
`if wrapper.context is None: return "No user is signed in."`

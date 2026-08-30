# Concepts MCQs — OpenAI Agents SDK Fundamentals + Course Study Buddy Project

Built from:
- `openai-agents-sdk-fundamentals-guide-3.pdf` (Parts 0–14)
- `study-buddy-project-guide-1.pdf` (Milestones 0–11)

**How to use:** Read the question, pick one option, then check the **Answer** line.
Every question also has an **ELI2** line — "explain like I'm 2" — a tiny, everyday-words
version so the idea sticks even if the jargon doesn't.

Correct answers are spread evenly across A/B/C/D — you can't just pick the same letter every time.

---

## Part A — OpenAI Agents SDK Fundamentals

### Part 0 — Setup

**Q1.** What is `uv` in this course?

- A) A fast Python package manager
- B) A code editor
- C) The name of the agent
- D) A cloud hosting service

**Answer:** A — `uv` installs packages and manages the project, faster than plain `pip`.
**ELI2:** `uv` is the toy-fetcher. You say "bring me these toys," and it runs and grabs them fast.

---

**Q2.** What belongs in the `.env` file, and what must you never do with it?

- A) Your source code; never delete it
- B) Test results; never open it
- C) Your API keys; never commit it to git
- D) The agent's instructions; never rename it

**Answer:** C — `.env` holds secret keys like `OPENAI_API_KEY` and `GEMINI_API_KEY`; it stays out of git.
**ELI2:** `.env` is the box with the house keys. You keep it at home. You do not post a photo of it on the internet.

---

**Q3.** Which command adds the two dependencies the first project needs?

- A) `uv init hello-agent`
- B) `pip freeze > requirements.txt`
- C) `uv run main.py`
- D) `uv add openai-agents python-dotenv`

**Answer:** D — `uv add openai-agents python-dotenv` installs the SDK and the `.env` loader.
**ELI2:** You tell the toy-fetcher: "bring the robot kit and the key-reader." That is `uv add`.

---

### Part 1 — OpenAI Key Integration (default provider)

**Q4.** Why does using OpenAI need no custom client wiring?

- A) OpenAI is free
- B) The SDK is built by OpenAI, so OpenAI is the default provider
- C) The SDK caches OpenAI responses
- D) OpenAI does not need a key

**Answer:** B — the SDK ships with OpenAI wiring built in; it finds `OPENAI_API_KEY` automatically.
**ELI2:** The robot was made in the OpenAI factory, so it already knows how to phone home. No extra setup.

---

**Q5.** What does `Agent(name=..., instructions=...)` define?

- A) Who the agent is: a name plus a system prompt
- B) The network connection
- C) The final answer
- D) The event loop

**Answer:** A — `Agent(...)` just describes the agent's identity and its system prompt via `instructions`.
**ELI2:** This is you giving the robot a name tag and a note that says "be a helpful helper."

---

**Q6.** What does `Runner.run_sync(agent, "...")` actually do?

- A) Defines the agent
- B) Prints the docstring
- C) Saves the agent to disk
- D) Sends the prompt to the LLM and waits for the result

**Answer:** D — `Runner` is what actually executes the agent against the model and blocks until done.
**ELI2:** `Agent` is the robot standing still. `Runner.run_sync` is you pushing its "go" button and waiting.

---

**Q7.** What is `result.final_output`?

- A) A list of every tool call
- B) The system prompt
- C) The agent's final text response
- D) The token count

**Answer:** C — it is the finished natural-language answer, after any tool calls are done.
**ELI2:** It is the last thing the robot says out loud when it is finished thinking.

---

**Q8.** If you do not pass `model=` to `Agent(...)`, what happens?

- A) It crashes
- B) It uses the SDK's built-in default OpenAI model
- C) It uses Gemini
- D) It asks you to pick one

**Answer:** B — with no `model=`, the Agent runs on the SDK's default OpenAI model.
**ELI2:** If you do not pick a flavor, the robot picks the plain vanilla one on its own.

---

### Part 2 — Gemini Key Integration (a different provider)

**Q9.** Why can the OpenAI Agents SDK talk to Gemini at all?

- A) Google licensed the SDK
- B) The SDK ships a Google client
- C) You install a plugin
- D) Gemini exposes an OpenAI-compatible Chat Completions API

**Answer:** D — Gemini implements the same API contract at a different URL, so the same client works.
**ELI2:** Gemini's phone speaks the same language as OpenAI's phone. So the robot can call either number the same way.

---

**Q10.** In the Gemini setup, what is the job of `base_url="https://generativelanguage.googleapis.com/v1beta/openai/"`?

- A) It points the OpenAI-compatible client at Gemini's endpoint instead of OpenAI's
- B) It stores your key
- C) It picks the temperature
- D) It disables tracing

**Answer:** A — same client class, different address, so requests go to Google.
**ELI2:** Same phone, but you dialed Grandma's number instead of Grandpa's.

---

**Q11.** What does `OpenAIChatCompletionsModel(model="gemini-2.5-flash", openai_client=external_client)` tell the Agent?

- A) To retry three times
- B) To translate output to English
- C) "Call this client using the Chat Completions format, with this specific model name"
- D) To use `run_sync`

**Answer:** C — it wraps the raw client as a model object the Agent understands.
**ELI2:** It is a sticky note on the phone: "use this number, and ask for the 'gemini-flash' helper."

---

**Q12.** After swapping OpenAI for Gemini, which parts of your code stay identical?

- A) Nothing — you rewrite everything
- B) `Agent`, `Runner`, and `.final_output`
- C) Only the `.env` file
- D) Only the imports

**Answer:** B — the provider is a pluggable model; the rest of the agent code never changes.
**ELI2:** You changed which phone number the robot calls. The robot, the go-button, and the answer box are all the same.

---

### Part 3 — Runner and asyncio

**Q13.** Why is the Agents SDK written with `async`/`await`?

- A) Async makes math faster
- B) It is required by Python 3.13
- C) To save memory
- D) Every LLM call is network I/O — the program waits on the network, not the CPU

**Answer:** D — async lets the program do other work (or run calls concurrently) instead of freezing while waiting.
**ELI2:** While the robot waits for the phone to be answered, async lets it also stir the soup. It does not just stand there.

---

**Q14.** How do `Runner.run(...)` and `Runner.run_sync(...)` differ?

- A) `run` must be awaited inside an `async def`; `run_sync` starts an event loop and blocks for you
- B) `run` is slower
- C) `run_sync` cannot use tools
- D) They are identical

**Answer:** A — `run_sync` is a convenience wrapper; use `run` inside real async apps.
**ELI2:** `run_sync` is training wheels — it does the balancing for you. `run` is the real bike, used where you are already riding.

---

**Q15.** `Runner.run_sync(agent, "...")` is basically shorthand for what?

- A) `print(agent)`
- B) `await agent()`
- C) `asyncio.run(Runner.run(agent, "..."))`
- D) `Runner.run_streamed(agent, "...")`

**Answer:** C — it wraps the async call in its own event loop.
**ELI2:** It quietly builds the little racetrack, runs one lap, then folds the track back up.

---

**Q16.** What does `asyncio.gather(Runner.run(...), Runner.run(...))` let you do?

- A) Sort the results
- B) Send both prompts to the provider at the same time
- C) Cache the first result
- D) Retry on failure

**Answer:** B — both requests are in flight concurrently, which is only possible because `Runner.run` is async.
**ELI2:** Two robots make two phone calls at once instead of taking turns. Faster.

---

**Q17.** When should you use `Runner.run_streamed(...)`?

- A) When you have no API key
- B) When the agent has no tools
- C) Only in notebooks
- D) When you want tokens/events shown as they arrive, instead of waiting for the whole answer

**Answer:** D — streaming surfaces partial output live.
**ELI2:** Instead of waiting for the robot to finish the whole sentence, you hear each word as it comes out.

---

### Part 4 — Model Configuration: Agent, Run, Global

**Q18.** What are the three scopes for choosing which LLM backs an agent?

- A) Agent level, Run level, Global level
- B) Dev, Staging, Prod
- C) Free, Pro, Enterprise
- D) Input, Output, Error

**Answer:** A — you can set the model per agent, per run, or for the whole process.
**ELI2:** You can pick the snack for one kid, for one lunch, or for the whole daycare.

---

**Q19.** What is the precedence when more than one scope sets a model?

- A) Global > Run > Agent
- B) Run > Agent > Global
- C) Agent > Run > Global (most specific wins)
- D) Whichever was set last

**Answer:** C — the most specific setting wins; Agent-level beats Run-level beats Global.
**ELI2:** What Mom tells *you* directly beats the rule for *today* beats the rule for *the whole house*.

---

**Q20.** Which scope does this course always use, and why?

- A) Global — it is simplest
- B) Agent level — so each agent in a multi-agent system can use the model that fits its job
- C) Run — it is safest
- D) None — the default is fine

**Answer:** B — a cheap fast model can route while a stronger model reasons.
**ELI2:** Each helper gets the tool that fits their job. The fast runner gets sneakers; the thinker gets a comfy chair.

---

**Q21.** How do you configure the model at the Run level?

- A) Pass `model=` to `Agent(...)`
- B) Set an environment variable
- C) Call `agent.clone(...)`
- D) Build a `RunConfig(...)` and pass it as `run_config=` to `Runner.run_sync(...)`

**Answer:** D — `RunConfig` overrides apply only to that one `Runner.run` call.
**ELI2:** A note that says "just for this one lunch, give everyone apples." Tomorrow it is back to normal.

---

**Q22.** Which call sets the client for the whole process (Global level)?

- A) `set_default_openai_client(external_client)`
- B) `Agent(model=...)`
- C) `RunConfig(model_provider=...)`
- D) `set_tracing_disabled(True)`

**Answer:** A — every agent created afterward uses this client unless it overrides locally.
**ELI2:** You tape one phone number to the fridge. Everybody uses it unless they were told otherwise.

---

### Part 5 — Basic Tool Use with `@function_tool`

**Q23.** What does the `@function_tool` decorator do to a normal Python function?

- A) Makes it run faster
- B) Hides it from the agent
- C) Turns it into something the LLM can decide to call
- D) Runs it immediately

**Answer:** C — it exposes the function to the model as a callable tool.
**ELI2:** It puts a button on the robot labeled with your function's name. Now the robot can press it.

---

**Q24.** Where does the tool's *description* (what tells the LLM when to use it) come from?

- A) The function name
- B) The function's docstring
- C) The type hints
- D) The `Agent`'s instructions

**Answer:** B — the docstring becomes the description the model reads when choosing.
**ELI2:** The little label under the button that says "press me when you need weather." That label is the docstring.

---

**Q25.** What are the function's *type hints* used for?

- A) Nothing — they are ignored
- B) Choosing the model
- C) Setting the temperature
- D) Auto-generating the JSON schema for the tool's parameters

**Answer:** D — hints like `city: str` tell the SDK what arguments the model must supply, and in what shape.
**ELI2:** The hints are the shape of the holes in the toy. "Round peg here, square peg there." The robot knows what to hand over.

---

**Q26.** When the LLM decides a question needs a tool, what does it send back?

- A) A request like `call get_weather with city="Karachi"` instead of a text answer
- B) A text answer with a guess
- C) An error
- D) The docstring

**Answer:** A — the model responds with a tool call; the SDK then runs your actual Python function.
**ELI2:** Instead of guessing the weather, the robot says "press the weather button for Karachi, please."

---

**Q27.** Who runs the actual Python function when a tool is called?

- A) The LLM, on the provider's servers
- B) You, by hand
- C) The SDK, on your machine, then it sends the return value back to the LLM
- D) Nobody — it is simulated

**Answer:** C — the SDK intercepts the tool call, executes your code, and feeds the result back to the model.
**ELI2:** The robot asks for the button to be pressed. *You* (the SDK) press it and tell the robot what popped out.

---

**Q28.** Can an agent call more than one tool in a single turn?

- A) No, never
- B) Yes — it decides which tools to call and can chain several in one turn
- C) Only if you set `parallel_tool_calls=True`
- D) Only with handoffs

**Answer:** B — the agent picks tools on its own and can call several, combining the results into one answer.
**ELI2:** The robot can press the add button *and* the weather button, then tell you both answers in one breath.

---

**Q29.** What are `WebSearchTool` and `FileSearchTool`?

- A) Your own `@function_tool` functions
- B) Deprecated features
- C) Parts of `RunConfig`
- D) Hosted/built-in OpenAI tools that run on OpenAI's servers, not your machine

**Answer:** D — they are out of scope for the guide; `@function_tool` is the one you use ~90% of the time.
**ELI2:** Those are buttons wired to the OpenAI factory instead of to your house. Handy, but not what you are learning here.

---

### Part 6 — Model Settings: temperature, tool_choice, length

**Q30.** What does `temperature` control?

- A) The creativity dial — low is focused and repeatable, high is varied and surprising
- B) How long the answer is
- C) Which model is used
- D) Whether tracing is on

**Answer:** A — low temperature for maths/facts/instructions, high for brainstorming and stories.
**ELI2:** Low temperature = the robot colors inside the lines. High temperature = the robot goes wild with the crayons.

---

**Q31.** What does `tool_choice` decide?

- A) The order tools run in
- B) How many tools you can register
- C) Whether the model may, must, or must not call a tool
- D) The tool's return type

**Answer:** C — it overrides the model's own judgement about the registered tools.
**ELI2:** A rule for the robot: "you *can* press buttons," or "you *must* press one," or "hands off the buttons."

---

**Q32.** What does `max_tokens` actually do?

- A) Asks the model politely to be concise
- B) Sets a hard ceiling — the answer is cut off at the limit, even mid-sentence
- C) Limits the number of tools
- D) Limits the number of turns

**Answer:** B — for real brevity, say "answer in two sentences" in the instructions; use `max_tokens` as a cost ceiling.
**ELI2:** `max_tokens` is a short piece of paper. When the robot runs out of paper, it just stops writing — even mid-word.

---

**Q33.** With `tool_choice="required"`, what must the model do?

- A) Answer without any tool
- B) Call every tool
- C) Refuse the question
- D) Call a tool before it is allowed to answer

**Answer:** D — useful when guessing is worse than failing (calculations, lookups).
**ELI2:** "You are not allowed to answer until you press a button first."

---

**Q34.** With `tool_choice="none"`, what happens?

- A) The model still sees the tool schemas but is forbidden from calling them, so it answers from its own head
- B) The tools are deleted
- C) The agent crashes
- D) The model calls tools silently

**Answer:** A — you will see it do the arithmetic itself instead of using the calculator tool.
**ELI2:** The buttons are still on the table, but the robot's hands are in its pockets. It has to figure it out alone.

---

**Q35.** What does `parallel_tool_calls` let the agent do?

- A) Use two models at once
- B) Run on two machines
- C) Fire several tools at the same time instead of one at a time
- D) Skip the LLM

**Answer:** C — it is one of the extra `ModelSettings` knobs; leave defaults alone until you have a reason.
**ELI2:** Press three buttons with three fingers at once, instead of one finger, one button, over and over.

---

### Part 7 — Local Context: data your tools see and the LLM doesn't

**Q36.** What is "local context" for?

- A) The conversation history
- B) Data your tools need (user ID, DB handle, logger) that the LLM should not see or invent
- C) The system prompt
- D) The model name

**Answer:** B — real tools need things the model shouldn't be making up; local context passes them in privately.
**ELI2:** A secret note you slip to your helper — "the customer's name is Ali" — that you never say out loud where the robot can hear.

---

**Q37.** How is the context object passed and received?

- A) As a global variable
- B) As part of the prompt string
- C) Through an environment variable
- D) Passed to `Runner.run(..., context=...)`; the SDK wraps it in a `RunContextWrapper` that every tool gets as its first parameter

**Answer:** D — a dataclass is the usual choice for the object.
**ELI2:** You hand the note to the SDK. The SDK tucks a copy into every helper's pocket before they start.

---

**Q38.** Is the context ever sent to the LLM?

- A) No — the wrapper parameter is stripped out of the tool schema, so the model can't see or invent it
- B) Yes, always
- C) Only the first field
- D) Only if you enable tracing

**Answer:** A — `print(tool.params_json_schema)` shows empty `properties` for a context-only tool.
**ELI2:** The robot never hears the secret note. It just knows there is a helper who somehow knows the answer.

---

**Q39.** Why must every tool, hook, and callback in one run use the same context type (`Agent[UserInfo]`)?

- A) For speed
- B) It is only a style rule
- C) Because the SDK hands them all the same wrapper — mismatched types would break that
- D) To reduce tokens

**Answer:** C — one context object per run, shared by everything in it.
**ELI2:** Everyone at the table is passed the *same* note. It has to be a note everyone can read.

---

**Q40.** You want the LLM to actually know a fact. Where does it go?

- A) In the context object
- B) In `instructions` or in the input message — not in the context
- C) In the tool's return type
- D) In `RunConfig`

**Answer:** B — context is for tools only; if the model needs it, say it in the prompt or the system prompt.
**ELI2:** If you want the robot to *know* something, say it out loud. The secret note is for the helpers, not the robot.

---

### Part 8 — Dynamic Instructions: a system prompt that changes

**Q41.** What can you pass as `instructions=` besides a string?

- A) A number
- B) A list of tools
- C) Another agent
- D) A function that runs at the start of each turn and returns the system prompt string

**Answer:** D — the persona can then depend on who is asking, the time, or how far the conversation has gone.
**ELI2:** Instead of one fixed note, you give the robot a note-writing machine that writes a fresh note every turn.

---

**Q42.** How many parameters must the instructions callable accept, and which?

- A) Exactly two — the context wrapper and the agent itself
- B) One — the prompt
- C) Three — context, agent, model
- D) Zero

**Answer:** A — give it one or three and the SDK raises `TypeError: 'instructions' callable must accept exactly 2 arguments (context, agent)`.
**ELI2:** The machine needs exactly two ingredients: the secret note and the robot's name tag. One or three and it jams.

---

**Q43.** Can the instructions callable be `async def`?

- A) No
- B) Only in notebooks
- C) Yes — the SDK awaits it, so you can hit a database before returning the string
- D) Only if the agent has no tools

**Answer:** C — async instructions are allowed and awaited.
**ELI2:** The note-writing machine is allowed to make a phone call first, then write the note.

---

**Q44.** How do you keep state (like a run counter) between calls in dynamic instructions?

- A) Use a global variable
- B) Use a callable *class* with `__call__` — the object holds the state between runs
- C) You cannot
- D) Store it in `RunConfig`

**Answer:** B — a `StatefulInstructions` object can increment `self.count` each call and change the prompt.
**ELI2:** Give the machine a little notepad of its own. It ticks a mark every time it writes a note, and the notes change as the marks add up.

---

**Q45.** Does `RunContextWrapper` carry a list of past messages?

- A) Yes, in `.messages`
- B) Only the last message
- C) Only if streaming
- D) No — it has `.context`, `.usage`, and `.turn_input`, but not conversation history

**Answer:** D — `getattr(ctx, "messages", [])` compiles but silently returns `0` forever; count conversation length yourself.
**ELI2:** The pocket has your secret note and a tally of words used — but *not* a diary of everything said. If you want the diary, keep it yourself.

---

### Part 9 — Cloning Agents: one base, many variants

**Q46.** What does `agent.clone(...)` do?

- A) Copies the agent, overriding only the fields you name; everything else carries over
- B) Runs the agent twice
- C) Deletes the original
- D) Merges two agents

**Answer:** A — it is `dataclasses.replace` underneath.
**ELI2:** Photocopy the robot's setup sheet, then scribble new values on just the lines you want to change.

---

**Q47.** `clone()` makes a *shallow* copy. What is the trap?

- A) The name is not copied
- B) The model is reset to OpenAI
- C) A list you don't override (like `tools`) is shared — base and clone hold the same list object
- D) Instructions are blanked

**Answer:** C — `base.tools.append(add)` also grows `shared_clone.tools`.
**ELI2:** Both robots are pointing at the *same* toy box. Put a toy in one, and both "have" it.

---

**Q48.** How do you give a clone its own independent tools list?

- A) `clone(tools=None)`
- B) Pass a fresh list, e.g. `tools=[*base.tools, extra_tool]`
- C) Call `clone()` twice
- D) You cannot

**Answer:** B — a fresh list breaks the sharing; same applies to `handoffs`, `mcp_servers`, and guardrail lists.
**ELI2:** Give the clone its *own* toy box with copies of the toys inside. Now they don't share.

---

**Q49.** You pass a new `ModelSettings(temperature=0.1)` to `clone()`. What happens to the base's `max_tokens=500`?

- A) It is kept
- B) It is doubled
- C) It raises an error
- D) It is dropped — the whole `ModelSettings` object is swapped, so unstated fields fall back to defaults (`None`)

**Answer:** D — use `replace(base.model_settings, temperature=0.1)` to change one field and keep the rest.
**ELI2:** You handed over a brand-new settings card. Anything you didn't rewrite is now blank, not remembered.

---

### Part 10 — Tracing: seeing what your agent did

**Q50.** What is a *trace* vs. a *span*?

- A) A trace is one complete workflow (prompt → final output); a span is one step inside it (an LLM call, a tool call, one agent's turn)
- B) A trace is an error; a span is a warning
- C) They are the same thing
- D) A span contains many traces

**Answer:** A — one run that calls a tool then answers produces one trace with several spans, drawn as a timeline.
**ELI2:** The trace is the whole trip to the park. Each span is one thing on the trip: walk, swing, slide, walk home.

---

**Q51.** Is tracing on or off by default?

- A) Off
- B) On, but only for OpenAI
- C) On — `set_tracing_disabled(disabled=True)` is what turns it off
- D) Off, unless you call `trace(...)`

**Answer:** C — earlier parts silently disabled it; tracing records every step by default.
**ELI2:** The trip camera is *already recording*. You have to press stop if you don't want the video.

---

**Q52.** You run inference on Gemini but want traces. What is the wrinkle?

- A) Gemini has its own dashboard
- B) The trace dashboard is OpenAI's, so exporting traces needs an OpenAI key even though inference never touches OpenAI
- C) Tracing does not work with Gemini
- D) You must pay extra

**Answer:** B — call `set_tracing_export_api_key(os.getenv("OPENAI_API_KEY", ""))`; the key is only used to upload traces.
**ELI2:** Your robot phones Grandma (Gemini), but the photo album is at Grandpa's house (OpenAI). You still need Grandpa's key to put photos in the album.

---

**Q53.** The `OPENAI_API_KEY` for trace export is missing. What happens?

- A) The program crashes
- B) It retries forever
- C) It switches to Gemini's dashboard
- D) The SDK prints "OPENAI_API_KEY is not set, skipping trace export" and carries on

**Answer:** D — an empty dashboard usually just means that line scrolled past you.
**ELI2:** No album key? The robot shrugs, says "no photos today," and keeps going with its day.

---

**Q54.** How do you make three separate `Runner.run(...)` calls show up as one story on the dashboard?

- A) Wrap them in a `with trace("Joke workflow"):` block
- B) Set `max_turns=1`
- C) Use `run_sync`
- D) Call `set_tracing_disabled(False)`

**Answer:** A — by default each run is its own trace; the `with trace(...)` block groups them as ordered spans.
**ELI2:** Put all three little videos into one folder labeled "Joke workflow" so they play as one movie.

---

### Part 11 — Agents as Tools: one agent calling another

**Q55.** What does `agent.as_tool(...)` do?

- A) Turns a Python function into an agent
- B) Deletes the agent
- C) Wraps a specialist agent so another agent can call it like a tool
- D) Starts a handoff

**Answer:** C — the orchestrator calls the specialist the same way it calls `get_weather`.
**ELI2:** You turn your friend into a button. Press it, and the friend does their trick and hands the result back.

---

**Q56.** With agent-as-tool, who writes the final reply to the user?

- A) The specialist agent
- B) The orchestrator (e.g. the Writing Coach) — it borrows the specialist's answer and replies in its own voice
- C) Both, joined together
- D) The SDK

**Answer:** B — the specialist runs and returns text; the orchestrator writes the final answer around it.
**ELI2:** Your friend whispers the translation to you. *You* are still the one talking to the customer.

---

**Q57.** What parameter does the generated `as_tool` tool take?

- A) The full context object
- B) A list of messages
- C) No parameters
- D) A single string, `input`, which the orchestrator writes itself

**Answer:** D — the orchestrator's instructions decide what string the specialist actually receives.
**ELI2:** The friend-button only takes one sticky note. You write what goes on it.

---

**Q58.** How is agent-as-tool different from a handoff?

- A) Agent-as-tool keeps the first agent in charge (borrows an answer); a handoff passes the whole job on to the specialist
- B) No difference
- C) Agent-as-tool is slower
- D) Handoffs cannot use Gemini

**Answer:** A — use tools for one consistent personality with borrowed skills; use handoffs to genuinely transfer the conversation.
**ELI2:** Tool = your friend helps and you keep talking. Handoff = your friend takes the phone and you walk away.

---

**Q59.** When you need a turn limit or a different run config for a sub-agent, what do you do instead of `as_tool`?

- A) Give up
- B) Use `agent.clone(...)`
- C) Write an ordinary `@function_tool` and call `Runner.run(...)` inside it
- D) Set `tool_choice="required"`

**Answer:** C — e.g. `await Runner.run(proofreader, text, max_turns=3)` inside a `@function_tool`.
**ELI2:** If the friend-button is too simple, build your own button with extra rules wired in.

---

### Part 12 — Handoffs: transferring the conversation

**Q60.** What does listing agents in `handoffs=[...]` do?

- A) Runs them all at once
- B) The SDK turns each into a tool the model can call (e.g. `transfer_to_study_coach`), so routing is just tool selection
- C) Merges their instructions
- D) Disables their tools

**Answer:** B — a "Study Coach" agent becomes a `transfer_to_study_coach` tool.
**ELI2:** Each specialist gets a doorbell. The router just picks which doorbell to ring.

---

**Q61.** What is the generated handoff tool name for an agent named "Fitness Coach"?

- A) `fitness_coach_handoff`
- B) `handoff_1`
- C) `FitnessCoach`
- D) `transfer_to_fitness_coach` (name lowercased, spaces to underscores)

**Answer:** D — rename the agent and the tool name changes with it, quietly invalidating instructions that used the old name.
**ELI2:** The doorbell is labeled with the specialist's name. Change their name, the label changes too.

---

**Q62.** How do you prove a handoff actually happened?

- A) `result.last_agent` — it is the agent that actually answered
- B) Read the tone of the reply
- C) Count the tokens
- D) Check `result.final_output` length

**Answer:** A — for full evidence, find a `HandoffCallItem` (router asked) then a `HandoffOutputItem` (specialist accepted) in `result.new_items`.
**ELI2:** Don't guess by the voice. Check the name badge on whoever handed you the final answer.

---

**Q63.** After a handoff, how does the next turn go straight to the specialist instead of back through the router?

- A) Call the router again
- B) Start a new program
- C) `Runner.run(result.last_agent, result.to_input_list() + [new user message])`
- D) Set `tool_choice="none"`

**Answer:** C — `to_input_list()` hands you the whole conversation so far; pair it with `result.last_agent`.
**ELI2:** Give the whole story-so-far to the specialist and keep talking to *them*, not to the front desk.

---

**Q64.** What does `handoff(agent, ...)` let you customise?

- A) The model's temperature
- B) `tool_name_override`, `tool_description_override`, `on_handoff` callback, `input_type`, `input_filter`
- C) The `.env` file
- D) Nothing

**Answer:** B — start with bare agents; reach for these only when routing misbehaves.
**ELI2:** Extra dials on the doorbell: rename it, add a "ding" sound when pressed, or trim what history the specialist gets.

---

### Part 13 — Advanced Tool Control: stopping, gating, failing well

**Q65.** What is the default `tool_use_behavior`?

- A) `stop_on_first_tool`
- B) `StopAtTools`
- C) `required`
- D) `run_llm_again` — the tool's output goes back to the LLM, which decides what to do next

**Answer:** D — the model sees the tool result and keeps going.
**ELI2:** After the robot presses a button, it reads what popped out and keeps thinking. That is the normal way.

---

**Q66.** What does `tool_use_behavior=StopAtTools(stop_at_tool_names=["get_travel_plan"])` do?

- A) Ends the workflow when that tool runs — its raw string becomes `final_output`, and the model never sees it
- B) Disables that tool
- C) Forces that tool to run first
- D) Retries that tool

**Answer:** A — great when the tool already returns exactly what the user should get; a trap when it doesn't.
**ELI2:** "The moment you press *this* button, stop and hand me whatever pops out — no polishing."

---

**Q67.** What does `max_turns` cap, and what happens when it is hit?

- A) Number of tools; nothing happens
- B) Number of characters in the answer; it truncates
- C) Number of times the loop may call the LLM; the SDK raises `MaxTurnsExceeded`
- D) Number of agents; it stops cloning

**Answer:** C — it stops the agent from burning your quota in a circle. Catch it with `try/except MaxTurnsExceeded`.
**ELI2:** "You get 3 turns. On turn 4, the whistle blows and everyone stops." No running in circles forever.

---

**Q68.** A tool call plus the model reading that result counts as how many turns?

- A) One
- B) Two
- C) Zero
- D) Three

**Answer:** B — so `max_turns=1` stops before the agent can ever use a tool.
**ELI2:** Pressing the button is one step. The robot reading the result is a second step. Two steps.

---

**Q69.** What does `@function_tool(is_enabled=...)` control?

- A) Whether the tool's result is cached
- B) The tool's temperature
- C) The tool's return type
- D) Whether the tool is offered to the model at all — pass `False`, or a function to decide per run (this is how you build permissions)

**Answer:** D — a disabled tool is never mentioned to the model, so it can't ask for it or apologise for it.
**ELI2:** For some kids, the cookie button is just *not on the table*. They can't ask for a cookie they can't see.

---

**Q70.** What is the difference between a tool that *raises* and a tool that *returns* its error string?

- A) A tool that raises kills the run; a tool that returns its error keeps the conversation alive and gives the model something to work with
- B) No difference
- C) Raising is faster
- D) Returning an error disables the tool

**Answer:** A — e.g. `return "Error: cannot divide by zero. Ask the user for a different number."` lets the model recover. For heavier needs, `@function_tool(failure_error_function=...)` intercepts exceptions centrally.
**ELI2:** Button breaks and screams = whole game over. Button breaks and says "oops, try a different number" = robot asks a better question and the game goes on.

---

### Part 14 — Practice with Claude Code

**Q71.** What is the course's recommended way to learn this material?

- A) Copy-paste every snippet blindly
- B) Only read, never run
- C) Prompt Claude Code milestone by milestone, then read the diff and ask "why did you do it that way?" before moving on
- D) Memorise the recap table

**Answer:** C — a milestone that "works" but you can't explain is one you have to redo.
**ELI2:** Don't just eat the cake someone made. Watch them bake it and ask why they added each thing.

---

## Part B — Course Study Buddy Project

### Overview

**Q72.** What is the Course Study Buddy meant to do by the end?

- A) Summarise PDFs
- B) Quiz you on the course, remember which topics you keep getting wrong, and get harder as you improve
- C) Translate notes to Spanish
- D) Grade other students

**Answer:** B — it also traces runs, hands struggling students to a remedial tutor, and gates exam mode.
**ELI2:** A study buddy that keeps asking you questions, notices what you flub, and cranks up the difficulty as you get good.

---

**Q73.** What must already be working before Milestone 0?

- A) A deployed web server
- B) A database
- C) An OpenAI Pro subscription
- D) The fundamentals project: a `uv` project, a `.env` with `GEMINI_API_KEY`, and an agent that answers on `gemini-2.5-flash`

**Answer:** D — every milestone assumes the `llm_model` wiring from Part 2 is in place.
**ELI2:** Before you build the fancy treehouse, the plain ladder and platform have to already hold your weight.

---

### Milestone 0 — Scaffold and smoke test

**Q74.** Why does Milestone 0 insist the run goes through `Runner.run`, not `run_sync`?

- A) You will need `async` later in the project
- B) `run_sync` is deprecated
- C) `run_sync` cannot use Gemini
- D) It is faster

**Answer:** A — building async from the start avoids a rewrite later.
**ELI2:** Use the real bike now, not the training wheels, because later trails need the real bike.

---

**Q75.** A 404 from the model in Milestone 0 almost always means what?

- A) Wrong API key
- B) The model name is wrong
- C) The `base_url` lost its trailing `/v1beta/openai/`
- D) You are offline

**Answer:** C — the Gemini OpenAI-compatible endpoint path must be complete.
**ELI2:** You dialed the phone number but forgot the last few digits. Nobody picks up.

---

### Milestone 1 — Notes the agent can read

**Q76.** What must each entry in `topics.json` contain?

- A) Just an id and a title
- B) `id`, `title`, a three-sentence summary, and two key facts a student must know
- C) A full lecture transcript
- D) A difficulty score

**Answer:** B — the notes are data the agent reads through tools, not a chatbot's memory.
**ELI2:** Each flashcard needs: a number, a name, three sentences about it, and two must-know facts.

---

**Q77.** Which two `@function_tool` functions does Milestone 1 add?

- A) `start()` and `stop()`
- B) `quiz()` and `grade()`
- C) `save()` and `load()`
- D) `list_topics()` returning ids and titles, and `get_notes(topic_id)` returning that entry's summary and facts

**Answer:** D — then you prove they work by asking "what topics can you quiz me on?"
**ELI2:** One button lists all the flashcards. Another button reads out one flashcard you name.

---

**Q78.** If the agent invents topics that aren't in your file, what is the likely cause?

- A) The tool descriptions are too vague — the model didn't realise it was supposed to look anything up
- B) The model is broken
- C) `topics.json` is too big
- D) You need a stronger model

**Answer:** A — docstrings must read like instructions to the model.
**ELI2:** If the robot makes up flashcards, its button labels didn't clearly say "check the real flashcards first."

---

### Milestone 2 — A student profile the LLM never sees

**Q79.** What fields does the `StudentProfile` dataclass hold?

- A) Only `name` and `score`
- B) `email` and `password`
- C) `name`, `level` ("beginner"/"intermediate"), `weak_topics` (list of ids), and `answered` (dict of topic_id → correct/total counts)
- D) `model` and `temperature`

**Answer:** C — it is passed via `context=` and never appears in the prompt.
**ELI2:** A private card about the student: their name, how advanced they are, which topics they flub, and a scoreboard per topic.

---

**Q80.** After `print`ing `record_answer`'s `params_json_schema`, which parameters can the model see?

- A) `topic_id`, `was_correct`, and the wrapper
- B) `topic_id` and `was_correct` — not the `RunContextWrapper`
- C) Only the wrapper
- D) None

**Answer:** B — the wrapper is stripped; the model supplies only the real arguments.
**ELI2:** The robot can see "which topic" and "right or wrong?" It cannot see the private student card the tool reads.

---

**Q81.** `AttributeError: 'NoneType' object has no attribute 'name'` means what?

- A) The profile class has a typo
- B) Gemini is down
- C) The tool has no docstring
- D) You forgot `context=profile` on that particular `Runner.run` call

**Answer:** D — with no context passed, `wrapper.context` is `None`.
**ELI2:** The tool reached into its pocket for the student card and found the pocket empty — you never put the card in.

---

### Milestone 3 — Difficulty that moves

**Q82.** What replaces the tutor's fixed `instructions` string in Milestone 3?

- A) A function `(ctx, agent)` that returns different instructions from `ctx.context` — naming the student, pushing weak topics, and demanding harder questions once topic accuracy passes 70%
- B) A longer string
- C) A second agent
- D) A JSON file

**Answer:** A — three fake profiles should produce three visibly different prompts.
**ELI2:** Instead of one fixed pep talk, a machine writes a new pep talk each turn based on how the student is doing.

---

**Q83.** Where is difficulty decided?

- A) By asking the model to "be adaptive"
- B) By the temperature setting
- C) In Python — you compute it from the profile before the model call
- D) By `max_turns`

**Answer:** C — the logic lives in your code, not in a vague instruction.
**ELI2:** *You* do the math on "are they ready for harder questions?" — you don't just ask the robot to wing it.

---

**Q84.** If every fake profile yields the same prompt, what went wrong?

- A) The model is cached
- B) You are reading a field that doesn't exist — print `ctx.context` and look
- C) The temperature is too low
- D) You need three agents

**Answer:** B — a missing attribute read silently gives nothing useful.
**ELI2:** The pep-talk machine is reading a blank line on the card, so every pep talk comes out the same.

---

### Milestone 4 — Two specialists under one tutor

**Q85.** What are the two specialist agents in Milestone 4?

- A) A router and a logger
- B) A translator and a summariser
- C) Two identical tutors
- D) A `question_writer` that outputs exactly one question and nothing else, and a `grader` that returns a verdict plus one sentence of feedback

**Answer:** D — both are wrapped with `as_tool` and given to the tutor.
**ELI2:** One helper writes the quiz question. Another helper marks your answer. Different jobs, different helpers.

---

**Q86.** In Milestone 4, who keeps the conversation and in what order does the tutor act?

- A) The tutor keeps the conversation: call the writer → show the question → take the answer → call the grader → call `record_answer`
- B) The grader; it just grades
- C) The question_writer runs everything
- D) The user drives each step manually

**Answer:** A — the final text you see comes from the tutor, in one consistent voice.
**ELI2:** The tutor is the host. It asks the question-writer for a question, reads it to you, hears your answer, asks the grader to mark it, then writes it on the scoreboard.

---

**Q87.** What does the grader get to see?

- A) The full student profile
- B) The entire conversation history
- C) Only the question, the student's answer, and the key facts
- D) The tutor's instructions

**Answer:** C — the grader never sees your profile.
**ELI2:** The marker only gets the question, your answer, and the answer key. It does not get your report card.

---

**Q88.** If the tutor answers its own quiz question, what is the fix (first)?

- A) Add more tools
- B) Tighten the tutor's instructions about who does what, before reaching for code
- C) Lower the temperature
- D) Switch models

**Answer:** B — the roles aren't strict enough in the prompt.
**ELI2:** The host is blurting out the answer. Remind the host: "your job is to ask and score, not to answer."

---

### Milestone 5 — Settings that match the job

**Q89.** What settings does Milestone 5 give each of the three roles?

- A) All temperature 0.5
- B) All `tool_choice="required"`
- C) All `max_tokens=100`
- D) `question_writer` temperature 0.9 (varied questions), `grader` temperature 0.1 with a `max_tokens` ceiling (short, repeatable verdicts), and `tool_choice="required"` on the tutor for the turn it must record an answer

**Answer:** D — same model, three jobs, three settings.
**ELI2:** The question-writer gets wild crayons so questions vary. The marker gets careful crayons so scores don't wobble. The scoreboard step is forced to actually happen.

---

**Q90.** Why is `tool_choice="required"` right for the record-answer turn but wrong elsewhere?

- A) That turn *must* call `record_answer`; forcing a tool call everywhere else would stop the tutor from just talking when it should
- B) It is never right
- C) It makes the model faster
- D) It saves tokens

**Answer:** A — force a tool only when skipping it would be a bug.
**ELI2:** "You are not allowed to move on until you write the score down." But you would not force the host to press a button during normal chit-chat.

---

**Q91.** Graded verdicts still wobble even at temperature 0.1. What is likely happening?

- A) The model is broken
- B) You need temperature 0.0
- C) `max_tokens` is truncating the verdict rather than shortening it — ask for brevity in the instructions instead
- D) The grader needs the profile

**Answer:** C — `max_tokens` is a hard cutoff, not a "be concise" request.
**ELI2:** The marker keeps getting cut off mid-sentence because the paper is too short. Tell it to *be brief*, don't just give it less paper.

---

### Milestone 6 — Two tutors, one definition

**Q92.** What does Milestone 6 ask you to prove about clones?

- A) That clones are faster
- B) With `is`-comparisons: which attributes a gentle clone and a strict clone share with the base and which they don't — and what happens to both clones when you append a tool to the base's `tools` list
- C) That clones use a different model
- D) That `clone()` is deprecated

**Answer:** B — the shared-list surprise (appending to the base grows both clones) is the lesson.
**ELI2:** Make a gentle robot and a strict robot from one setup sheet, then show that they are all still sharing one toy box.

---

**Q93.** The guide says "nothing breaks here" for Milestone 6. Why is that the danger?

- A) The milestone is optional
- B) The clones are identical
- C) Gemini ignores clones
- D) The shared `tools` list is a silent bug you only notice weeks later

**Answer:** D — no error now, real confusion in "week three."
**ELI2:** No alarm goes off. That is exactly why the shared-toy-box bug bites you much later.

---

### Milestone 7 — Watch the whole run

**Q94.** How does Milestone 7 want one quiz cycle to appear on the trace dashboard?

- A) As one trace — wrap "pick topic, ask, grade, record" in a single `with trace("Study session")` block
- B) As four separate traces
- C) As zero traces (tracing stays off)
- D) As one span

**Answer:** A — one quiz cycle is one trace, not four.
**ELI2:** Put the whole "ask, mark, score" trip into one video folder, not four loose clips.

---

**Q95.** What is Milestone 7 asking you to *find* in the trace?

- A) The cheapest model
- B) The total token count only
- C) Which step took longest and at least one model call you could have avoided (there is always one)
- D) A crash

**Answer:** C — reading the timeline reveals wasted calls.
**ELI2:** Watch the trip video and spot the part where the robot walked somewhere for no reason.

---

**Q96.** An empty traces dashboard in Milestone 7 usually means what?

- A) Tracing is broken
- B) "OPENAI_API_KEY is not set, skipping trace export" scrolled past in your console
- C) Gemini blocked it
- D) You need to wait an hour

**Answer:** B — the export key is missing; the SDK warned once and moved on.
**ELI2:** No photos in the album because you never gave it the album key — and the tiny "no key!" note flew by unnoticed.

---

### Milestone 8 — Ship it

**Q97.** What does Milestone 8 turn `main.py` into?

- A) A web API
- B) A Jupyter notebook
- C) A single hardcoded question
- D) A CLI loop: pick a topic (or let the tutor pick from your weak topics), answer in the terminal, see the verdict, and quit with a per-topic accuracy summary — with the `StudentProfile` persisted to a JSON file between sessions

**Answer:** D — plus a README with setup steps, one real example run, and a "what it does badly" section.
**ELI2:** Make it a real little program you can run over and over, and it remembers your scores after you close it.

---

**Q98.** Which README section does the guide say "is the one people read"?

- A) Setup steps
- B) The honest, specific "what the agent does badly" section
- C) The example run
- D) The license

**Answer:** B — an honest limitations section is the mark of someone who actually used the thing.
**ELI2:** The part where you admit "it's bad at X" is the part grown-ups actually trust.

---

### Milestone 9 — Hand the struggling student over

**Q99.** What does the Remedial Tutor agent do?

- A) Quizzes harder
- B) Grades past answers
- C) Explains a topic from first principles with a worked example and no quizzing
- D) Picks the next topic

**Answer:** C — quizzing someone who keeps failing is just repeating the failure.
**ELI2:** When you keep getting it wrong, this helper stops the quiz and actually *teaches* you the thing, slowly, with an example.

---

**Q100.** When should the main tutor hand off to the Remedial Tutor?

- A) When the profile shows two or more wrong answers on the current topic
- B) After every wrong answer
- C) When the user asks
- D) After 10 questions

**Answer:** A — state the threshold as a number on its own line so the model actually follows it.
**ELI2:** Miss the same topic twice, and the tutor passes you to the teaching-helper.

---

**Q101.** What is the *proof* that the handoff fired in Milestone 9?

- A) The reply sounds gentler
- B) The trace is shorter
- C) The token count drops
- D) `result.last_agent.name` changes — and you can see the `HandoffCallItem` and `HandoffOutputItem` in `result.new_items`

**Answer:** D — tone is not proof; the agent name is.
**ELI2:** Don't judge by the voice. Check whose name badge is on the final answer.

---

**Q102.** If the handoff never fires, what is the usual cause?

- A) Gemini does not support handoffs
- B) The routing rule is buried in a long instruction block — move it to its own line and state the threshold as a number
- C) You need `tool_choice="required"`
- D) The Remedial Tutor has no tools

**Answer:** B — a rule the model can't find is a rule it won't follow.
**ELI2:** The "pass them over after 2 misses" rule is hidden in a wall of text. Pull it out and make it a clear, short line.

---

### Milestone 10 — Continue the lesson, then come back

**Q103.** After a handoff, how do the next two turns keep the remedial tutor's context?

- A) Re-send the original input
- B) Start a new `Runner`
- C) Continue with `result.last_agent` using `result.to_input_list()` so it keeps the conversation instead of restarting
- D) Clone the tutor

**Answer:** C — `to_input_list()` carries the whole conversation so far.
**ELI2:** Hand the teaching-helper the *whole story so far*, so it picks up mid-sentence instead of starting over.

---

**Q104.** What should the turn-ownership sequence read across the four turns?

- A) tutor, tutor, tutor, tutor
- B) tutor, remedial, remedial, tutor
- C) remedial, remedial, tutor, tutor
- D) tutor, remedial, tutor, remedial

**Answer:** B — tutor hands off, remedial teaches for two turns, then control returns to the tutor for a fresh quiz on the same topic.
**ELI2:** Host → teacher → teacher → host. The teacher gets two turns, then the host takes back the mic.

---

**Q105.** If the remedial tutor "starts over" each turn, what did you do wrong?

- A) Used the wrong model
- B) Forgot `context=`
- C) Set `max_turns` too low
- D) Passed the original input instead of `to_input_list()`

**Answer:** D — without the conversation list, the specialist has no memory of what it just explained.
**ELI2:** You keep handing the teacher a blank page, so they re-introduce themselves every single time.

---

### Milestone 11 — Gate exam mode, cap the loop

**Q106.** How is the `start_exam_mode` tool gated?

- A) With `is_enabled` so it is only offered when the profile's `level` is `"intermediate"`
- B) With `tool_choice="none"`
- C) With `max_turns=1`
- D) With a password

**Answer:** A — as a beginner, the model never mentions exam mode; it is *absent*, not refused.
**ELI2:** The "exam mode" button only appears on the table for advanced students. Beginners never see it, so they never ask.

---

**Q107.** What does the `finish_session` tool do, and via what mechanism?

- A) Saves the profile; via `context=`
- B) Restarts the loop
- C) Ends the run via `StopAtTools`, and its return value becomes the final output verbatim
- D) Lowers the temperature

**Answer:** C — `StopAtTools` names the finalizing tool that ends the workflow.
**ELI2:** Press "finish" and the game stops right there; whatever that button prints is the final word.

---

**Q108.** You get `MaxTurnsExceeded` on a normal quiz cycle. What did you likely miscount?

- A) The number of topics
- B) You counted tool calls instead of LLM calls — a tool call plus the model reading its result is two turns
- C) The number of agents
- D) The token limit

**Answer:** B — count the LLM calls a real cycle needs, then set `max_turns` from that number.
**ELI2:** You budgeted one step per button press, but each press is really two steps (press + read). So you ran out of steps too early.

---

**Q109.** How should you pick `max_turns`?

- A) Always use 1
- B) Use the number of tools
- C) Leave it unset
- D) Count the turns a real cycle actually needs, and be able to say the number out loud

**Answer:** D — a deliberate number beats a guess; wrap the cycle in `try/except MaxTurnsExceeded`.
**ELI2:** Count how many steps the trip really takes, then set the whistle one or two steps after that. Don't guess.

---

### Definition of Done

**Q110.** "Profile survives a restart" is checked how?

- A) By reading the code
- B) Quit, rerun, and confirm your history is intact
- C) By the trace screenshot
- D) By `result.last_agent`

**Answer:** B — the `StudentProfile` JSON must persist between sessions.
**ELI2:** Close the program, open it again — your scoreboard is still there.

---

**Q111.** What do you hand in with the finished project?

- A) Just the code
- B) A video demo only
- C) The pushed repo, a trace screenshot, and three README paragraphs: what you built, one thing that broke and how you found it, and one thing you'd do differently
- D) The `.env` file

**Answer:** C — the debugging paragraph is the one that shows you learned something; "a project with no failure story reads like a project someone else wrote."
**ELI2:** Turn in the code, a photo of the trace, and a short honest story: what you made, what broke, and what you'd change.

---

## Quick Answer Key

| Q | Ans | Q | Ans | Q | Ans | Q | Ans |
|---|-----|---|-----|---|-----|---|-----|
| 1 | A | 29 | D | 57 | D | 85 | D |
| 2 | C | 30 | A | 58 | A | 86 | A |
| 3 | D | 31 | C | 59 | C | 87 | C |
| 4 | B | 32 | B | 60 | B | 88 | B |
| 5 | A | 33 | D | 61 | D | 89 | D |
| 6 | D | 34 | A | 62 | A | 90 | A |
| 7 | C | 35 | C | 63 | C | 91 | C |
| 8 | B | 36 | B | 64 | B | 92 | B |
| 9 | D | 37 | D | 65 | D | 93 | D |
| 10 | A | 38 | A | 66 | A | 94 | A |
| 11 | C | 39 | C | 67 | C | 95 | C |
| 12 | B | 40 | B | 68 | B | 96 | B |
| 13 | D | 41 | D | 69 | D | 97 | D |
| 14 | A | 42 | A | 70 | A | 98 | B |
| 15 | C | 43 | C | 71 | C | 99 | C |
| 16 | B | 44 | B | 72 | B | 100 | A |
| 17 | D | 45 | D | 73 | D | 101 | D |
| 18 | A | 46 | A | 74 | A | 102 | B |
| 19 | C | 47 | C | 75 | C | 103 | C |
| 20 | B | 48 | B | 76 | B | 104 | B |
| 21 | D | 49 | D | 77 | D | 105 | D |
| 22 | A | 50 | A | 78 | A | 106 | A |
| 23 | C | 51 | C | 79 | C | 107 | C |
| 24 | B | 52 | B | 80 | B | 108 | B |
| 25 | D | 53 | D | 81 | D | 109 | D |
| 26 | A | 54 | A | 82 | A | 110 | B |
| 27 | C | 55 | C | 83 | C | 111 | C |
| 28 | B | 56 | B | 84 | B | | |

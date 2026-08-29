# Study Buddy — Concepts, Milestone by Milestone

A companion to `study-buddy-project-guide-1.pdf`. For each milestone: the idea
in plain words, the guide Part it exercises, what to look at in the code, and
the failure that usually shows up. The working project is in `study-buddy/`.

---

## Milestone 0 — Scaffold and smoke test

**Idea:** get a *running* agent before a clever one. A uv project, `.env` with
`GEMINI_API_KEY`, an `Agent` wired to Gemini through `AsyncOpenAI` +
`OpenAIChatCompletionsModel`, and an `async main()` run via `asyncio.run()` that
asks one hardcoded question.

**Parts:** 0 (setup), 2 (Gemini as an OpenAI-compatible provider), 3 (async).

**Why it matters:** everything else assumes this wiring. If the provider or the
event loop isn't right, every later milestone fails for the wrong reason.

**Failure:** a `404` from the model almost always means `base_url` lost its
trailing `/v1beta/openai/`. `401` = wrong key; `APIConnectionError` = wrong host.

---

## Milestone 1 — Notes the agent can read

**Idea:** an agent with no material is a chatbot. Put your course notes in
`topics.json` (id, title, 3-sentence summary, 2 key facts each) and expose them
through **tools** — `list_topics()` and `get_notes(topic_id)` — so the model
looks things up instead of inventing them.

**Part:** 5 (`@function_tool`: name → tool name, docstring → *when to use it*,
type hints → parameter schema).

**Look at:** the docstrings. They read like instructions to the model
("Call this before writing a question so the question is based on the real
notes"), not notes to yourself.

**Failure:** if the agent invents topics, the tool descriptions are too vague —
the model didn't realise it was supposed to look anything up. Also give
`get_notes` an *error return* for an unknown id (Part 13's "fail where the model
can see it") so a typo becomes a recoverable message, not a crash.

---

## Milestone 2 — A student profile the LLM never sees

**Idea:** the agent needs to know *who* is studying and *what they keep failing*
without any of it entering the prompt. A `StudentProfile` dataclass (name,
level, `weak_topics`, `answered` counts) is passed to `Runner.run(context=...)`;
every tool receives it as a `RunContextWrapper` first parameter.

**Part:** 7 (local context).

**Look at:** `record_answer.params_json_schema` — it lists `topic_id` and
`was_correct` but **not** `wrapper`. The context slot is stripped before the
schema goes to the model, so the model can't see or invent the student's data.
Two calls on the same topic mutate the *same* counter object because it's the
same profile instance for the whole run.

**Failure:** `AttributeError: 'NoneType' object has no attribute 'name'` means
you forgot `context=profile` on that particular `Runner.run` call. `Agent[StudentProfile]`
is only a type hint — it doesn't enforce that the context was actually passed.

---

## Milestone 3 — Difficulty that moves

**Idea:** a fixed system prompt can't teach. Replace the `instructions` string
with a **function** `(ctx, agent) -> str` that builds the prompt each turn from
`ctx.context`: name the student, prioritise `weak_topics`, and demand harder
questions once accuracy on a topic passes 70%.

**Part:** 8 (dynamic instructions).

**Look at:** three fake profiles (fresh / two weak topics / scoring well)
produce three *visibly different* prompts, printed **before any model call**.
The decision "ask harder now" is made in Python (`accuracy(tid) >= 0.7`), not by
asking the model to "be adaptive".

**Failure:** the function must take **exactly two** parameters — one or three
raises `TypeError: 'instructions' callable must accept exactly 2 arguments`. If
every profile yields the same prompt, you're reading a field that doesn't exist;
`print(ctx.context)` and check.

---

## Milestone 4 — Two specialists under one tutor

**Idea:** writing a good question and grading an answer fairly are different jobs
with different instructions. Split them into a `question_writer` (outputs
exactly one question) and a `grader` (returns a verdict + one sentence), wrap
both with `as_tool`, and give them to the tutor. The **tutor keeps the
conversation** — it calls the writer, shows you the question, takes your answer,
calls the grader, then calls `record_answer`.

**Part:** 11 (agents as tools).

**Look at:** the final text is always in the tutor's voice. Each specialist's
generated tool takes a **single `input` string** that the tutor composes — so
the tutor's instructions decide what the specialist actually receives (here:
"pass the SUMMARY and KEY FACTS as the input"). The grader never sees the
profile, only question + answer + facts.

**Failure:** if the tutor answers its own quiz question, its instructions aren't
strict enough about who does what. Tighten the wording ("Never answer your own
quiz question") before reaching for code.

---

## Milestone 5 — Settings that match the job

**Idea:** same model, three jobs, three settings. `question_writer` gets
`temperature=0.9` so questions vary; `grader` gets `temperature=0.1` +
`max_tokens` so verdicts are short and repeatable; the tutor gets
`tool_choice="required"` on the turn where it *must* record an answer.

**Part:** 6 (`ModelSettings`).

**Look at:** three runs on one topic → three different questions; the same
answer graded twice → the same verdict. `tool_choice="required"` is right on the
record-the-answer turn (skipping the record is worse than failing) and wrong
everywhere else (it would force a tool call when a plain reply is correct).

**Failure:** if verdicts still wobble, `max_tokens` is *truncating* the verdict,
not shortening it. Ask for brevity in the instructions and raise the ceiling.

---

## Milestone 6 — Two tutors, one definition

**Idea:** you have a tutor worth reusing. `base.clone(...)` makes a *gentle* and
a *strict* variant that differ only in `instructions` and `temperature` —
everything else carries across.

**Part:** 9 (cloning).

**Look at:** `is`-comparisons. `base.model is clone.model` → `True` (not
overridden → shared). `base.instructions is clone.instructions` → `False`
(overridden). `base.tools is clone.tools` → `True` — **the trap**: the list is
shared, so `base.tools.append(...)` grows *both clones too* (the demo shows
`7 → 8` for all three). And a `ModelSettings` passed to `clone()` replaces the
whole object, dropping any field you didn't restate — use
`dataclasses.replace(base.model_settings, ...)` to keep the rest.

**Failure:** nothing crashes here. That's the danger — the shared tools list is
a bug you meet in week three, not on day one. Pass `tools=[*base.tools]` when
you want independence.

---

## Milestone 7 — Watch the whole run

**Idea:** stop flying blind. Remove any `set_tracing_disabled`, call
`set_tracing_export_api_key(OPENAI_API_KEY)`, and wrap one full quiz cycle
(pick → ask → grade → record) in a single `with trace("Study session")` block.

**Part:** 10 (tracing).

**Look at:** on <https://platform.openai.com/traces> the cycle is **one trace**,
not four. Inside it: an agent span per `Runner.run`, a generation span per LLM
call, a function span per tool call, and (when the writer/grader run) their own
nested agent spans. You should be able to name every span and point to at least
one wasted call — e.g. `get_notes` fetched but its facts never passed to the
grader, or a second model pass that added nothing.

**Failure:** an empty dashboard usually means `OPENAI_API_KEY is not set,
skipping trace export` scrolled past in the console. Inference on Gemini never
needs OpenAI; the key is *only* for the upload.

---

## Milestone 8 — Ship it

**Idea:** turn `main.py` into a CLI loop — pick a topic or let the tutor pick
from your weak topics, answer in the terminal, see the verdict, quit with a
per-topic accuracy summary. Persist `StudentProfile` to JSON between sessions.
Write a README with setup, one real run, and an honest "what it does badly".

**Parts:** all of them, plus `to_input_list()` from Part 12 to carry the
conversation between turns.

**Look at:** quit and restart — `student_profile.json` means your history
survives. A stranger can run it from the README alone. The "what it does badly"
section is the one graders read; be specific (see `study-buddy/README.md`).

---

## Milestone 9 — Hand the struggling student over

**Idea:** quizzing someone who keeps failing the same topic just repeats the
failure. After **two** wrong answers on a topic, the tutor should stop quizzing
and **transfer the conversation** to a Remedial Tutor that explains from first
principles with a worked example.

**Part:** 12 (handoffs).

**Look at:** `handoffs=[handoff(remedial_tutor)]` on the tutor. The SDK makes a
tool named `transfer_to_remedial_tutor` (from the agent's name — rename the
agent and the tool name changes with it). Proof the handoff fired:
`result.last_agent.name` becomes `Remedial Tutor`, and `result.new_items`
contains a `HandoffCallItem` then a `HandoffOutputItem` — *not* the tone of the
reply.

**Failure:** if the handoff never fires, the routing rule is buried in a long
instruction block. Put it on its own line and state the threshold as a number
("2+ wrong answers → call `transfer_to_remedial_tutor`"). This is exactly the
bug this project hit (see the README hand-in notes).

---

## Milestone 10 — Continue the lesson, then come back

**Idea:** a handoff is a *change of ownership*, not one reply. The remedial
session should carry on with the specialist for a couple of turns, then control
returns to the tutor **on purpose** (a correct check answer) with a fresh quiz
on the same topic.

**Part:** 12 (`to_input_list()` + `result.last_agent`).

**Look at:** turn ownership reads `tutor, remedial, remedial, tutor`. The
remedial tutor doesn't reintroduce itself each turn because you pass
`result.to_input_list()` (the whole conversation so far) and run
`result.last_agent`, not the original agent with the original input.

**Failure:** if the specialist starts over every turn, you passed the original
input instead of `to_input_list()`.

---

## Milestone 11 — Gate exam mode, cap the loop

**Idea:** two controls from Part 13. `start_exam_mode` is gated with
`is_enabled` so it's only *offered* to `level == "intermediate"` students.
`finish_session` ends the run via `StopAtTools`, so its return value is the
final output verbatim. One full cycle is wrapped in
`try/except MaxTurnsExceeded` with a counted `max_turns`.

**Part:** 13 (advanced tool control).

**Look at:** run as beginner vs intermediate and print
`tutor.get_all_tools(ctx)` — the beginner's list has **no `start_exam_mode`** at
all (it isn't refused, it's absent, so the model can't mention or apologise for
it). `finish_session` in a `StopAtTools` list means the loop ends the instant
it's called. `max_turns=8` was picked by counting a real cycle: `get_notes` +
`write_question` + model read ≈ the ask turn; `grade_answer` + `record_answer` +
model read ≈ the grade turn; headroom on top.

**Failure:** `MaxTurnsExceeded` on a normal cycle means you counted *tool calls*
instead of *LLM calls*. A tool call plus the model reading its result is **two**
turns.

---

## The whole project in one breath

`topics.json` is the syllabus, reached only through **tools** (M1). A
`StudentProfile` rides along as **context** the model never sees (M2) and is
rebuilt into the **system prompt every turn** (M3). A `question_writer` and a
`grader` run as **`as_tool` specialists** (M4) with **per-job `ModelSettings`**
(M5) under one tutor, which is **cloned** into gentle/strict variants (M6). A
whole cycle is **one trace** (M7), wrapped in a **persistent CLI** (M8). Two
failures on a topic **hand the conversation off** to a Remedial Tutor (M9) that
**keeps its context across turns** before returning control (M10). Exam mode is
**`is_enabled`-gated by level**, `finish_session` **stops the loop**, and
`max_turns` **keeps it from running away** (M11).

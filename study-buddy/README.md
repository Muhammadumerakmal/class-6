# Course Study Buddy

An agent that quizzes you on the *OpenAI Agents SDK: From Zero to Your First
Tool-Using Agent* course, remembers which topics you keep getting wrong, and
raises difficulty as you improve.

Built milestone-by-milestone from `study-buddy-project-guide-1.pdf` (Milestones
0–11). Everything lives in `main.py`; the course notes live in `topics.json`.

---

## Setup

You need Python 3.13+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync                      # install openai-agents, python-dotenv, rich
cp .env .env.local 2>/dev/null || true
```

Put your keys in `.env` (already gitignored):

```
GEMINI_API_KEY=...           # inference runs on Gemini
OPENAI_API_KEY=...           # only used to upload traces to platform.openai.com
```

Get a Gemini key at <https://ai.google.dev/gemini-api/docs/api-key>.

> **Model note.** The guide targets `gemini-2.5-flash`. Its free tier is 20
> requests/day, which a multi-agent quiz burns through fast, so this project
> runs on `gemini-3.5-flash-lite` (same family, separate quota). Change the one
> string in `main.py` (`llm_model`) if you have paid quota.

---

## Run

```bash
uv run main.py            # interactive quiz loop
uv run main.py demo       # non-interactive checks for milestones 2,3,4,5,6,7,9,11
```

In the loop: type a **topic id** (see the list it prints), `auto` to let the
tutor pick from your weak topics, or `quit`. You get one question, you type an
answer, you get a verdict. Your `StudentProfile` is saved to
`student_profile.json` after every question, so quitting and restarting keeps
your history.

### Example run

```
Your name: Umer
╭──────────────────────────── Study Buddy ────────────────────────────╮
│ Hi Umer. Type a topic id, 'auto' to let me pick, or 'quit'.          │
╰─────────────────────────────────────────────────────────────────────╯
topics: setup, openai_provider, gemini_provider, runner_asyncio, ...

topic> model_settings
Study Tutor> Which `ModelSettings` parameter forces the model to make at least
one tool call before providing its final answer?
your answer> tool_choice="required"
Study Tutor> Correct! `tool_choice="required"` forces at least one tool call
before the model may answer. Keep up the great momentum!
(tools: grade_answer, record_answer)

topic> quit
──────────────────────────── session summary ────────────────────────────
  model_settings       1/1  (100%)
profile saved to student_profile.json
```

`demo` mode additionally shows: `record_answer`'s JSON schema (no `wrapper`),
three profiles producing three different system prompts, the clone shared-list
trap, the beginner-vs-intermediate tool list, one quiz cycle wrapped in a
single `trace("Study session")`, and the handoff to the Remedial Tutor firing
after two wrong answers on one topic.

---

## What it does badly

- **Question quality rides on one small model.** `gemini-3.5-flash-lite` at
  `temperature=0.9` sometimes writes a shallow or oddly-phrased question, and
  occasionally drifts off the SDK topic despite the instruction pinning it.
  A stronger model for `question_writer` would fix most of this.
- **Grading is lenient and prose-based.** The grader compares an answer to the
  key facts with no rubric and returns `VERDICT: correct|incorrect` as text
  that the tutor then re-interprets. Borderline answers get coin-flipped, and
  there's no partial credit. A structured output type parsed in Python (see
  "push further" in the guide) would make it defensible.
- **The tutor sometimes collapses the two-phase flow.** It's instructed to ask,
  wait, then grade. On a fast answer it can call `grade_answer` in the same
  turn it asked, before the student really engaged. The turn boundaries are
  enforced by the CLI, not the model.
- **`weak_topics` only grows on the way in.** A topic leaves the weak list once
  accuracy passes 70%, but a single lucky answer on a 1/1 topic counts as 100%.
  The threshold should require a minimum number of attempts.
- **No spaced repetition.** "Difficulty" is a binary (single-concept vs
  multi-part) decided per turn; there's no scheduling of *when* a weak topic
  comes back, so you can dodge a topic forever by never selecting it and never
  using `auto`.
- **History is unbounded.** The CLI feeds the full `to_input_list()` back every
  turn; a long session grows the token cost of each call with no trimming.

---

## Hand-in notes

**What I built.** A single-file study agent that loads 14 course topics from
`topics.json` through `list_topics` / `get_notes` tools, tracks a
`StudentProfile` passed as `context=` (name, level, weak topics, per-topic
score) that the model never sees, and builds its system prompt per turn from
that profile — naming the student, prioritising weak topics, and demanding
harder questions once a topic passes 70%. A `question_writer` (temp 0.9) and a
`grader` (temp 0.1, `max_tokens=120`) run as `as_tool` specialists under one
tutor, which also owns `record_answer`, a level-gated `start_exam_mode`
(`is_enabled`), a `finish_session` stop tool (`StopAtTools`), and a handoff to
a **Remedial Tutor**. Two wrong answers on a topic route the conversation to
the Remedial Tutor, which teaches instead of testing; the CLI then continues
with `result.last_agent` via `to_input_list()`. A full cycle is wrapped in one
`trace("Study session")`, and the quiz turn runs under `max_turns=8` inside a
`try/except MaxTurnsExceeded`.

**One thing that broke and how I found it.** The Milestone 9 handoff never
fired. `result.last_agent.name` stayed `Study Tutor` and `new_items` held only
`ToolCallItem`s — no `HandoffCallItem`. Printing the resolved system prompt (the
Milestone 3 habit) showed why: the handoff threshold wasn't in the instructions
at all. I'd written the *rule* in my head but never emitted it from
`tutor_instructions`. Adding one line — `HANDOFF RULE: the student has 2+ wrong
answers on {topics}. … immediately call transfer_to_remedial_tutor` — computed
from `profile.wrong_on(topic) >= 2 and accuracy < 0.7`, made it fire on the
next run, and `result.last_agent.name` flipped to `Remedial Tutor`. The lesson
from the guide held: when a route doesn't fire, the rule is missing or buried,
not the code.

**One thing I'd do differently.** Give the grader a structured output
(`output_type`) instead of `VERDICT:/FEEDBACK:` prose, and branch on it in
Python. Right now the tutor reads the grader's text and decides what
`was_correct` to pass to `record_answer` — two model hops and a re-interpretation
where one typed boolean would do. It would make grading repeatable, kill a
class of "the tutor recorded the opposite of the verdict" bugs, and let me add
partial credit without touching the prompt.

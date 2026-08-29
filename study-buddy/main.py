"""Course Study Buddy - an agent that quizzes you on the OpenAI Agents SDK,
remembers which topics you keep getting wrong, and adapts difficulty.

Milestones 0-11 of study-buddy-project-guide-1.pdf, integrated into one program.
Each block is labelled with the milestone and the guide Part it exercises.

Run:
  uv run main.py           interactive quiz loop (Milestone 8)
  uv run main.py demo      non-interactive checks for milestones 2,3,4,5,6,7,9,11
"""

from __future__ import annotations

import asyncio
import dataclasses
import json
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path

from agents import (
    Agent,
    AsyncOpenAI,
    ModelSettings,
    OpenAIChatCompletionsModel,
    RunContextWrapper,
    Runner,
    StopAtTools,
    function_tool,
    handoff,
    set_tracing_export_api_key,
    trace,
)
from agents.exceptions import MaxTurnsExceeded
from dotenv import find_dotenv, load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule

load_dotenv(find_dotenv())
console = Console()

HERE = Path(__file__).parent
PROFILE_PATH = HERE / "student_profile.json"

# --- Milestone 7 / Part 10: tracing export uses an OpenAI key; inference is Gemini ---
set_tracing_export_api_key(os.getenv("OPENAI_API_KEY", ""))

# --- Milestone 0 / Part 2: Gemini through an OpenAI-compatible client ---
external_client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)
# Guide says gemini-2.5-flash; its free tier is 20 req/day, so this project uses
# the lighter model in the same family. Swap the string back if you have quota.
llm_model = OpenAIChatCompletionsModel(
    model="gemini-3.5-flash-lite",
    openai_client=external_client,
)

# --- Milestone 1 / Part 5: course notes as data, reachable only through tools ---
TOPICS: list[dict] = json.loads((HERE / "topics.json").read_text(encoding="utf-8"))
TOPICS_BY_ID = {t["id"]: t for t in TOPICS}


# =====================================================================
# Milestone 2 / Part 7: a student profile the LLM never sees
# =====================================================================
@dataclass
class StudentProfile:
    name: str
    level: str = "beginner"  # "beginner" | "intermediate"
    weak_topics: list[str] = field(default_factory=list)
    answered: dict[str, dict[str, int]] = field(default_factory=dict)  # topic_id -> {correct, total}

    def accuracy(self, topic_id: str) -> float:
        rec = self.answered.get(topic_id)
        if not rec or rec["total"] == 0:
            return 0.0
        return rec["correct"] / rec["total"]

    def wrong_on(self, topic_id: str) -> int:
        rec = self.answered.get(topic_id, {"correct": 0, "total": 0})
        return rec["total"] - rec["correct"]


def load_profile() -> StudentProfile:
    if PROFILE_PATH.exists():
        raw = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
        return StudentProfile(**raw)
    return StudentProfile(name="Student")


def save_profile(p: StudentProfile) -> None:
    PROFILE_PATH.write_text(json.dumps(dataclasses.asdict(p), indent=2), encoding="utf-8")


# =====================================================================
# Tools
# =====================================================================
@function_tool
def list_topics() -> str:
    """List every topic you can quiz the student on, as `id: title` lines.

    Call this first when the student asks what you can quiz them on, or when you
    need to pick a topic yourself.
    """
    return "\n".join(f"{t['id']}: {t['title']}" for t in TOPICS)


@function_tool
def get_notes(topic_id: str) -> str:
    """Return the course notes (summary + key facts) for one topic id.

    Call this before writing a question so the question and the grading are based
    on the real notes, not your own memory. `topic_id` must be one of the ids
    from list_topics.
    """
    t = TOPICS_BY_ID.get(topic_id)
    if not t:
        return f"Error: no topic with id {topic_id!r}. Call list_topics for valid ids."
    facts = "\n".join(f"- {f}" for f in t["facts"])
    return f"TITLE: {t['title']}\nSUMMARY: {t['summary']}\nKEY FACTS:\n{facts}"


@function_tool
def record_answer(
    wrapper: RunContextWrapper[StudentProfile], topic_id: str, was_correct: bool
) -> str:
    """Record the outcome of one graded answer for the current student.

    Call this exactly once per question, after the grader returns a verdict.
    """
    p = wrapper.context
    rec = p.answered.setdefault(topic_id, {"correct": 0, "total": 0})
    rec["total"] += 1
    if was_correct:
        rec["correct"] += 1
        if topic_id in p.weak_topics and p.accuracy(topic_id) >= 0.7:
            p.weak_topics.remove(topic_id)
    else:
        if topic_id not in p.weak_topics:
            p.weak_topics.append(topic_id)
    return (
        f"Recorded {topic_id}: {'correct' if was_correct else 'wrong'} "
        f"(now {rec['correct']}/{rec['total']}, accuracy {p.accuracy(topic_id):.0%})."
    )


# --- Milestone 11 / Part 13: is_enabled gates exam mode by level ---
def intermediate_only(ctx: RunContextWrapper[StudentProfile], agent: Agent) -> bool:
    return ctx.context.level == "intermediate"


@function_tool(is_enabled=intermediate_only)
def start_exam_mode(wrapper: RunContextWrapper[StudentProfile]) -> str:
    """Begin timed exam mode: 5 questions, no notes shown, no hints. Intermediate students only."""
    return f"Exam mode started for {wrapper.context.name}: 5 questions, no hints."


# --- Milestone 11 / Part 13: StopAtTools makes this tool's output the final answer ---
@function_tool
def finish_session(summary: str) -> str:
    """End the study session. Pass a one-line summary of how the student did; it is shown verbatim."""
    return f"Session over. {summary}"


# =====================================================================
# Milestone 3 / Part 8: instructions built per turn from the profile
# =====================================================================
def tutor_instructions(ctx: RunContextWrapper[StudentProfile], agent: Agent) -> str:
    p = ctx.context
    lines = [
        f"You are {agent.name}. You quiz {p.name} (level: {p.level}) ONLY on the "
        "OpenAI Agents SDK course. Every question is about that SDK.",
        "Flow: (1) if no topic is given, call list_topics and pick one, preferring the "
        "student's weak topics. (2) call get_notes for that topic. (3) call write_question, "
        "passing the topic's SUMMARY and KEY FACTS text as the input, and show the "
        "returned question to the student verbatim. (4) when the student answers, call "
        "grade_answer with 'QUESTION: ... ANSWER: ... KEY FACTS: ...' built from those "
        "pieces. (5) call record_answer with topic_id and the verdict. (6) give the "
        "student the verdict and one line of encouragement.",
        "Never answer your own quiz question. Never reveal the key facts before grading.",
    ]
    # Milestone 9: state the handoff rule on its own line, with the number.
    stuck = [tid for tid in p.answered if p.wrong_on(tid) >= 2 and p.accuracy(tid) < 0.7]
    if stuck:
        lines.append(
            f"HANDOFF RULE: the student has 2+ wrong answers on {', '.join(stuck)}. "
            f"If asked to quiz on one of these, DO NOT quiz - immediately call "
            f"transfer_to_remedial_tutor so a teaching tutor can take over."
        )
    if p.weak_topics:
        lines.append(f"Weak topics to prioritise: {', '.join(p.weak_topics)}.")
    hard = [tid for tid in p.answered if p.accuracy(tid) >= 0.7]
    if hard:
        lines.append(
            f"The student is scoring 70%+ on {', '.join(hard)} - ask harder, "
            "multi-part questions on those."
        )
    else:
        lines.append("Keep questions single-concept and beginner-friendly for now.")
    return "\n".join(lines)


# =====================================================================
# Milestone 4 / Part 11 + Milestone 5 / Part 6: two specialists, tuned per job
# =====================================================================
question_writer = Agent(
    name="Question Writer",
    instructions=(
        "You are given notes about ONE topic from the OpenAI Agents SDK course. "
        "Output EXACTLY ONE short quiz question about THAT SDK topic, testing one "
        "key fact from the notes. No answer, no preamble. Just the question."
    ),
    model=llm_model,
    model_settings=ModelSettings(temperature=0.9),  # vary questions between runs
)

grader = Agent(
    name="Grader",
    instructions=(
        "These are questions about the OpenAI Agents SDK. You receive a QUESTION, "
        "the STUDENT ANSWER and the KEY FACTS. Decide if the answer is essentially "
        "correct against the key facts. Reply in exactly this shape:\n"
        "VERDICT: correct|incorrect\n"
        "FEEDBACK: <one sentence>\n"
        "Be consistent: the same answer must always get the same verdict. Keep it short."
    ),
    model=llm_model,
    model_settings=ModelSettings(temperature=0.1, max_tokens=120),  # short, repeatable
)


# =====================================================================
# Milestone 9 / Part 12: a remedial tutor to hand off to
# =====================================================================
remedial_tutor = Agent[StudentProfile](
    name="Remedial Tutor",
    instructions=(
        "You do NOT quiz. Explain the given topic from first principles in plain "
        "language, with one concrete worked example, then ask a single gentle "
        "check question. If the student answers it correctly, tell them they're "
        "ready to go back to quizzing."
    ),
    model=llm_model,
)


# =====================================================================
# The tutor: dynamic instructions, specialists as tools, handoff, stop tool
# =====================================================================
def build_tutor() -> Agent[StudentProfile]:
    return Agent[StudentProfile](
        name="Study Tutor",
        instructions=tutor_instructions,  # Milestone 3
        model=llm_model,
        tools=[
            list_topics,
            get_notes,
            record_answer,
            start_exam_mode,   # Milestone 11 (only offered to intermediate)
            finish_session,    # Milestone 11
            question_writer.as_tool(              # Milestone 4
                tool_name="write_question",
                tool_description="Given a topic's notes, get exactly one quiz question.",
            ),
            grader.as_tool(
                tool_name="grade_answer",
                tool_description="Given question + student answer + key facts, get VERDICT and FEEDBACK.",
            ),
        ],
        handoffs=[handoff(remedial_tutor)],  # Milestone 9
        tool_use_behavior=StopAtTools(stop_at_tool_names=["finish_session"]),  # Milestone 11
    )


# =====================================================================
# Helpers for reading a run
# =====================================================================
def tool_calls(result) -> list[str]:
    return [i.raw_item.name for i in result.new_items if type(i).__name__ == "ToolCallItem"]


def item_kinds(result) -> list[str]:
    return [type(i).__name__ for i in result.new_items]


# =====================================================================
# Milestone 8: the CLI quiz loop
# =====================================================================
async def quiz_loop() -> None:
    profile = load_profile()
    if profile.name == "Student":
        try:
            entered = input("Your name: ").strip()
            if entered:
                profile.name = entered
        except EOFError:
            pass
    tutor = build_tutor()

    console.print(Panel(
        f"Hi {profile.name}. Type a topic id, 'auto' to let me pick, or 'quit'.",
        title="[bold]Study Buddy[/]", border_style="cyan",
    ))
    console.print("[dim]topics: " + ", ".join(TOPICS_BY_ID) + "[/]")

    active_agent: Agent = tutor
    history: list = []

    while True:
        try:
            want = input("\ntopic> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if want.lower() in {"quit", "exit"}:
            break
        if not want:
            continue

        ask = "Pick a topic from my weak list and quiz me." if want == "auto" else f"Quiz me on topic '{want}'."
        history.append({"role": "user", "content": ask})
        result = await Runner.run(active_agent, history, context=profile, max_turns=8)
        console.print(f"[green]{result.last_agent.name}>[/] {result.final_output}")
        history = result.to_input_list()
        active_agent = result.last_agent  # Milestone 10: stay with whoever holds the mic

        try:
            answer = input("your answer> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        history.append({"role": "user", "content": answer})
        try:
            result = await Runner.run(active_agent, history, context=profile, max_turns=8)
        except MaxTurnsExceeded:
            console.print("[red]Hit the turn limit on this question - skipping it.[/]")
            history = history[:-2]
            continue
        console.print(f"[green]{result.last_agent.name}>[/] {result.final_output}")
        if tool_calls(result):
            console.print(f"[dim](tools: {', '.join(tool_calls(result))})[/]")
        history = result.to_input_list()
        active_agent = result.last_agent
        save_profile(profile)

    # session summary
    save_profile(profile)
    console.print(Rule("[bold]session summary[/]"))
    if not profile.answered:
        console.print("No questions answered.")
    for tid, rec in profile.answered.items():
        console.print(f"  {tid:20s} {rec['correct']}/{rec['total']}  ({profile.accuracy(tid):.0%})")
    if profile.weak_topics:
        console.print(f"[yellow]still weak:[/] {', '.join(profile.weak_topics)}")
    console.print(f"[dim]profile saved to {PROFILE_PATH.name}[/]")


# =====================================================================
# demo mode: the verify steps that don't need a big model budget
# =====================================================================
async def demo() -> None:
    tutor = build_tutor()

    # ---- Milestone 2: which parameters can the model see? ----
    console.print(Rule("[bold]M2 - record_answer.params_json_schema[/]"))
    console.print(record_answer.params_json_schema)
    console.print("model sees: topic_id, was_correct. NOT wrapper (stripped as the context slot).")

    # ---- Milestone 3: three fake profiles -> three prompts, no model call ----
    console.print(Rule("[bold]M3 - dynamic instructions for three profiles[/]"))
    fresh = StudentProfile(name="Sara")
    weak = StudentProfile(name="Omar", weak_topics=["handoffs", "tracing"],
                          answered={"handoffs": {"correct": 0, "total": 2}})
    strong = StudentProfile(name="Zoya", level="intermediate",
                            answered={"function_tool": {"correct": 8, "total": 10}})
    for p in (fresh, weak, strong):
        prompt = tutor_instructions(RunContextWrapper(p), tutor)
        console.print(Panel(prompt, title=f"[bold]{p.name}[/]", border_style="yellow"))

    # ---- Milestone 6: clone identity + shared-list surprise, no model call ----
    console.print(Rule("[bold]M6 - clones[/]"))
    base = build_tutor()
    gentle = base.clone(name="Gentle Tutor",
                        instructions="Be very encouraging.",
                        model_settings=ModelSettings(temperature=0.4))
    strict = base.clone(name="Strict Tutor",
                        instructions="Be terse and demanding.",
                        model_settings=ModelSettings(temperature=0.0))
    console.print(f"base.model is gentle.model              -> {base.model is gentle.model} (shared, not overridden)")
    console.print(f"base.tools is gentle.tools              -> {base.tools is gentle.tools} (SHARED LIST - the trap)")
    console.print(f"base.instructions is strict.instructions-> {base.instructions is strict.instructions} (overridden)")
    before = (len(base.tools), len(gentle.tools), len(strict.tools))
    base.tools.append(finish_session)
    after = (len(base.tools), len(gentle.tools), len(strict.tools))
    console.print(f"tool counts before append {before} -> after {after}: both clones grew too")

    # ---- Milestone 11: tools offered to beginner vs intermediate, no model call ----
    console.print(Rule("[bold]M11 - tools offered by level[/]"))
    for lvl in ("beginner", "intermediate"):
        ctx = RunContextWrapper(StudentProfile(name="x", level=lvl))
        names = [t.name for t in await tutor.get_all_tools(ctx)]
        console.print(f"{lvl:13s} -> {names}")

    # ---- Milestone 4/5/7: one real quiz cycle inside one trace ----
    console.print(Rule("[bold]M4/M5/M7 - one quiz cycle in one trace[/]"))
    profile = StudentProfile(name="DemoUser", weak_topics=["handoffs"])
    with trace("Study session (demo)"):
        q = await Runner.run(tutor, [{"role": "user", "content": "Quiz me on topic 'handoffs'."}],
                             context=profile, max_turns=8)
        console.print(Panel(q.final_output, title="[bold]tutor asks[/]", border_style="cyan"))
        console.print(f"[dim]tools: {tool_calls(q)}[/]")
        canned = (
            "A handoff transfers the whole conversation to a specialist agent, which then "
            "answers the user directly; the SDK generates a tool named "
            "transfer_to_<agent_name> from the target agent's name, and result.last_agent "
            "changes to that specialist."
        )
        hist = q.to_input_list() + [{"role": "user", "content": canned}]
        g = await Runner.run(tutor, hist, context=profile, max_turns=8)
        console.print(Panel(g.final_output, title="[bold]tutor grades[/]", border_style="green"))
        console.print(f"[dim]tools: {tool_calls(g)}  |  profile.answered: {profile.answered}[/]")

    # ---- Milestone 9: handoff fires after two wrong answers on one topic ----
    console.print(Rule("[bold]M9 - handoff on repeated failure[/]"))
    struggling = StudentProfile(name="Ali", weak_topics=["tracing"],
                                answered={"tracing": {"correct": 0, "total": 2}})
    r = await Runner.run(
        tutor,
        [{"role": "user", "content": "Quiz me on topic 'tracing'."}],
        context=struggling, max_turns=8,
    )
    console.print(f"item kinds: {item_kinds(r)}")
    console.print(f"handoff calls: {[i.raw_item.name for i in r.new_items if type(i).__name__ == 'HandoffCallItem']}")
    console.print(f"result.last_agent.name: [bold]{r.last_agent.name}[/]")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        asyncio.run(demo())
    else:
        asyncio.run(quiz_loop())

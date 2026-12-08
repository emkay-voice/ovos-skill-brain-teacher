"""A talk: how the brain teacher goes through one topic.

Not teacher-core's lesson. A lesson counts right and wrong answers and keeps
them in the learner's progress. Here nothing a child says or chooses is kept,
and nobody is "wrong". So a talk is short and calm:

1. what the topic is about, in a few short sentences;
2. a few small "what do you think?" questions – about brains in general and
   about other children, never about the child's own brain – where the
   teacher says kindly what the sources say, whatever was chosen;
3. where it comes from: the sources are said once at the end, and each
   sentence's source is written under it on the screen while it is said.

When the talk has been through all of it, the skill is told (``covered``);
the skill decides what, if anything, is kept. "Stop", "say it again" and "I
don't know" work as in every teacher.

Calm mode (teacher-core, set per learner without a diagnosis) is used as in
every teacher: the plan first ("First: I tell you about sleep. Then: 3
questions. Then we are done.") and on the screen, the same short words each
time, how many questions are left, and more time to answer. "I need a break"
always works.

If a child says something serious, teacher-core's safety layer takes over:
every answer goes through ``ask``, which listens for it, and the talk stops
there – not counted, no goodbye, nothing kept.

``GrownUpTalk`` is the short part for parents, or for adults with their own
diagnosis: no learner, no questions, nothing kept – the same
sentences-with-sources.
"""
from typing import Callable, List, Optional

from ovos_teacher_core.board import KEEP
from ovos_teacher_core.lesson import Session, Teacher

from .sources import Sources


class _Sourced(Session):
    """Say a text, and write its source under it on the screen. The first line
    on the screen always says the texts are not reviewed yet."""

    def __init__(self, teacher: Teacher, sources: Sources, seed: Optional[int] = None):
        super().__init__(teacher, seed)
        self.sources = sources
        self.used: List[str] = []           # source ids, in the order they were used
        self.note = self.r.pair("not_reviewed_line")[1]

    def _pin(self):
        """Keep the "not reviewed" note as the board's first line."""
        rest = [ln for ln in self.board.lines if ln != self.note]
        self.board.lines = [self.note] + rest[-(KEEP - 1):]

    def _emit(self, line):
        said, written = line if isinstance(line, tuple) else (line, line)
        self.board.write(written)
        self._pin()
        self._out.append(said)
        self._boards.append(self.board.snapshot(current=written))

    def say_text(self, key: str, data=None):
        said, written = self.r.pair(key, data)
        self._emit((said, written))
        ids = self.sources.of(key)
        for sid in ids:
            if sid not in self.used:
                self.used.append(sid)
        if ids:
            names = self.r.join(self._names(ids))
            self.board.write(self.r.pair("source_line", {"sources": names})[1])
            self._pin()
            # the board while this sentence is said: the sentence, its source under it
            snap = self.board.snapshot(current=written)
            snap["source"] = [self.sources.cite(sid, self.r.lang) for sid in ids]
            self._boards[-1] = snap

    def _names(self, ids):
        """The sources' short names, each once: "sundhed.dk og Sundhedsstyrelsen"."""
        out = []
        for sid in ids:
            name = self.sources.name(sid, self.r.lang)
            if name not in out:
                out.append(name)
        return out

    def numbered(self, prefix: str):
        """Say prefix_1, prefix_2 … as long as they exist, each with its source."""
        n = 1
        while self.r.has(f"{prefix}_{n}"):
            self.say_text(f"{prefix}_{n}")
            n += 1

    def say_sources(self):
        if self.used:
            self.say("sources_said", {"sources": self.r.join(self._names(self.used))})


class Talk(_Sourced):
    def __init__(self, teacher: Teacher, learner: dict, engine_id: str, sources: Sources,
                 covered: Callable[[dict, str], None], seed: Optional[int] = None):
        super().__init__(teacher, sources, seed)
        self.learner = learner
        self.engine = teacher.engines[engine_id]
        self.covered = covered
        self.finished_talk = False

    def _topic(self):
        return self.r.line("topic_" + self.engine.id)

    def _questions(self):
        level = self.engine.levels[0]
        names = list(self.engine.resolve(level)["questions"])
        self.rng.shuffle(names)
        return [self.engine.problem(name, self.rng) for name in names]

    def _clear(self):
        plan = self.board.plan
        self.board.clear(self._topic())
        self.board.plan = plan                  # calm mode: the plan stays on the screen

    def _plan(self, count: int):
        """Calm mode: "First: … Then: … Then we are done.", and the plan on the screen."""
        steps = [("talk", {"topic": self._topic()}), ("questions", {"count": count})]
        for i, (k, d) in enumerate(steps):
            self.say("calm_first" if i == 0 else "calm_then", {"step": self.r.line("calm_step_" + k, d)})
        self.say("calm_end")
        self.board.plan = {"steps": [self.r.pair("calm_label_" + k)[1] for k, _ in steps]
                           + [self.r.pair("calm_label_done")[1]], "at": 0}

    # ---- the talk ---------------------------------------------------------
    def _run(self):
        eid = self.engine.id
        questions = self._questions()
        self.set_calm(self.learner.get("calm"))
        self._clear()
        self.say("talk_start", {"topic": self._topic(), "name": self.learner["name"]})
        if self.calm:
            self._plan(len(questions))
        self.numbered(f"talk_{eid}")
        self.numbered(f"values_{eid}")          # "you decide who gets to know" – no source, no claim
        self.plan_at(1)
        self.say("questions_intro")
        for n, p in enumerate(questions):
            left = len(questions) - n
            if n and self.calm:
                # how many are left – and a warning before it ends
                self.say("calm_last" if left == 1 else "calm_two_left" if left == 2 else "calm_left", {"left": left})
            elif n:
                self.say("next_question")
            yield from self.question_talk(p)
        self.numbered(f"close_{eid}")
        self.say_sources()
        self.plan_at(2)
        self.finished_talk = True

    def question_talk(self, p):
        """One small question: the child chooses, the teacher explains."""
        self.last_problem, self.display = p, p.display
        self._clear()
        line, hinted = self.question(p), False
        while True:
            kind, value = yield from self.ask(line, p)
            if kind == "command" and value == "hint" and not hinted:
                self.say(p.hints[0].key, p.hints[0].data)
                line, hinted = self.r.pair("ask_again"), True
                continue
            break
        if kind == "answer" and value == p.answer:
            self.say("chose_right")
        elif kind == "answer" and value in p.choices:
            self.say("chose_other")
        else:                                   # "I don't know", or not understood
            self.say("chose_unsure")
        for s in p.steps:
            self.say_text("step_" + s.key, s.data)

    def _finish(self, stopped=False):
        if self.done:
            return
        self.done = True
        if self.finished_talk:
            self.covered(self.learner, self.engine.id)
        self.say("talk_bye", {"name": self.learner["name"]})


class GrownUpTalk(_Sourced):
    """For grown-ups – parents (``part="parents"``) or adults with their own
    diagnosis (``part="adults"``): what the official Danish advice says,
    sentence by sentence, each with its source. Nobody is asked anything."""

    def __init__(self, teacher: Teacher, sources: Sources, part: str = "parents", seed: Optional[int] = None):
        super().__init__(teacher, sources, seed)
        self.part = part
        self.listening = False

    def _run(self):
        self.board.clear(self.r.line(self.part + "_title"))
        self.say(self.part + "_start")
        self.numbered(self.part)
        self.say_sources()
        yield from ()

    def _finish(self, stopped=False):
        if self.done:
            return
        self.done = True
        if not stopped:
            self.say(self.part + "_bye")

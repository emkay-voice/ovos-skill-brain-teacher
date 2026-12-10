"""The brain teacher: "Me and my brain".

For every child (about 6–12 years): what the brain does, sleep, breaks and
moving, feelings, and that all brains are different. Then "when the brain
works a little differently": autism and ADHD at a child's level, strengths,
what helps, a grown-up you feel safe with, and being a good friend (for
siblings and classmates). Teenagers (about 13–17) get the brain in puberty,
autism and ADHD, and assessment and help. And short parts for parents and
for adults with their own diagnosis, and short answers to everyday questions
("what is ADHD?") in OVOS' common query.
Built on ovos-teacher-core, which brings the learners, the listening, the
screen, the shared words and the safety layer. This skill brings the topics
and its own way of going through them (talk.py): short calm talks with small
"what do you think?" questions, nobody is ever "wrong", and nothing the child
says or chooses is kept.

The rules:

* **No diagnoses, no tests.** The questions are about brains in general and
  about other children, never about the child's own brain. "Do I have ADHD?"
  gets how an assessment goes and where to ask – never an answer.
* **No advice on medicine** – only "ask the doctor".
* **A diagnosis is never stored.** Only "topic talked about" is kept, and
  only for the "Me and my brain" topics and "the brain in puberty" (KEPT).
  That autism, ADHD, what helps, being a friend or an assessment was talked
  about is not kept at all, so it can never show up in the overview, a PDF
  or a sync.
* **Every text names its official source** (sources.json), and every text is
  marked as not reviewed by professionals (review.json). The skill doesn't go
  in the Emkay store before they have been.

When a child tells something serious, teacher-core's safety layer takes over:
every question in a talk goes through it.
"""
import re
import time
from os.path import dirname, join

from ovos_teacher_core import report
from ovos_bus_client.message import Message
from ovos_teacher_core.answer import Answer
from ovos_teacher_core.engine import CHOICE
from ovos_teacher_core.grades import GRADE_IDS
from ovos_teacher_core.skill import TeacherSkill, default_parse
from ovos_teacher_core.speech import CORE_LOCALE, AnswerReader, find_file, lang_dir
from ovos_utils import classproperty
from ovos_utils.process_utils import RuntimeRequirements

from .engines import DIFFERENT, KEPT, MY_BRAIN, TEEN, TOPICS, all_engines
from .sources import Sources
from .talk import GrownUpTalk, Talk

#: a teenager asking for a child's topic gets the teenagers' talk about it
FOR_TEENS = {"brain": "teen_brain", "sleep": "teen_brain", "autism": "teen_diagnoses",
             "adhd": "teen_diagnoses", "helps": "teen_help"}

#: everyday questions (common query): voc -> (answer, offer, what the offer starts)
QUESTIONS = {
    "ask_what_autism": ("qa_what_autism", "qa_offer_talk", "autism"),
    "ask_what_adhd": ("qa_what_adhd", "qa_offer_talk", "adhd"),
    "ask_why_sleep": ("qa_why_sleep", "qa_offer_talk", "sleep"),
    "ask_explain_child": ("qa_explain_child", "qa_offer_parents", "parents"),
}

FIRST, SECOND = "first", "second"


class BrainReader(AnswerReader):
    """In a question the child's own words come first: "nej" can be a choice
    here ("no, it's nobody's fault"), not a no to a question – only "stop" is
    a command before it. "I need a break" is a break, but "a little break
    where you move" is a choice (see parse_answer)."""

    def read(self, utterance, problem=None):
        if problem is not None and problem.kind == CHOICE:
            if self.command(utterance) == "stop":
                return "command", "stop"
            value = self.parse_answer(utterance, problem, self.lang) if self.parse_answer else None
            if value is not None:
                return "answer", value
        return super().read(utterance, problem)


class BrainTeacherSkill(TeacherSkill):
    teacher_id = "brain"
    topic_groups = {"different": DIFFERENT, "teen": TEEN}

    @classproperty
    def runtime_requirements(self):
        # everything happens on the device: no network needed at any time
        return RuntimeRequirements(
            internet_before_load=False, network_before_load=False,
            requires_internet=False, requires_network=False,
            no_internet_fallback=True, no_network_fallback=True)

    @property
    def curriculum_dir(self):
        return join(dirname(__file__), "curriculum")

    def make_engines(self):
        return all_engines()

    def initialize(self):
        super().initialize()
        self.sources = Sources()
        self.register_intent_file("parents.intent", self.handle_parents)
        self.register_intent_file("adults.intent", self.handle_adults)
        self.register_intent_file("diagnosis.intent", self.handle_diagnosis)
        self.register_intent_file("medicine.intent", self.handle_medicine)

    # ---- how the choices are said and heard ------------------------------------
    def say_value(self, value, field, lang):
        if field in ("first", "second", "answer") and isinstance(value, str):
            words = self._teacher(lang).renderer
            return words.line("opt_" + value) if words.has("opt_" + value) else None
        return None

    def _teacher(self, lang=None):
        t = super()._teacher(lang)
        lang = lang or self.lang
        t.reader = BrainReader(lang, self.parse_answer, [join(self.res_dir, "locale")])
        return t

    def _said(self, utterance: str, name: str, lang: str, core: bool = False) -> int:
        """How long the longest phrase of ``name``.voc in ``utterance`` is (0:
        none) – this skill's .voc, or teacher-core's with ``core``."""
        words = re.sub(r"[^\w\s]", " ", (utterance or "").lower()).split()
        text = f" {' '.join(words)} "
        best = 0
        for phrase in (self._core_voc(name, lang) if core else self.voc_list(name, lang)) or []:
            phrase = " ".join(re.sub(r"[^\w\s]", " ", phrase.lower()).split())
            if phrase and f" {phrase} " in text:
                best = max(best, len(phrase))
        return best

    @staticmethod
    def _core_voc(name: str, lang: str):
        d = lang_dir(CORE_LOCALE, lang)
        path = find_file(d, f"{name}.voc") if d else None
        if not path:
            return []
        with open(path, encoding="utf-8") as f:
            return [ln.strip() for ln in f if ln.strip() and not ln.startswith("#")]

    def parse_answer(self, utterance, problem, lang):
        """One of the question's two choices: by its own words ("et roligt
        sted"), or as the first or the second one. The longest phrase wins,
        so "ikke nogens skyld" is nobody's fault, not someone's."""
        if problem is None or problem.kind != CHOICE:
            return default_parse(utterance, problem, lang)
        found = sorted(((self._said(utterance, "opt_" + c, lang), c) for c in problem.choices), reverse=True)
        if self._said(utterance, "pause", lang, core=True) > found[0][0]:
            return None             # "I need a break": teacher-core's break, not a choice
        if found[0][0] and found[0][0] != found[1][0]:
            return found[0][1]
        first, second = self._said(utterance, FIRST, lang), self._said(utterance, SECOND, lang)
        if bool(first) != bool(second):
            return problem.choices[0] if first else problem.choices[1]
        return None

    # ---- the talks -------------------------------------------------------------
    def covered(self, learner: dict, topic: str):
        """The one thing kept: that a "Me and my brain" topic (or "the brain in
        puberty") was talked about, and when. The diagnosis part is kept
        nowhere – not even that it was talked about."""
        if topic not in KEPT:
            return
        learner.setdefault("teachers", {}).setdefault(self.teacher_id, {})[topic] = \
            {"covered_at": int(time.time())}
        self.progress.save()

    def _covered(self, learner: dict) -> dict:
        done = (learner or {}).get("teachers", {}).get(self.teacher_id, {})
        return {t: v for t, v in done.items() if t in KEPT}

    @staticmethod
    def is_teen(learner: dict) -> bool:
        """Grade 7 and up (about 13), adults included."""
        grade = (learner or {}).get("grade")
        return grade in GRADE_IDS and GRADE_IDS.index(grade) >= GRADE_IDS.index("g7")

    def choose(self, learner: dict):
        """No topic asked for: the first "Me and my brain" topic not talked
        about yet, else the first – for a teenager, the brain in puberty. The
        diagnosis part only when asked for."""
        if self.is_teen(learner):
            return "teen_brain", None, "lesson"
        done = self._covered(learner)
        left = [t for t in MY_BRAIN if t not in done]
        return (left or MY_BRAIN)[0], None, "lesson"

    def _talk(self, message):
        learner = self._learner()
        if not learner:
            return
        topic = message.data.get("topic") or ""
        utterance = message.data.get("utterance", "")
        eid = self.engine_for(topic, learner) if topic else None
        eid = eid or self.engine_for(utterance, learner)
        if topic and not eid:
            self._say("topic_unknown", {"topics": self._topics()})
            return
        eid = eid or self.choose(learner)[0]
        if self.is_teen(learner):
            eid = FOR_TEENS.get(eid, eid)
        self.run(Talk(self._teacher(), learner, eid, self.sources, self.covered))

    def handle_lesson(self, message):
        self._talk(message)

    def handle_explain(self, message):
        self._talk(message)

    def handle_parents(self, message):
        """The part for parents: no learner is asked for, nothing is kept."""
        self.run(GrownUpTalk(self._teacher(), self.sources, "parents"))

    def handle_adults(self, message):
        """The part for adults with their own diagnosis: no learner, nothing kept."""
        self.run(GrownUpTalk(self._teacher(), self.sources, "adults"))

    # ---- everyday questions in OVOS' common query --------------------------------
    def answer_question(self, utterance: str):
        """ "What is ADHD?", "why do we sleep?", "how do I explain to my child
        that it has ADHD?": a short answer with its source under it, and an
        offer to tell more (teacher-core's Answer – no learner needed). "Do I
        have ADHD?" is never answered (diagnosis.intent)."""
        best, found = 0, None
        for voc, entry in QUESTIONS.items():
            n = self._said(utterance, voc, self.lang)
            if n > best:
                best, found = n, entry
        if not found:
            return None
        key, offer, then = found
        r = self._teacher().renderer
        title = r.line("topic_" + then) if r.has("topic_" + then) else r.line("subject")
        a = Answer(title, conf=0.9).add(r.pair(key))
        names = []
        for sid in self.sources.of(key):
            name = self.sources.name(sid, r.lang)
            if name not in names:
                names.append(name)
        if names:
            a.add(r.pair("sources_said", {"sources": r.join(names)}))
        if then == "parents":
            a.offer, a.then = offer, "parents"
        else:
            a.offer, a.then, a.offer_data = offer, "talk", {"topic": r.line("topic_" + then)}
        return a

    def then_parents(self, data: dict):
        self.handle_parents(Message("brain.parents"))

    def then_talk(self, data: dict):
        """Yes to "shall we talk about it?" – a learner is asked for only now."""
        topic = (data.get("offer_data") or {}).get("topic") or ""
        self._talk(Message("brain.talk", {"topic": topic, "utterance": ""}))

    def handle_diagnosis(self, message):
        """"Do I have ADHD?", "does my child have autism?": never an answer,
        never a test – how an assessment goes, and where to ask."""
        self._say_texts("diagnosis")

    def handle_medicine(self, message):
        """Any question about medicine: ask the doctor."""
        self._say_texts("medicine")

    def _say_texts(self, prefix: str):
        r = self._teacher().renderer
        n = 1
        while r.has(f"{prefix}_{n}"):
            self._say(f"{prefix}_{n}")
            n += 1

    # ---- what a parent sees: only the topics in KEPT talked about ----------------
    def section(self, learner) -> dict:
        r = self._teacher().renderer
        done = self._covered(learner)
        topics = [{"title": r.line(f"topic_{t}"), "step": 1, "steps": 1, "full": True,
                   "last_seen": done[t].get("covered_at")} for t in KEPT if t in done]
        return {"teacher": self.teacher_id, "title": r.line("subject"), "made": int(time.time()),
                "grade": learner.get("grade"), "topics": topics}

    def handle_progress(self, message):
        learner = self._learner(ask=False)
        if not learner:
            self._say("progress_nobody")
            return
        r = self._teacher().renderer
        done = [r.line(f"topic_{t}") for t in KEPT if t in self._covered(learner)]
        if not done:
            self._say("progress_none", {"name": learner["name"]})
            return
        self._say("progress_talked", {"name": learner["name"], "topics": r.join(done)})

    def handle_panel_learners(self, message):
        r = self._teacher().renderer
        rows = []
        for name in self.progress.names():
            ln = self.progress.learner(name)
            done = [r.line(f"topic_{t}") for t in KEPT if t in self._covered(ln)]
            grade = r.line(f'grade_{ln["grade"]}') + (f' · {r.line("calm_mode_name")}' if ln.get("calm") else "")
            rows.append({"name": ln["name"], "grade": grade, "topics": ", ".join(done), "totals": ""})
        self.bus.emit(message.response({"items": rows}))

    def handle_panel_report(self, message):
        # one PDF: the same section the staff room shows – the topics talked about
        import base64
        r = self._teacher().renderer
        name = (message.data or {}).get("name")
        names = [name] if name else self.progress.names()
        learners = [ln for ln in (self.progress.learner(n) for n in names) if ln]
        data = report.staffroom_pdf([{**ln, "sections": {self.teacher_id: self.section(ln)}}
                                     for ln in learners], r)
        file = "-".join(x for x in (r.line("subject"), learners[0]["name"] if name and learners else "") if x)
        self.bus.emit(message.response({"pdf": base64.b64encode(data).decode("ascii"), "file": file or "report"}))


__all__ = ["BrainTeacherSkill", "TOPICS"]

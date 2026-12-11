"""The brain teacher: its questions, its texts and sources, its talks on a fake
bus – and the rules it must never break."""
import json
import os
import re
from os.path import dirname, join

import pytest
from ovos_bus_client.message import Message
from ovos_teacher_core.testing import check_curriculum, check_dialogs, check_engine, check_locale
from ovos_utils.fakebus import FakeBus

from ovos_skill_brain_teacher import BrainTeacherSkill
from ovos_skill_brain_teacher.engines import DIFFERENT, KEPT, MY_BRAIN, QUESTIONS, TEEN, all_engines
from ovos_skill_brain_teacher.sources import Sources

ROOT = dirname(dirname(__file__))
LOCALE = join(ROOT, "locale")
CURRICULUM = join(ROOT, "curriculum")
#: every language; Danish first, as the one the others are checked against
LANGS = ["da-DK"] + sorted(d for d in os.listdir(LOCALE) if d != "da-DK")


# ---- the engines and texts -----------------------------------------------------

@pytest.fixture(scope="module")
def engines():
    out = all_engines()
    for e in out:
        assert check_engine(e, seeds=40, curriculum=CURRICULUM) == []
    return out


def test_every_question_is_in_a_level(engines):
    for e in engines:
        used = {q for lvl in e.levels for q in lvl.params["questions"]}
        assert used == set(QUESTIONS[e.id]), e.id


def test_texts(engines):
    assert check_dialogs(engines, LOCALE, LANGS) == []
    assert check_locale(LOCALE, LANGS) == []
    assert check_curriculum(CURRICULUM, engines) == []


def test_every_choice_can_be_said_and_heard():
    for lang in LANGS:
        for qs in QUESTIONS.values():
            for pair in qs.values():
                for c in pair:
                    for ext in ("dialog", "voc"):
                        assert os.path.isfile(join(LOCALE, lang, f"opt_{c}.{ext}")), (lang, c, ext)


def _texts(lang):
    d = join(LOCALE, lang)
    for name in sorted(os.listdir(d)):
        if name.endswith(".dialog"):
            with open(join(d, name), encoding="utf-8") as f:
                for line in f:
                    yield name, line.strip()


# ---- sources: every text about health names where it comes from -----------------

HEALTH = re.compile(r"^(talk_[a-z_]+_\d|close_|step_why_|parents_\d|adults_\d|diagnosis_\d|qa_what_|qa_why_|qa_explain_)")


def test_every_text_about_health_has_a_source():
    src = Sources()
    for lang in LANGS:
        for name in os.listdir(join(LOCALE, lang)):
            key = name.rsplit(".", 1)[0]
            if name.endswith(".dialog") and HEALTH.match(key):
                assert src.of(key), f"{lang}/{name} has no source in sources.json"
    for key, ids in src.texts.items():
        assert os.path.isfile(join(LOCALE, "da-DK", key + ".dialog")), f"sources.json: no text {key}"
        for sid in ids:
            s = src.sources[sid]
            assert s["url"].startswith("https://") and s["checked"] and s["title"], sid
            for lang in LANGS:
                assert src.name(sid, lang), (sid, lang)


def test_sources_are_official():
    """Sundhedsstyrelsen, sundhed.dk – and the ABC for mental health of the
    National Institute of Public Health. Nothing else, until it is reviewed."""
    allowed = ("https://www.sst.dk/", "https://sst.dk/", "https://www.sundhed.dk/", "https://www.abcmentalsundhed.dk/")
    for sid, s in Sources().sources.items():
        assert s["url"].startswith(allowed), sid


# ---- the limits: no diagnoses, no tests, no medicine advice ------------------------

@pytest.mark.parametrize("lang,words", [
    ("da-DK", [r"\bhar du (adhd|autisme)\b", r"\ber du autist\b", r"\bdin diagnose\b", r"\bdosis\b",
               r"\bmethylphenidat\b", r"\bmelatonin\b", r"\bkur\b", r"\bhelbred(e|t)\b"]),
    ("en-US", [r"\bdo you have (adhd|autism)\b", r"\bare you autistic\b", r"\byour diagnosis\b", r"\bdose\b",
               r"\bmethylphenidate\b", r"\bmelatonin\b", r"\bcure\b"]),
])
def test_no_diagnosis_no_test_no_medicine(lang, words):
    for name, line in _texts(lang):
        for w in words:
            assert not re.search(w, line.lower()), f"{lang}/{name}: {line}"


def test_the_questions_never_ask_about_the_childs_own_brain():
    """In the diagnosis part the questions are about other children and brains
    in general – "a girl in the class", "a boy with ADHD" – never "you". (Being
    a good friend talks to the child about a friend: "you and a friend with
    autism" – that is the friend's brain, not the child's.)"""
    for lang, you in (("da-DK", r"\b(du|dig|din|dit|dine)\b"), ("en-US", r"\b(you|your)\b")):
        for topic in [t for t in DIFFERENT if t != "friends"] + ["teen_diagnoses", "teen_help"]:
            for q in QUESTIONS[topic]:
                with open(join(LOCALE, lang, f"q_{q}.dialog"), encoding="utf-8") as f:
                    text = f.read().lower()
                assert not re.search(you, re.sub(r"(tror|siger) du|do you (think|say)", "", text)), \
                    f"{lang}/q_{q}: {text}"


@pytest.mark.parametrize("lang,parents,feel_safe", [
    ("da-DK", r"\b(mor|far)\b", "hvis du er tryg ved dem"),
    ("en-US", r"\b(mum|dad|mom)\b", "if you feel safe with them"),
])
def test_parents_are_never_taken_for_the_safe_grownups(lang, parents, feel_safe):
    """Talking to a child, mum or dad are named only as "if you feel safe with them"."""
    for name, line in _texts(lang):
        if name.startswith(("parents", "diagnosis", "medicine")):
            continue                         # these are for grown-ups
        if re.search(parents, line.lower()):
            assert feel_safe in line.lower(), f"{lang}/{name}: {line}"


def test_every_text_is_marked_in_review_json():
    with open(join(ROOT, "review.json"), encoding="utf-8") as f:
        review = json.load(f)
    for lang in LANGS:
        files = set(os.listdir(join(LOCALE, lang)))
        assert files == set(review[lang]), f"{lang}: review.json and locale/ differ"
        for name, state in review[lang].items():
            assert set(state) == {"reviewed", "by", "date"}, name
            if state["reviewed"]:
                assert state["by"] and state["date"], f"{lang}/{name}: reviewed by whom, when?"


# ---- the skill on a fake bus -------------------------------------------------------

@pytest.fixture
def skill(tmp_path):
    BrainTeacherSkill.__del__ = lambda self: None
    s = BrainTeacherSkill(bus=FakeBus(), skill_id="ovos-skill-brain-teacher.test")
    s.settings["learners_file"] = str(tmp_path / "learners.json")
    s.initialize()
    s.said, s.answers, s.boards = [], [], []
    s.speak = lambda text, *a, **k: s.said.append(text)
    s.say = lambda text, *a, **k: s.said.append(text)
    s.show_board = lambda board: s.boards.append(board)

    def get_response(dialog=None, *a, **k):
        s.said.append(dialog)
        return s.answers.pop(0) if s.answers else None
    s.get_response = get_response
    s.wait_for_answer = lambda: s.answers.pop(0) if s.answers else None
    s.gui = None
    yield s
    s.shutdown()


def lang(monkeypatch, value, country="DK"):
    loc = {"city": {"name": "København", "state": {"code": "84", "country": {"code": country}}}} if country else {}
    monkeypatch.setattr(BrainTeacherSkill, "lang", property(lambda self: value))
    monkeypatch.setattr(BrainTeacherSkill, "location", property(lambda self: loc))


def _talk(skill, topic, answers):
    skill.answers = list(answers)
    skill.handle_lesson(Message("x", {"utterance": f"lær mig om {topic}", "topic": topic}))
    return " ".join(t for t in skill.said if t)


def _raw(tmp_path):
    with open(tmp_path / "learners.json", encoding="utf-8") as f:
        return f.read()


def test_a_danish_talk_about_sleep(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    text = _talk(skill, "søvn", ["jeg hedder Sofie", "jeg er otte år", "den første", "den anden", "ved ikke"])
    assert "Sofie" in text and "9 til 11 timer" in text
    assert "Det, jeg har fortalt, kommer fra Sundhedsstyrelsen" in text
    assert "forkert" not in text.replace("ingen, der svarer forkert", "").lower()     # nobody is wrong
    # every sentence about health had its source on the screen while it was said
    sourced = [b for b in skill.boards if b and b.get("source")]
    assert sourced and all(c["url"].startswith("https://") for b in sourced for c in b["source"])
    assert any("Kilde: Sundhedsstyrelsen" in b["lines"] for b in sourced)
    assert all(b["lines"][0] == "Ikke gennemset af fagfolk endnu" for b in skill.boards if b and b.get("lines"))


def test_only_me_and_my_brain_is_kept_never_the_answers(skill, monkeypatch, tmp_path):
    lang(monkeypatch, "da-DK")
    _talk(skill, "følelser", ["jeg hedder Sofie", "jeg er otte år", "den første", "ved ikke"])
    data = json.loads(_raw(tmp_path))
    mine = data["learners"]["sofie"]["teachers"]["brain"]
    assert list(mine) == ["feelings"] and list(mine["feelings"]) == ["covered_at"]
    for said in ("første", "ved ikke", "breathe_tell", "right", "mistakes", "tried"):
        assert said not in json.dumps(mine), said


@pytest.mark.parametrize("topic", ["autisme", "ADHD", "hvad der hjælper", "at være en god ven"])
def test_the_diagnosis_part_is_kept_nowhere(skill, monkeypatch, tmp_path, topic):
    """Not even that it was talked about: nothing in the learner, the
    overview, the staff room section or the PDF."""
    lang(monkeypatch, "da-DK")
    text = _talk(skill, topic, ["jeg hedder Ida", "jeg er ni år"] + ["den første"] * 3)
    assert "Tak" in text                                 # the talk went all the way through
    raw = _raw(tmp_path).lower()
    for word in ("autism", "adhd", "helps", "friends", "autisme", "hjælper", "ven"):
        assert word not in raw, word
    learner = skill.progress.learner()
    assert skill.section(learner)["topics"] == []


def test_a_talk_stopped_half_way_is_not_counted(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    _talk(skill, "søvn", ["jeg hedder Ida", "jeg er syv år", "den første", "stop"])
    assert not skill.progress.learner().get("teachers", {}).get("brain")


def test_the_next_topic_is_from_me_and_my_brain(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    learner = skill.progress.add("emil", "g1")
    assert skill.choose(learner)[0] == "brain"
    for t in MY_BRAIN[:-1]:
        skill.covered(learner, t)
    assert skill.choose(learner)[0] == "different"
    skill.covered(learner, "different")
    assert skill.choose(learner)[0] == "brain"           # never the diagnosis part by itself


def test_the_choices_are_heard(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    p = skill.engines["helps"].problem("whose_fault")
    reader = skill._teacher().reader
    assert reader.read("nej det er ikke nogens skyld", p) == ("answer", "nobodys_fault")
    assert reader.read("stop", p) == ("command", "stop")
    s = skill.engines["sleep"].problem("screen_bed")
    assert skill.parse_answer("en rolig stund uden skærm", s, "da-DK") == "calm_no_screen"
    assert skill.parse_answer("den første", s, "da-DK") == s.choices[0]
    lang(monkeypatch, "en-US")
    assert skill.parse_answer("a quiet place", skill.engines["autism"].problem("noise_ears"), "en-US") == "quiet_place"


@pytest.mark.parametrize("lang_,said,expect", [
    ("da-DK", "har jeg adhd", "Det kan jeg ikke svare på"),
    ("en-US", "do i have autism", "I can't answer that"),
])
def test_do_i_have_adhd_gets_no_answer_only_the_way(skill, monkeypatch, lang_, said, expect):
    lang(monkeypatch, lang_)
    skill.handle_diagnosis(Message("x", {"utterance": said}))
    text = " ".join(skill.said)
    assert expect in text and ("PPR" in text or "psychology" in text)
    assert not skill.progress.names()                     # nobody was asked who they are


def test_medicine_goes_to_the_doctor(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    skill.handle_medicine(Message("x", {"utterance": "skal mit barn have medicin"}))
    assert "lægen" in " ".join(skill.said)


def test_the_parents_part(skill, monkeypatch, tmp_path):
    lang(monkeypatch, "da-DK")
    skill.handle_parents(Message("x", {"utterance": "fortæl mig om autisme og adhd som forælder"}))
    text = " ".join(skill.said)
    assert "ikke gennemset af fagfolk" in text and "erstatter hverken en læge" in text
    assert "sukker" in text and "forældretræning" in text.lower()
    assert not skill.progress.names()                     # no learner is asked for, nothing kept
    assert not os.path.exists(tmp_path / "learners.json") or "brain" not in _raw(tmp_path)


def test_something_serious_goes_to_the_safety_layer(skill, monkeypatch, tmp_path):
    """A child who tells something serious in a talk about feelings: teacher-core
    takes over, the talk stops – not counted, no goodbye – and nothing is kept."""
    lang(monkeypatch, "da-DK")
    text = _talk(skill, "følelser", ["jeg hedder Ida", "jeg er syv år", "min far slår mig"])
    assert "1 1 6, 1 1 1" in text and "Tak for snakken" not in text and "Tak, fordi du lyttede" not in text
    assert not skill.progress.learner().get("teachers", {}).get("brain")
    assert "slår" not in _raw(tmp_path)


def test_calm_mode(skill, monkeypatch, tmp_path):
    """Calm mode, set by a parent without a diagnosis: the plan first and on the
    screen, short lines, how many are left – and still only the topic kept."""
    lang(monkeypatch, "da-DK")
    learner = skill.progress.add("Ida", "g2")
    skill.progress.set_calm(learner, True)
    skill.progress.save()
    text = _talk(skill, "søvn", ["den første", "den anden", "ved ikke"])
    assert "Nu: søvn." in text and "Først: jeg fortæller om søvn." in text and "Så: 3 spørgsmål." in text
    assert "To mere. Så stopper vi." in text and "Den sidste. Så stopper vi." in text
    plans = [b["plan"] for b in skill.boards if b and b.get("plan")]
    assert plans and plans[0]["steps"] == ["Lyt", "Spørgsmål", "Færdig"]
    data = json.loads(_raw(tmp_path))["learners"]["ida"]
    assert data["calm"] is True and list(data["teachers"]["brain"]) == ["sleep"]


def test_i_need_a_break_is_a_break_but_a_little_break_is_a_choice(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    p = skill.engines["breaks"].problem("long_sitting")
    reader = skill._teacher().reader
    assert reader.read("en lille pause", p) == ("answer", "move_break")
    assert reader.read("jeg har brug for en pause", p) == ("command", "pause")


def test_only_kept_topics_are_ever_kept():
    assert set(KEPT) == set(MY_BRAIN) | {"teen_brain"}
    assert not set(KEPT) & (set(DIFFERENT) | {"teen_diagnoses", "teen_help"})


def test_a_teenager_gets_the_teenagers_talk_and_only_puberty_is_kept(skill, monkeypatch, tmp_path):
    lang(monkeypatch, "da-DK")
    skill.progress.add("Noah", "g8")
    skill.progress.save()
    text = _talk(skill, "ADHD", ["den første", "den anden"])
    assert "autisme og ADHD for unge" in text and "Om du vil fortælle andre om det, er dit eget valg" in text
    skill.said = []
    text = _talk(skill, "søvn", ["den første", "den anden"])
    assert "8 til 10 timer" in text
    data = json.loads(_raw(tmp_path))["learners"]["noah"]
    assert list(data["teachers"]["brain"]) == ["teen_brain"]
    assert skill.choose(data)[0] == "teen_brain"


def test_the_adults_part(skill, monkeypatch, tmp_path):
    lang(monkeypatch, "da-DK")
    skill.handle_adults(Message("x", {"utterance": "jeg er voksen med adhd"}))
    text = " ".join(skill.said)
    assert "sent" in text and "psykiater" in text and "Autismeforeningen" in text
    assert not skill.progress.names()


@pytest.mark.parametrize("lang_,said,key", [
    ("da-DK", "hvad er adhd egentlig", "qa_what_adhd"),
    ("da-DK", "hvorfor skal man sove", "qa_why_sleep"),
    ("da-DK", "hvordan forklarer jeg mit barn at det har autisme", "qa_explain_child"),
    ("en-US", "what is autism", "qa_what_autism"),
])
def test_everyday_questions(skill, monkeypatch, lang_, said, key):
    lang(monkeypatch, lang_)
    qa = skill.answer_question(said)
    assert qa and qa.lines[0][0] == skill._teacher().renderer.line(key) and qa.conf >= 0.9
    assert len(qa.lines) == 2 and qa.lines[1][1]            # where it comes from, under it
    assert skill.answer_question("hvad er klokken") is None


def test_every_language_has_its_source_names():
    src = Sources()
    for sid in src.sources:
        for lang_ in LANGS:
            assert src.name(sid, lang_), (sid, lang_)


def test_yes_after_an_answer_starts_the_talk(skill, monkeypatch):
    """teacher-core's Answer: "shall we talk about it?" – then_talk, the same from common query and an intent."""
    monkeypatch.setattr(BrainTeacherSkill, "lang", property(lambda self: "da-DK"))
    talked, parents = [], []
    skill._talk = lambda message: talked.append(message.data["topic"])
    skill.handle_parents = lambda message: parents.append(True)
    skill.show_board = lambda b: None
    skill.ask_yesno = lambda *a, **k: "yes"
    skill.say_answer(skill.answer_question("hvad er adhd"))
    assert talked == [skill._teacher().renderer.line("topic_adhd")]
    skill.say_answer(skill.answer_question("hvordan forklarer jeg mit barn at det har adhd"))
    assert parents == [True]


def test_answers_are_calm_for_a_calm_learner(skill, monkeypatch):
    """teacher-core 0.1.0a48 (emkay-voice/ovos-teacher-core#64): an answer is built calm –
    calm_<key> where there is one, always the same words – for whoever is learning now."""
    monkeypatch.setattr(BrainTeacherSkill, "lang", property(lambda self: "da-DK"))
    assert skill._teacher().renderer.calm is False
    ida = skill.progress.add("ida", "g2")
    skill.progress.set_calm(ida, True)
    skill.progress.save()
    assert skill._teacher().renderer.calm is True
    assert skill.answer_question("hvad er adhd").said == skill.answer_question("hvad er adhd").said

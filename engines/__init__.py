"""The brain teacher's engines: small "what do you think?" questions, and the
teacher explains.

Every question is written by hand and read through before it is used – none
are made up on the fly. An engine knows only ids ("screen_bed",
"calm_no_screen"); the words are in ``locale/``, each with its source in
``sources.json``. The answer is what the sources say. The other choice is
never called a mistake: the teacher says kindly what the sources say
(``why_<question>``), whatever the child chose.

The questions are about brains in general, and about other children – never
about the child's own brain. There is no question that could work as a test
of the child.

Nothing the child chooses is kept anywhere – only that a topic from "Me and
my brain" was talked about (see the skill).
"""
from ovos_teacher_core.engine import BOTH, CHOICE, Engine, Param, Problem, Step

#: topic -> question -> (what the sources say, the other choice)
QUESTIONS = {
    # "Me and my brain", for every child
    "brain": {
        "heart_asleep": ("brain", "tummy"),
        "memories_feelings": ("in_brain", "in_toes"),
    },
    "sleep": {
        "how_long": ("ten_hours", "five_hours"),
        "screen_bed": ("calm_no_screen", "video_in_bed"),
        "same_time": ("same_time", "any_time"),
    },
    "breaks": {
        "move_daily": ("one_hour", "five_minutes"),
        "long_sitting": ("move_break", "sit_longer"),
    },
    "feelings": {
        "scared_ok": ("ok", "not_ok"),
        "big_anger": ("breathe_tell", "keep_inside"),
    },
    "different": {
        "drawing_maths": ("just_different", "one_better"),
    },
    # "When the brain works a little differently"
    "autism": {
        "noise_ears": ("quiet_place", "pull_yourself_together"),
        "plan_change": ("tell_early", "surprise"),
    },
    "adhd": {
        "sit_still": ("brain_works_differently", "naughty"),
        "homework": ("small_steps", "all_at_once"),
    },
    "helps": {
        "whose_fault": ("nobodys_fault", "someones_fault"),     # said "yes" first: see FIXED_ORDER
        "who_to_tell": ("safe_grownup", "nobody"),
    },
    # for siblings and classmates: being a good friend
    "friends": {
        "friend_change": ("say_early", "just_change"),
        "friend_noise": ("quiet_together", "shout_louder"),
    },
    # teenagers (about 13–17)
    "teen_brain": {
        "teen_sleep": ("eight_ten_hours", "five_six_hours"),
        "teen_say_no": ("say_no", "do_like_others"),
    },
    "teen_diagnoses": {
        "teen_quiet_inside": ("yes_can", "no_cannot"),
        "teen_looks": ("differs", "same_for_all"),
    },
    "teen_help": {
        "teen_who_decides": ("specialist", "online_test"),
        "teen_first_step": ("talk_to_someone", "guess_alone"),
    },
}

#: the parts, in the order they are taught
MY_BRAIN = ["brain", "sleep", "breaks", "feelings", "different"]
DIFFERENT = ["autism", "adhd", "helps", "friends"]
TEEN = ["teen_brain", "teen_diagnoses", "teen_help"]
TOPICS = MY_BRAIN + DIFFERENT + TEEN

#: the only topics ever kept as "talked about" – nothing about a diagnosis
KEPT = MY_BRAIN + ["teen_brain"]

#: (grade_from, grade_to) – the rest are for about 6–12 years (g1–g6)
GRADES = {topic: ("g7", "g10") for topic in TEEN}

#: yes or no: the two choices are always said in this order, yes first
FIXED_ORDER = {"same_time", "scared_ok", "whose_fault", "teen_quiet_inside"}

#: the "yes" choices of the yes-or-no questions
YES = {"same_time", "ok", "someones_fault", "yes_can"}


class Questions(Engine):
    """One topic's questions. ``id`` is the topic."""
    grade_from, grade_to = "g1", "g6"
    voice_fit = BOTH          # it works by voice; the screen writes it too
    levels = []               # from curriculum/levels/<topic>.yaml

    def __init__(self, topic: str):
        self.id = topic
        self.grade_from, self.grade_to = GRADES.get(topic, ("g1", "g6"))
        self.params = [Param("questions", "list", choices=list(QUESTIONS[topic]))]

    def make(self, params, rng):
        return self.problem(rng.choice(params["questions"]), rng)

    def problem(self, question: str, rng=None) -> Problem:
        right, other = QUESTIONS[self.id][question]
        choices = [right, other]
        if question in FIXED_ORDER:
            choices.sort(key=lambda c: c not in YES)
        elif rng is not None and rng.random() < 0.5:
            choices.reverse()       # the answer is not always the first one
        return Problem(question=question, answer=right, kind=CHOICE, choices=choices,
                       data={"question": question, "first": choices[0], "second": choices[1],
                             "answer": right},
                       display="",
                       steps=[Step("why_" + question)],
                       hints=[Step("hint_" + self.id)])


def all_engines():
    return [Questions(topic) for topic in TOPICS]

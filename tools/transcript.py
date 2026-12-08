"""Print a talk as it is said – for reading the texts through, and for
reviewers who would rather read than listen. Each sentence is followed by
the source written under it on the screen.

    python tools/transcript.py da-DK søvn "Sofie" "8 år" "den første" "en rolig stund" …
    python tools/transcript.py da-DK forældre

The answers after the topic are what the child says, in order (name and age
first, as no learner is known yet). "forældre"/"parents" prints the part for
parents. Nothing is kept: the learners file is a temporary one.
"""
import sys
import tempfile
from os.path import join

from ovos_bus_client.message import Message
from ovos_utils.fakebus import FakeBus

from ovos_skill_brain_teacher import BrainTeacherSkill


def transcript(lang, topic, answers):
    BrainTeacherSkill.__del__ = lambda self: None
    BrainTeacherSkill.lang = property(lambda self: lang)
    BrainTeacherSkill.location = property(lambda self: {})
    s = BrainTeacherSkill(bus=FakeBus(), skill_id="ovos-skill-brain-teacher.transcript")
    s.settings["learners_file"] = join(tempfile.mkdtemp(), "learners.json")
    s.initialize()
    out, queue = [], list(answers)

    def heard():
        said = queue.pop(0) if queue else None
        out.append(f"    > {said}" if said is not None else "    > (quiet)")
        return said

    pending = []

    def show(board):                     # shown while the next line is said
        pending[:] = [board["source"]] if board and board.get("source") else []

    def say(text, *a, **k):
        out.append(text)
        for src in pending:
            out.append("      [" + "; ".join(f'{c["name"]}: {c["title"]}' for c in src) + "]")
        pending.clear()

    s.say = say
    s.speak = s.say
    s.get_response = lambda dialog=None, *a, **k: (out.append(dialog), heard())[1]
    s.wait_for_answer = heard
    s.gui = None
    s.show_board = show
    if topic in ("forældre", "parents"):
        s.handle_parents(Message("x", {"utterance": topic}))
    else:
        s.handle_lesson(Message("x", {"utterance": topic, "topic": topic}))
    s.shutdown()
    return out


if __name__ == "__main__":
    lang, topic, *answers = sys.argv[1:]
    print("\n".join(transcript(lang, topic, answers)))

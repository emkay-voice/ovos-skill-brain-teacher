# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-brain-teacher/main/icon.png' card_color='#1E2735' width='50' height='50' style='vertical-align:bottom'/> Brain teacher

> **Alpha, not reviewed** – none of the texts have been read through by
> professionals or patient organisations yet, and twelve of the fourteen
> languages are machine translated. It is out as an alpha, marked as not
> reviewed here, in the control panel and in the Emkay store: try it together
> with the child, and read [the guide](https://github.com/emkay-voice/ovos-skill-brain-teacher/blob/main/docs/guide/README.md) first. See
> [Review](#review).

*Me and my brain*, by voice. For every child (about 6–12 years): what the
brain does, sleep, breaks and moving, feelings, and that all brains are
different. Then *when the brain works a little differently*: autism and ADHD
at a child's level, strengths, what helps, a grown-up you feel safe with, and
being a good friend (for siblings and classmates). Teenagers (about 13–17) get
the brain in puberty, autism and ADHD, and assessment and help. And short
parts for parents and for adults with their own diagnosis, and short answers
to everyday questions ("what is ADHD?"). Short, calm talks with small *what do you
think?* questions – nobody is ever wrong. Made for
[Emkay](https://github.com/emkay-voice/emkay), works on any
[OpenVoiceOS](https://openvoiceos.org).

It is about **all brains**, not only diagnoses, so a child using it isn't
labelled by it – and it makes sense for siblings and classmates too. It is
not brain training and has nothing to do with IQ.

It is built on [ovos-teacher-core](https://github.com/emkay-voice/ovos-teacher-core),
the shared library behind Emkay's teachers, as a partner to the body teacher.

[![Build](https://github.com/emkay-voice/ovos-skill-brain-teacher/actions/workflows/publish.yml/badge.svg)](https://github.com/emkay-voice/ovos-skill-brain-teacher/actions/workflows/publish.yml)

## Examples

- "Teach me about my brain" – the first *Me and my brain* topic not talked about yet
- "Tell me about sleep", "let's talk about feelings", "tell me about ADHD", "tell me about autism"
- "Lær mig om min hjerne", "fortæl mig om søvn", "fortæl mig om ADHD"
- "Tell me about autism and ADHD as a parent" – the part for parents
- "Tell me about ADHD in adults", "I got a late diagnosis" – the part for adults
- "What is autism?", "why do we sleep?", "how do I explain to my child that it has ADHD?" – a short answer with its source, in OVOS' common query
- "Do I have ADHD?" – how an assessment goes and where to ask; never an answer
- "Which topics have we talked about in the brain teacher?"
- "It's Sofie's turn"
- During a talk: "hint", "say it again", "I don't know", "I need a break", "stop"

## The topics

| Part | Topic | What it says |
|---|---|---|
| Me and my brain | What the brain does | The body's control centre; sensing, thinking, moving; memories and feelings; breathing and heartbeat by itself |
| | Sleep | Rest for body and brain; 9–11 hours for 6–13-year-olds; regular times, no screen before bed |
| | Breaks and moving | Switch between sitting and moving; at least an hour a day; still breaks matter too |
| | Feelings | All feelings belong; you feel them in the body; fear is a warning; breathe and don't be alone with it |
| | All brains are different | Good at some things, harder with others; not your fault, not ill or wrong |
| When the brain works a little differently | Autism | Born with it; very different people; strong interests; senses; predictable days help |
| | ADHD | Born with it, runs in families; attention, sitting still, waiting; not naughtiness; structure, small pieces, breaks |
| | What helps | Strengths; a plan with pictures; breaks and quiet places; tell a grown-up you feel safe with |
| | Being a good friend | For siblings and classmates: quiet places, saying changes in good time, not naughtiness, everyone's strengths |
| Teenagers (13–17) | The brain in puberty | Mood swings are normal and get better; impulses; saying no; 8–10 hours' sleep; moving |
| | Autism and ADHD | Born with it; different in different people; inner restlessness; late diagnoses; whether to tell others is your choice |
| | Assessment and help | Who to talk to; how an assessment goes; only a specialist diagnoses, not a test online; what help is |
| For adults | | Late diagnoses; ADHD with age; psychoeducation and involving your family; what you can do yourself; where to get help; patient organisations |
| For parents | | What the diagnoses are; where to ask (school, PPR, your doctor); psychoeducation and parent training; structure; myths about diet; patient organisations |

## The limits

- **No diagnoses and no tests.** The questions are about brains in general
  and about other children ("a girl in the class covers her ears") – never
  about the child's own brain. A test checks it. "Do I have ADHD?" gets how an
  assessment goes and where to ask – school, PPR, your own doctor, and that
  only a specialist makes the diagnosis.
- **No advice on medicine** – only "ask the doctor". No cures.
- **A diagnosis is never stored.** Only *topic talked about* is kept, and only
  for the five *Me and my brain* topics and *the brain in puberty*. That
  autism, ADHD, *what helps*, *being a good friend* or *assessment and help*
  was talked about is kept nowhere – not in the learner, the control panel,
  the staff room, a PDF or a sync. A test checks it.
- **Respectful language**, about both strengths and difficulties. Talking to a
  child, mum and dad are named only "if you feel safe with them".
- **When a child tells something serious**, teacher-core's shared safety layer
  takes over ([docs/safety.md](https://github.com/emkay-voice/ovos-teacher-core/blob/main/docs/safety.md)):
  calm and kind, a grown-up, the helpline, and the talk stops – not counted,
  nothing kept.

## Sources

Every text that says something about health names its source in
[sources.json](https://github.com/emkay-voice/ovos-skill-brain-teacher/blob/main/sources.json), with the day it was last checked: the Danish
Health Authority's (Sundhedsstyrelsen) national clinical guidelines and
recommendations, sundhed.dk's Patienthåndbogen, the newest Danish clinical
guideline on ADHD in children (DMPG ADHD, November 2026), and ABC for mental
health (National Institute of Public Health). While a sentence is said, its
source is written under it on the screen, and the sources are said once at
the end of a talk. A test checks that no text about health is without one.

The translations use the same Danish sources for now; other countries' sources
come with each language's review.

## Review

Every text is in [review.json](https://github.com/emkay-voice/ovos-skill-brain-teacher/blob/main/review.json), marked as not reviewed, and the
screen says so on every talk. A text counts as reviewed when it has a reviewer
and a date. Until every text in every language is reviewed, only alphas go
out (v0.1.0a1, …) – the workflow's `reviewed` job refuses anything else – and
the README, the control panel and the Emkay store say it isn't reviewed. I'd
like professionals and the patient
organisations (ADHD-foreningen, the autism associations) to read them through.

`python tools/transcript.py da-DK søvn "Sofie" "8 år" "den første" …` prints
a whole talk as it is said, with each sentence's source, and
`python tools/transcript.py da-DK forældre` the part for parents.

## A guide for parents, pedagogues and reviewers

[docs/guide](https://github.com/emkay-voice/ovos-skill-brain-teacher/blob/main/docs/guide/README.md), in Danish and English, also as PDFs: what the teacher is and isn't, how a talk goes and calm mode, the limits, safety and privacy, every talk with each sentence and its source, the parts for grown-ups, the sources, and a review sheet with one line per text. It is what goes to the professionals and patient organisations who review the texts. Most of it is made from the teacher itself by `tools/make_guide.py` (`--pdf` needs `pip install markdown weasyprint`).

## Calm mode

Calm mode comes from teacher-core ([docs/calm.md](https://github.com/emkay-voice/ovos-teacher-core/blob/main/docs/calm.md)):
a parent turns it on per learner in the control panel, stored as a plain
`"calm": true` – no label, no reason, no diagnosis. In a talk it says the plan
first ("First: I tell you about sleep. Then: 3 questions. Then we are done.")
and shows it on the screen, uses the same short words each time, says how
many questions are left, and gives more time to answer. "I need a break"
always works – and "a little break where you move" is still an answer in the
talk about breaks.

## Without the control panel

The settings are in `~/.config/mycroft/skills/ovos-skill-brain-teacher.emkay-voice/settings.json`:

| Setting | Default | What it does |
|---|---|---|
| `practice_count` | `6` | Questions or problems per lesson, 3–20 |
| `explain` | `"normal"` | `"normal"`: a level the learner already knows starts with one done together. `"short"`: straight to practice |
| `answer_seconds` | `60` | How long the teacher waits for an answer before asking again, 20–300 seconds |
| `answer_questions` | `true` | Answer questions about the subject when they're asked of the assistant, before Wikipedia and others, and offer to show more |
| `show_board` | `true` | Write on the screen while the teacher talks |
| `demo_pause` | `2` | "Show me all the examples": the pause between them, in seconds |
| `learners_file` | not set | Another file for the learners and their progress than the one all the teachers share |

For example, shorter lessons, and more time to think:

```json
{
  "practice_count": 4,
  "answer_seconds": 120
}
```

OpenVoiceOS makes the file the first time the skill runs: add your lines inside its `{ }` and keep
the rest. Changes work from the next lesson; restart OpenVoiceOS after changing `learners_file`.

## Languages

All 14 Emkay languages: ca-ES, da-DK, de-DE, en-US, es-ES, eu-ES, fr-FR,
gl-ES, it-IT, nb-NO, nl-NL, pt-BR, pt-PT and sv-SE. Danish is the original
and English is written alongside it; the other twelve are machine translated
and, like everything else here, not reviewed. They still rest on the Danish
sources and say so ("the Danish health authority"), and the Danish patient
organisations keep their Danish names. Each language gets its own country's
sources and organisations when it is reviewed – until then they go out only
in the alpha, marked as not reviewed. Corrections go through OVOS Localize like every
other skill.

## Category
**Education**

## Tags
#education #teacher #family #brain #autism #adhd

## Questions and ideas

Ask, share an idea or show what you made in [Teachers](https://github.com/orgs/emkay-voice/discussions/categories/teachers) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-brain-teacher/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.

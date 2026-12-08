"""Write the guide for parents, pedagogues and reviewers – docs/guide/ – from
the brain teacher itself, in Danish and English.

    python tools/make_guide.py            # the Markdown
    python tools/make_guide.py --pdf      # and the PDFs (pip install markdown weasyprint)

Every talk with each sentence and its source, the questions with their two
choices, what the sources say and what the teacher explains, the parts for
parents and for adults, the everyday answers, the sources, and a review sheet
are taken from locale/, sources.json, review.json and the engines – so the
guide says what the teacher really says. The chapters told in words (what it
is, how a talk goes, the limits, how to review) are the hand-written files
00-… to 03-… in docs/guide/<da|en>/; this script leaves those alone.
"""
import argparse
import json
import os
import re
import shutil
import sys
from os.path import dirname, join

ROOT = dirname(dirname(os.path.abspath(__file__)))
GUIDE = join(ROOT, "docs", "guide")
sys.path.insert(0, ROOT)

from engines import DIFFERENT, KEPT, MY_BRAIN, QUESTIONS, TEEN   # noqa: E402

LANGS = {"da": "da-DK", "en": "en-US"}
SOURCES = json.load(open(join(ROOT, "sources.json"), encoding="utf-8"))
REVIEW = json.load(open(join(ROOT, "review.json"), encoding="utf-8"))

WORDS = {
    "da": {
        "title": "Hjernelæreren – en vejledning",
        "talks": "Samtalerne",
        "talks_intro": "Hver samtale er ét emne: et par rolige sætninger, nogle små »hvad tror du?«-spørgsmål og en afslutning. "
                       "Herunder står alt, hvad læreren siger, i den rækkefølge det siges, med kilden under hver sætning – "
                       "sådan som den også står på skærmen.",
        "parts": {"my_brain": "Mig og min hjerne (ca. 6–12 år)",
                  "different": "Når hjernen virker lidt anderledes (ca. 6–12 år)",
                  "teen": "For unge (ca. 13–17 år)"},
        "kept": "Gemmes som »gennemgået«",
        "not_kept": "Gemmes ingen steder",
        "yes": "ja", "no": "nej",
        "talk": "Læreren fortæller",
        "values": "Uden kilde – det er barnets eget valg",
        "questions": "Spørgsmålene",
        "questions_intro": "Spørgsmålene handler om hjerner i almindelighed og om andre børn – aldrig om barnets egen hjerne. "
                           "Ingen svarer forkert: uanset hvad barnet vælger, fortæller læreren venligt, hvad kilderne siger.",
        "choices": "Valgmuligheder",
        "says": "hvad kilderne siger",
        "explains": "Læreren forklarer",
        "hint": "Hvis barnet beder om et hint",
        "close": "Til sidst",
        "source": "Kilde",
        "no_source": "ingen kilde – samtalens egne ord",
        "grown_ups": "Til de voksne",
        "parents": "Til forældre",
        "parents_ask": "Sig fx »fortæl om autisme og ADHD som forælder«.",
        "adults": "Til voksne med egen diagnose",
        "adults_ask": "Sig fx »jeg er voksen med ADHD« eller »fortæl om sen diagnose«.",
        "diagnosis": "Når nogen spørger »har jeg ADHD?«",
        "diagnosis_ask": "Fx »har jeg autisme?«, »test mig for ADHD«, »mit barn har ADHD«. Læreren stiller ingen diagnose og har ingen test – den fortæller, hvordan en udredning foregår:",
        "medicine": "Når nogen spørger om medicin",
        "medicine_ask": "Fx »hvilken medicin skal mit barn have?«. Læreren giver ingen medicinråd:",
        "everyday": "Svar i hverdagen",
        "everyday_ask": "Spørgsmål, som assistenten kan få når som helst – læreren svarer kort, med kilden, og tilbyder at fortælle mere.",
        "qa": {"qa_what_autism": "»Hvad er autisme?«", "qa_what_adhd": "»Hvad er ADHD?«",
               "qa_why_sleep": "»Hvorfor skal man sove?«", "qa_explain_child": "»Hvordan forklarer jeg mit barn det?«"},
        "sources": "Kilderne",
        "sources_intro": "Alle tekster om helbred bygger på disse officielle danske kilder. »Tjekket« er den dag, kilden sidst er læst igennem.",
        "checked": "tjekket",
        "used_by": "Bruges i",
        "review": "Gennemsynsark",
        "review_intro": "Én linje pr. tekst. En tekst er gennemset, når den har en gennemser og en dato i review.json. "
                        "Skriv gerne rettelser i bemærkningsfeltet.",
        "cols": ["Tekst", "Hvad der siges", "Kilde", "Gennemset", "Bemærkning"],
        "reviewed_yes": "ja", "reviewed_no": "ikke endnu",
        "readme_lead": "Hele vejledningen som PDF",
        "readme_chapters": [("00-introduktion.md", "Introduktion – hvad den er, og hvad den ikke er"),
                            ("01-saadan-gaar-en-samtale.md", "Sådan går en samtale – og rolig tilstand"),
                            ("02-graenser-og-privatliv.md", "Grænserne, sikkerheden og privatlivet"),
                            ("03-til-gennemsynet.md", "Til jer, der gennemser teksterne"),
                            ("10-samtalerne.md", "Samtalerne – hver sætning med sin kilde"),
                            ("11-til-de-voksne.md", "Til de voksne – forældre, voksne og hverdagens spørgsmål"),
                            ("12-kilderne.md", "Kilderne"),
                            ("13-gennemsynsark.md", "Gennemsynsark")],
        "files": {"talks": "10-samtalerne.md", "grown": "11-til-de-voksne.md", "sources": "12-kilderne.md",
                  "review": "13-gennemsynsark.md"},
        "pdf": "hjernelaereren-vejledning.pdf",
        "generated": "Denne side er lavet ud fra læreren selv af tools/make_guide.py. Ret ikke her – ret i locale/ og sources.json.",
    },
    "en": {
        "title": "The Brain Teacher – a guide",
        "talks": "The talks",
        "talks_intro": "Each talk is one topic: a few calm sentences, some small \"what do you think?\" questions and a close. "
                       "Below is everything the teacher says, in the order it is said, with the source under each sentence – "
                       "as it is also written on the screen.",
        "parts": {"my_brain": "Me and my brain (about 6–12)",
                  "different": "When the brain works a little differently (about 6–12)",
                  "teen": "For teenagers (about 13–17)"},
        "kept": "Kept as \"talked about\"",
        "not_kept": "Kept nowhere",
        "yes": "yes", "no": "no",
        "talk": "The teacher tells",
        "values": "No source – this is the child's own choice",
        "questions": "The questions",
        "questions_intro": "The questions are about brains in general and about other children – never about the child's own brain. "
                           "Nobody answers wrong: whatever the child chooses, the teacher kindly says what the sources say.",
        "choices": "Choices",
        "says": "what the sources say",
        "explains": "The teacher explains",
        "hint": "If the child asks for a hint",
        "close": "To finish",
        "source": "Source",
        "no_source": "no source – the talk's own words",
        "grown_ups": "For the grown-ups",
        "parents": "For parents",
        "parents_ask": "Say e.g. \"tell me about autism and ADHD as a parent\".",
        "adults": "For adults with their own diagnosis",
        "adults_ask": "Say e.g. \"I'm an adult with ADHD\" or \"tell me about a late diagnosis\".",
        "diagnosis": "When someone asks \"do I have ADHD?\"",
        "diagnosis_ask": "E.g. \"do I have autism?\", \"test me for ADHD\", \"my child has ADHD\". The teacher makes no diagnosis and has no test – it tells how an assessment goes:",
        "medicine": "When someone asks about medicine",
        "medicine_ask": "E.g. \"which medicine should my child take?\". The teacher gives no advice on medicine:",
        "everyday": "Everyday answers",
        "everyday_ask": "Questions the assistant can get at any time – the teacher answers briefly, with the source, and offers to tell more.",
        "qa": {"qa_what_autism": "\"What is autism?\"", "qa_what_adhd": "\"What is ADHD?\"",
               "qa_why_sleep": "\"Why do we sleep?\"", "qa_explain_child": "\"How do I explain it to my child?\""},
        "sources": "The sources",
        "sources_intro": "Every text about health rests on these official Danish sources. \"Checked\" is the day the source was last read through.",
        "checked": "checked",
        "used_by": "Used in",
        "review": "Review sheet",
        "review_intro": "One line per text. A text is reviewed when it has a reviewer and a date in review.json. "
                        "Please write corrections in the comment column.",
        "cols": ["Text", "What is said", "Source", "Reviewed", "Comment"],
        "reviewed_yes": "yes", "reviewed_no": "not yet",
        "readme_lead": "The whole guide as a PDF",
        "readme_chapters": [("00-introduction.md", "Introduction – what it is, and what it is not"),
                            ("01-how-a-talk-goes.md", "How a talk goes – and calm mode"),
                            ("02-limits-safety-privacy.md", "The limits, safety and privacy"),
                            ("03-for-reviewers.md", "For those who review the texts"),
                            ("10-talks.md", "The talks – every sentence with its source"),
                            ("11-for-the-grown-ups.md", "For the grown-ups – parents, adults and everyday questions"),
                            ("12-sources.md", "The sources"),
                            ("13-review-sheet.md", "Review sheet")],
        "files": {"talks": "10-talks.md", "grown": "11-for-the-grown-ups.md", "sources": "12-sources.md",
                  "review": "13-review-sheet.md"},
        "pdf": "brain-teacher-guide.pdf",
        "generated": "This page is made from the teacher itself by tools/make_guide.py. Don't edit it here – edit locale/ and sources.json.",
    },
}


class Lang:
    def __init__(self, short):
        self.short, self.code, self.w = short, LANGS[short], WORDS[short]
        self.dir = join(ROOT, "locale", self.code)

    def text(self, key, **values):
        """The dialog's first way of saying it."""
        path = join(self.dir, key + ".dialog")
        if not os.path.exists(path):
            return None
        first = next((l.strip() for l in open(path, encoding="utf-8") if l.strip()), "")
        for k, v in values.items():
            first = first.replace("{" + k + "}", v)
        return first

    def numbered(self, prefix):
        out, n = [], 1
        while self.text(f"{prefix}_{n}") is not None:
            out.append(f"{prefix}_{n}")
            n += 1
        return out

    def cite(self, key):
        ids = SOURCES["texts"].get(key)
        if not ids:
            return None
        parts = []
        for sid in ids:
            s = SOURCES["sources"][sid]
            parts.append(f'{s["name"].get(self.code) or s["name"]["da-DK"]}: [{s["title"]}]({s["url"]})')
        return "; ".join(parts)

    def sentence(self, key, **values):
        """A sentence, with its source under it."""
        cite = self.cite(key)
        src = f"*{self.w['source']}: {cite}*" if cite else f"*{self.w['no_source']}*"
        return f"> {self.text(key, **values)}\n>\n> <small>{src}</small>\n"


def topic_part(topic):
    return "my_brain" if topic in MY_BRAIN else "different" if topic in DIFFERENT else "teen"


def talk_page(L, topic, number):
    w = L.w
    name = L.text("topic_" + topic)
    out = [f"### {number}. {name[:1].upper() + name[1:]}", "",
           f"*{w['parts'][topic_part(topic)]} · {w['kept'] if topic in KEPT else w['not_kept']}*", ""]
    out += [f"#### {w['talk']}", ""]
    for key in L.numbered(f"talk_{topic}"):
        out.append(L.sentence(key))
    for key in L.numbered(f"values_{topic}"):
        out += [L.sentence(key).rstrip("\n").replace(f"*{w['no_source']}*", f"*{w['values']}*"), ""]
    out += [f"#### {w['questions']}", "", w["questions_intro"], ""]
    for i, (q, (right, other)) in enumerate(QUESTIONS[topic].items(), 1):
        a, b = L.text("opt_" + right), L.text("opt_" + other)
        out += [f"**{i}. {L.text('q_' + q, first=a, second=b)}**", "",
                f"- {w['choices']}: *{a}* ({w['says']}) · *{b}*", "",
                f"{w['explains']}:", "", L.sentence("step_why_" + q)]
    hint = L.text("hint_" + topic)
    if hint:
        out += [f"*{w['hint']}:* {hint}", ""]
    out += [f"#### {w['close']}", ""]
    for key in L.numbered(f"close_{topic}"):
        out.append(L.sentence(key))
    return "\n".join(out)


def talks_page(L):
    w = L.w
    out = [f"# {w['talks']}", "", w["talks_intro"], "", f"<small>{w['generated']}</small>", ""]
    n = 0
    for part, topics in (("my_brain", MY_BRAIN), ("different", DIFFERENT), ("teen", TEEN)):
        out += [f"## {w['parts'][part]}", ""]
        for topic in topics:
            n += 1
            out += [talk_page(L, topic, n), ""]
    return "\n".join(out)


def grown_ups_page(L):
    w = L.w
    out = [f"# {w['grown_ups']}", "", f"<small>{w['generated']}</small>", ""]
    for part in ("parents", "adults"):
        out += [f"## {w[part]}", "", w[part + "_ask"], "", f"> {L.text(part + '_start')}", ""]
        for key in L.numbered(part):
            out.append(L.sentence(key))
        out += [f"> {L.text(part + '_bye')}", ""]
    out += [f"## {w['diagnosis']}", "", w["diagnosis_ask"], ""]
    for key in L.numbered("diagnosis"):
        out.append(L.sentence(key))
    out += [f"## {w['medicine']}", "", w["medicine_ask"], "", L.sentence("medicine_1")]
    out += [f"## {w['everyday']}", "", w["everyday_ask"], ""]
    for key, asked in w["qa"].items():
        out += [f"**{asked}**", "", L.sentence(key)]
    return "\n".join(out)


def sources_page(L):
    w = L.w
    used = {}
    for key, ids in SOURCES["texts"].items():
        for sid in ids:
            used.setdefault(sid, []).append(key)
    out = [f"# {w['sources']}", "", w["sources_intro"], "", f"<small>{w['generated']}</small>", ""]
    for sid, s in SOURCES["sources"].items():
        out += [f"## {s['title']}", "",
                f"{s['name'].get(L.code) or s['name']['da-DK']} – <{s['url']}> – {w['checked']} {s['checked']}", "",
                f"<small>{w['used_by']}: " + ", ".join(f"`{k}`" for k in used.get(sid, [])) + "</small>", ""]
    return "\n".join(out)


def review_page(L):
    w = L.w
    own = REVIEW[L.code]
    out = [f"# {w['review']}", "", w["review_intro"], "", f"<small>{w['generated']}</small>", "",
           "| " + " | ".join(w["cols"]) + " |", "|" + "---|" * len(w["cols"])]
    for name in sorted(own):
        if not name.endswith(".dialog"):
            continue
        key = name[:-len(".dialog")]
        text = (L.text(key) or "").replace("|", "\\|")
        ids = SOURCES["texts"].get(key, [])
        status = own[name]
        done = f'{w["reviewed_yes"]} ({status["by"]}, {status["date"]})' if status.get("reviewed") else w["reviewed_no"]
        out.append(f"| `{key}` | {text} | {', '.join(ids)} | {done} | |")
    return "\n".join(out)


def readme(L):
    w = L.w
    out = [f"# {w['title']}", "", f"**[{w['readme_lead']}]({w['pdf']})**", ""]
    for i, (f, title) in enumerate(w["readme_chapters"], 1):
        out.append(f"{i}. [{title}]({f})")
    return "\n".join(out)


def write(path, text):
    os.makedirs(dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.rstrip() + "\n")


def build_markdown(L):
    d = join(GUIDE, L.short)
    f = L.w["files"]
    write(join(d, f["talks"]), talks_page(L))
    write(join(d, f["grown"]), grown_ups_page(L))
    write(join(d, f["sources"]), sources_page(L))
    write(join(d, f["review"]), review_page(L))
    write(join(d, "README.md"), readme(L))


CSS = """
@page { size: A4; margin: 18mm 16mm 20mm 16mm;
        @bottom-center { content: counter(page); font-size: 8pt; color: #8a94a3; } }
body { font-family: "DejaVu Sans", "Helvetica Neue", Arial, sans-serif; font-size: 10pt; line-height: 1.5; color: #1b2430; }
h1 { font-size: 22pt; color: #6d3fa0; page-break-before: always; margin-top: 0; }
h1.title { page-break-before: avoid; font-size: 30pt; margin-top: 60mm; }
h2 { font-size: 15pt; color: #6d3fa0; margin-top: 18pt; }
h3 { font-size: 12.5pt; color: #1b2430; margin-top: 16pt; border-bottom: 1px solid #e3e7ee; }
h4 { font-size: 10.5pt; color: #6d3fa0; margin: 10pt 0 4pt; }
blockquote { margin: 5pt 0; padding: 3pt 10pt; border-left: 3px solid #b48ee0; background: #f7f3fc; }
blockquote p { margin: 2pt 0; }
small, blockquote small { font-size: 8pt; color: #5c6675; }
table { border-collapse: collapse; width: 100%; font-size: 7.5pt; }
th, td { border: 1px solid #d5dbe3; padding: 3pt 4pt; vertical-align: top; text-align: left; }
th { background: #f0ebf7; }
td:nth-child(1) { width: 17%; } td:nth-child(2) { width: 43%; } td:nth-child(3) { width: 14%; }
td:nth-child(4) { width: 8%; } td:nth-child(5) { width: 18%; }
code { font-size: 7.5pt; }
a { color: #0b5c8f; text-decoration: none; }
h2, h3, h4 { page-break-after: avoid; }
blockquote, tr { page-break-inside: avoid; }
"""


def build_pdf(L):
    import markdown
    from weasyprint import HTML
    d = join(GUIDE, L.short)
    files = [f for f, _ in L.w["readme_chapters"]]
    body = []
    for f in files:
        text = open(join(d, f), encoding="utf-8").read()
        text = re.sub(r"\]\(([^)]+)\.md\)", "]()", text)
        body.append(markdown.markdown(text, extensions=["tables"]))
    html = (f"<!DOCTYPE html><html lang='{L.short}'><head><meta charset='utf-8'><title>{L.w['title']}</title>"
            f"<style>{CSS}</style></head><body>" + "\n".join(body) + "</body></html>")
    html = re.sub(r"<h1>", "<h1 class='title'>", html, count=1)
    out = join(d, L.w["pdf"])
    HTML(string=html, base_url=d).write_pdf(out)
    print("wrote", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pdf", action="store_true", help="also write the PDFs (pip install markdown weasyprint)")
    args = ap.parse_args()
    for short in LANGS:
        L = Lang(short)
        build_markdown(L)
        print("wrote", join(GUIDE, short))
        if args.pdf:
            build_pdf(L)

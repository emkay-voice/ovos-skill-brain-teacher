"""Where every text comes from (sources.json).

Each text the teacher says about brains, sleep, autism or ADHD names the
official sources it builds on – Sundhedsstyrelsen's national clinical
guidelines and recommendations, sundhed.dk – with the date the source was
last checked. A text with no source is only a frame ("here comes the next
question") and says nothing about health. tests/test_brain.py checks that
every text about health has a source.

The sources are Danish. A country's own sources come with its language, from
the location, before the texts in that language are reviewed (see README).
"""
import json
from os.path import dirname, join
from typing import Dict, List

FILE = join(dirname(__file__), "sources.json")


class Sources:
    def __init__(self, path: str = FILE):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        self.sources: Dict[str, dict] = data["sources"]
        self.texts: Dict[str, List[str]] = data["texts"]

    def of(self, key: str) -> List[str]:
        """The source ids of the text ``key`` ("talk_sleep_3")."""
        return list(self.texts.get(key, []))

    def name(self, sid: str, lang: str) -> str:
        """Short, as said and written under a sentence: "Sundhedsstyrelsen"."""
        names = self.sources[sid]["name"]
        return names.get(lang) or names.get(lang.split("-")[0]) or names["da-DK"]

    def cite(self, sid: str, lang: str) -> dict:
        """The whole source, for a screen or a page that can show it."""
        s = self.sources[sid]
        return {"name": self.name(sid, lang), "title": s["title"], "url": s["url"],
                "checked": s["checked"]}

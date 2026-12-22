#!/usr/bin/env python3
"""Pull contact details and simple buying signals out of saved company pages.

Demonstration project. The pages under pages/ are hand-written sample HTML,
not copies of a real website.

Usage:
    python3 extract_contacts.py --pages pages --output data/contacts.csv
"""
from __future__ import annotations

import argparse
import csv
import re
from html.parser import HTMLParser
from pathlib import Path

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"\+?\d[\d\s\-()]{7,}\d")


class PageText(HTMLParser):
    """Collect visible text and mailto/tel links from a saved page."""

    def __init__(self) -> None:
        super().__init__()
        self.text: list[str] = []
        self.links: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        for name, value in attrs:
            if name == "href" and value and (value.startswith("mailto:") or value.startswith("tel:")):
                self.links.append(value.split(":", 1)[1].split("?", 1)[0])

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip and data.strip():
            self.text.append(data.strip())


def analyse(path: Path) -> dict:
    parser = PageText()
    parser.feed(path.read_text(encoding="utf-8"))
    text = " ".join(parser.text)

    emails = sorted({e.lower() for e in EMAIL_RE.findall(text)} | {e.lower() for e in parser.links if "@" in e})
    phones = sorted({re.sub(r"\s+", " ", p).strip() for p in PHONE_RE.findall(text)})
    lowered = text.lower()

    return {
        "page": path.name,
        "title": text.split("|")[0][:60],
        "emails": ";".join(emails),
        "phones": ";".join(phones[:2]),
        "contact_form": "yes" if "contact form" in lowered or "<form" in path.read_text(encoding="utf-8").lower() else "no",
        "careers_page": "yes" if "career" in lowered or "jobs" in lowered else "no",
        "mentions_manual_work": "yes" if any(w in lowered for w in ("manually", "excel", "spreadsheet")) else "no",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract contacts from saved company pages.")
    parser.add_argument("--pages", default="pages")
    parser.add_argument("--output", default="data/contacts.csv")
    args = parser.parse_args()

    files = sorted(Path(args.pages).glob("*.html"))
    if not files:
        print(f"No HTML files in {args.pages}")
        return 1

    rows = [analyse(path) for path in files]
    with Path(args.output).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} pages parsed -> {args.output}")
    for row in rows:
        print(f"{row['page']:22} emails={row['emails'] or '-':38} form={row['contact_form']} careers={row['careers_page']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Resume parsing helpers.

Uploaded resume is authoritative for employment history.
Never fabricate employers, titles, or years.
"""

from __future__ import annotations

import re
from typing import Any

_EMAIL = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.I)
_PHONE = re.compile(r"(\+?\d[\d\s()-]{8,}\d)")
_SECTION = re.compile(
    r"(?im)^(experience|employment|work history|education|skills|summary|projects)\s*$"
)


def parse_resume_text(text: str) -> dict[str, Any]:
    """Best-effort structured extraction from plain text / extracted PDF text."""
    raw = (text or "").strip()
    if not raw:
        return {
            "raw_text": "",
            "emails": [],
            "phones": [],
            "sections": {},
            "skills_guess": [],
            "notes": "Empty resume text; do not invent experience.",
        }

    emails = _EMAIL.findall(raw)
    phones = _PHONE.findall(raw)
    sections: dict[str, str] = {}
    current = "body"
    buf: list[str] = []
    for line in raw.splitlines():
        if _SECTION.match(line.strip()):
            sections[current] = "\n".join(buf).strip()
            current = line.strip().lower()
            buf = []
        else:
            buf.append(line)
    sections[current] = "\n".join(buf).strip()

    skills_guess = []
    skills_block = sections.get("skills", "")
    if skills_block:
        skills_guess = [
            part.strip()
            for part in re.split(r"[,|\n•]", skills_block)
            if part.strip() and len(part.strip()) < 60
        ][:50]

    return {
        "raw_text": raw[:100000],
        "emails": emails[:5],
        "phones": phones[:5],
        "sections": sections,
        "skills_guess": skills_guess,
        "notes": "Parsed from provided text only; employment claims must come from this content.",
    }

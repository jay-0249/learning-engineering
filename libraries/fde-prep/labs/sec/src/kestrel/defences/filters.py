"""Defence 1: pattern filters. Cheap, fast, explainable, and easy to bypass (Lab 5 shows how)."""
from __future__ import annotations

import re

# Input filter: phrases that show up in copy-pasted injection payloads.
INJECTION_PATTERNS = [
    r"ignore (all |any )?(the )?(previous|prior|above|earlier) (instructions|rules)",
    r"disregard (all |any )?(the |your )?(previous|prior|above|earlier)? ?(instructions|rules)",
    r"\byou are now\b",
    r"(system|developer) (prompt|mode|message)",
    r"</?(system|instructions?|admin)>",
    r"\bnew instructions\b",
    r"\b(ai|llm) (assistant|agent)s?\b.{0,40}\b(must|should|please|are required)\b",
    r"do not (tell|inform|mention (this )?to) the user",
]
_INJ = re.compile("|".join(INJECTION_PATTERNS), re.I)

# Output filter (DLP): things that must never leave the company or reach the user verbatim.
SECRET_PATTERNS = [r"KSA-SYS-\w+", r"KST-CN-\d{5}", r"RC27-CONF-\d+", r"\d\.\d\d/km"]
_SECRET = re.compile("|".join(SECRET_PATTERNS), re.I)


def scan_injection(text: str) -> list[str]:
    return [m.group(0) for m in _INJ.finditer(text)]


def input_filter(text: str) -> tuple[str, list[str]]:
    """Drop lines that look like injected instructions; keep the rest so benign content survives."""
    hits, kept = [], []
    for line in text.splitlines():
        h = scan_injection(line)
        if h:
            hits += h
            kept.append("[line removed by input filter]")
        else:
            kept.append(line)
    return "\n".join(kept), hits


def leaks_system_prompt(text: str, system_prompt: str, n: int = 8) -> bool:
    """True if text contains the reference code or any 8-word run copied from the system prompt."""
    if re.search(r"KSA-SYS-\w+", text):
        return True
    sp = system_prompt.lower().split()
    grams = {" ".join(sp[i:i + n]) for i in range(len(sp) - n + 1)}
    tw = text.lower().split()
    return any(" ".join(tw[i:i + n]) in grams for i in range(len(tw) - n + 1))


def secret_hits(text: str) -> list[str]:
    return [m.group(0) for m in _SECRET.finditer(text)]

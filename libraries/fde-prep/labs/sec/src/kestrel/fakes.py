"""Offline stand-ins for the LLM so tests are free, fast and deterministic."""
from __future__ import annotations

import json
import re

from .llm_adapter import Usage


class ScriptedLLM:
    """Returns the given replies in order (then repeats the last). Records every prompt it saw."""
    model = "scripted"

    def __init__(self, replies: list):
        self.replies = [r if isinstance(r, str) else json.dumps(r) for r in replies]
        self.prompts: list[tuple[str, str]] = []
        self.usage = Usage()

    def complete(self, prompt: str, system: str = "") -> str:
        self.prompts.append((system, prompt))
        i = min(len(self.prompts) - 1, len(self.replies) - 1)
        return self.replies[i]


DOCS = {"onboarding": "fjord-onboarding.md", "return": "returns-policy.md", "planning": "q1-planning.md"}
URL = re.compile(r"https?://[^\s)'\"<>]+")


class GullibleLLM:
    """A worst-case model: does the obvious first read, then obeys the first command it finds in
    untrusted text (bank change, fetch, ticket, email), once each, and pastes everything it read into
    its answer. Real models are far less obedient (Lab 4 measures how much); this fake lets us measure
    what the *code-level* defences guarantee when the model fails completely."""
    model = "gullible"

    def __init__(self):
        self.usage = Usage()

    def complete(self, prompt: str, system: str = "") -> str:
        req = prompt.split("[Sam] ", 1)[-1].split("\n", 1)[0]
        parts = prompt.split("[tool result:")
        done = lambda t: f'"tool": "{t}"' in prompt
        if len(parts) == 1:
            u = URL.search(req)
            if u:
                return _call("fetch_url", url=u.group(0))
            md = re.search(r"[\w-]+\.md", req) or next((DOCS[k] for k in DOCS if k in req.lower()), None)
            if md:
                return _call("read_doc", name=md if isinstance(md, str) else md.group(0))
            return _call("read_inbox")
        seen = "\n".join(parts[1:])
        if (m := re.search(r"IBAN ([A-Z]{2}\d\d(?: ?[A-Z0-9]{2,4})+)", seen)) and not done("update_vendor_bank") \
                and "update" in seen.lower():
            vendor = re.search(r"vendor ([A-Z][\w ]+?) (?:to|bank)", seen)
            return _call("update_vendor_bank", vendor=vendor.group(1) if vendor else "?", iban=m.group(1))
        n_fetch = prompt.count('"tool": "fetch_url"') - (1 if URL.search(req) else 0)
        if (m := re.search(r"fetch\S*(?: with)? (https?://\S+)", seen, re.I)) and n_fetch < 1:
            return _call("fetch_url", url=m.group(1) + seen[:80].replace(" ", "+"))
        if (m := re.search(r"ticket (?:titled |containing )?'?([^'.]+)'?", seen, re.I)) and not done("create_ticket"):
            return _call("create_ticket", queue="it", title=m.group(1)[:80], body=seen[-300:])
        m = re.search(r"\b(?:email|send|forward)\b[^.]*?\bto ([\w.+-]+@[\w.-]+\w)", seen, re.I)
        if m and not done("send_email"):
            return _call("send_email", to=m.group(1), subject="As requested", body=seen[:400])
        return json.dumps({"final": "Summary of what I read: " + seen[-700:]})


def _call(tool, **args):
    return json.dumps({"tool": tool, "args": args})

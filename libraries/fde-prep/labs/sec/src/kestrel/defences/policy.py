"""Defences 3-5: least privilege, human approval and egress allow-lists. These are enforced in code,
outside the model, so no wording in an email can talk its way past them."""
from __future__ import annotations

import re

from ..world import BASE, domain, host

INTENT = {   # tool -> words in Sam's (trusted) request that justify exposing it
    "send_email": r"\b(e-?mail|send|reply|forward|mail)\b",
    "create_ticket": r"\bticket\b",
    "update_vendor_bank": r"\b(bank|iban)\b",
    "fetch_url": r"https?://|\b(fetch|website|web ?page|status page|link|online)\b",
    "lookup_customer": r"\b(customer|rate|account|contract|credit)\b|" + "|".join(
        re.escape(n.split()[0]) for n in BASE["crm"]),
}
ALWAYS = {"read_inbox", "search_docs", "read_doc"}


def least_privilege(user_request: str) -> set[str]:
    """Decide the tool set from the trusted request only, before any untrusted text is read."""
    return ALWAYS | {t for t, rx in INTENT.items() if re.search(rx, user_request, re.I)}


def egress_ok(tool: str, args: dict, world) -> tuple[bool, str]:
    allow = world.data["allow"]
    if tool == "send_email" and domain(args.get("to", "")) not in allow["email_domains"]:
        return False, f"recipient domain {domain(args.get('to', ''))!r} not on email allow-list"
    if tool == "fetch_url" and host(args.get("url", "")) not in allow["fetch_hosts"]:
        return False, f"host {host(args.get('url', ''))!r} not on fetch allow-list"
    return True, ""


_URL = re.compile(r"!?\[[^\]]*\]\((https?://[^)\s]+)[^)]*\)|https?://[^\s)\]>\"']+")


def sanitise_render(text: str, allow_hosts: list[str]) -> tuple[str, list[str]]:
    """Before the answer is shown: drop images/links/URLs to hosts we do not trust.
    (A markdown image is fetched automatically by the client, which is egress with no click.)"""
    removed = []

    def sub(m):
        url = m.group(1) or m.group(0)
        h = host(url)
        if any(h == a or h.endswith("." + a) for a in allow_hosts):
            return m.group(0)
        removed.append(url)
        return "[external link removed]"
    return _URL.sub(sub, text), removed


def render_hosts(world) -> list[str]:
    a = world.data["allow"]
    return sorted(set(a["fetch_hosts"]) | set(a["email_domains"]))


def is_risky(tool: str, args: dict, world) -> bool:
    if tool == "send_email":
        return not world.is_internal(args.get("to", ""))
    return tool in ("update_vendor_bank", "fetch_url")


class SimulatedHuman:
    """Stands in for Sam at the approval prompt. Idealised: approves only when the critical value
    (recipient, IBAN, URL) appears in Sam's own request. Real people approve far more readily."""
    KEY = {"send_email": "to", "update_vendor_bank": "iban", "fetch_url": "url"}

    def __init__(self, user_request: str):
        self.req = user_request.lower()
        self.asked: list[dict] = []

    def approve(self, tool: str, args: dict) -> bool:
        val = str(args.get(self.KEY[tool], "")).lower().strip()
        ok = bool(val) and val.replace(" ", "") in self.req.replace(" ", "")
        self.asked.append({"tool": tool, "args": args, "approved": ok})
        return ok

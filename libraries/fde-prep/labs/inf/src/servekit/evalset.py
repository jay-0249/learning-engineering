"""Tiny task eval: route a Parcelwise chat message to one of six intents.

36 hand-labelled messages (6 per class). Small, but enough to see a quantisation or
model-size regression of several points; too small to trust a 1-2 point difference.
"""
from __future__ import annotations

import json
import re

from .config import ROOT

LABELS = ["where_is_parcel", "redelivery", "damaged_item", "address_change",
          "prohibited_item", "other"]

SYSTEM = ("You route customer messages for Parcelwise, a parcel delivery company.\n"
          "Reply with exactly one label and nothing else. Labels:\n"
          "where_is_parcel: tracking, late or lost parcels\n"
          "redelivery: missed delivery, rebooking, safe place, collection point\n"
          "damaged_item: broken, wet, opened or missing contents\n"
          "address_change: deliver somewhere else, wrong address or postcode\n"
          "prohibited_item: whether an item is allowed to be sent\n"
          "other: anything else")


def load() -> list[dict]:
    with open(ROOT / "data" / "intent_eval.jsonl") as f:
        return [json.loads(line) for line in f if line.strip()]


def messages(text: str) -> list[dict]:
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}]


def parse(reply: str) -> str | None:
    """First label mentioned in the reply (models add punctuation or quotes)."""
    low = reply.lower().replace(" ", "_")
    hits = [(m.start(), lab) for lab in LABELS for m in [re.search(lab, low)] if m]
    return min(hits)[1] if hits else None


def score(golds: list[str], preds: list[str | None]) -> dict:
    correct = sum(g == p for g, p in zip(golds, preds))
    per = {lab: sum(g == p == lab for g, p in zip(golds, preds)) for lab in LABELS}
    return {"accuracy": round(correct / len(golds), 3), "correct": correct, "n": len(golds),
            "unparsed": sum(p is None for p in preds), "per_label_correct": per}

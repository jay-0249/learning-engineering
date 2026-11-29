"""Prompts. Baselines get the full spec; the fine-tuned model gets a one-line system prompt,
because the spec now lives in its weights (that's one of the things you pay to fine-tune for)."""
from __future__ import annotations

import json

SPEC_SYSTEM = """You extract shipping requests sent to Kestrel Freight into JSON.
Return ONLY one JSON object with exactly these keys:
- intent: one of "book_pickup", "reschedule", "cancel", "report_damage", "change_address", "track"
- reference: consignment reference like "KF1234567", or null
- pickup_date: "2026-MM-DD" (assume year 2026) for a new or rescheduled pickup, else null
- origin_postcode: UK postcode where goods are collected, or null
- destination_postcode: UK postcode of delivery (the NEW one for an address change), or null
- pieces: integer number of pallets/cartons/boxes/pieces, or null
- weight_kg: total weight in kilograms as a number (1.2 tonnes = 1200), or null
- service: "express" for next-day/express, "same_day" for same-day, otherwise "standard"
- hazardous: true if dangerous goods (batteries, aerosols, paint, chemicals, gas, flammables), else false
Use null for anything not stated. No prose, no markdown."""

TUNED_SYSTEM = "Extract the Kestrel Freight request as JSON."

FEW_SHOT = [
    ("Hi, can you collect 4 pallets (620kg) from LS11 5QR on 3rd March and take them to B6 7EU? "
     "Next-day please. Thanks, Amy",
     {"intent": "book_pickup", "reference": None, "pickup_date": "2026-03-03",
      "origin_postcode": "LS11 5QR", "destination_postcode": "B6 7EU", "pieces": 4,
      "weight_kg": 620, "service": "express", "hazardous": False}),
    ("Our delivery KF5550123 needs to go to NG7 2RD instead of the old address. Cheers",
     {"intent": "change_address", "reference": "KF5550123", "pickup_date": None,
      "origin_postcode": None, "destination_postcode": "NG7 2RD", "pieces": None,
      "weight_kg": None, "service": "standard", "hazardous": False}),
]


def messages(text: str, mode: str) -> list[dict]:
    """mode: 'zero' (spec only), 'few' (spec + 2 worked examples), 'tuned' (short prompt)."""
    if mode == "tuned":
        return [{"role": "system", "content": TUNED_SYSTEM}, {"role": "user", "content": text}]
    msgs = [{"role": "system", "content": SPEC_SYSTEM}]
    if mode == "few":
        for q, a in FEW_SHOT:
            msgs += [{"role": "user", "content": q},
                     {"role": "assistant", "content": json.dumps(a)}]
    return msgs + [{"role": "user", "content": text}]


def target(gold: dict) -> str:
    """The exact assistant string we train on: compact, fixed key order."""
    return json.dumps(gold, separators=(",", ":"))

"""Synthetic but realistic Parcelwise support-chat prompts, with a controllable length.

Every prompt = shared system prompt (policy, ~450 tokens) + per-customer order history
+ a question. `shared_prefix=False` puts a unique ticket id at the very start, which
defeats prefix caching (the first token already differs).
"""
from __future__ import annotations

import random

POLICY = """You are Parcelwise Assist, the support assistant for Parcelwise, a UK parcel delivery company.
Answer in plain British English, in at most four short sentences, and never invent tracking events.

Policies you must follow:
1. Delivery windows. Standard parcels arrive in 2-3 working days, Express in 1 working day if booked
before 4pm. Saturday delivery is available in mainland postcodes only. Highlands, Islands and
Northern Ireland add one working day.
2. Missed deliveries. After a failed attempt the driver leaves a card with a reference starting PW-C.
The customer may rebook online, choose a safe place, or collect from a Parcelwise Point after 2pm the
next working day. Parcels are held at the Point for 10 calendar days and then returned to sender.
3. Damaged or missing items. Ask for the tracking number and photos of the outer packaging. Claims
must be raised within 28 days of the expected delivery date. Compensation is up to 25 pounds for
Standard and up to 100 pounds for Express unless the sender bought Extended Cover.
4. Address changes. The address can be changed only before the parcel reaches the "Out for delivery"
status. Changes to a different postcode area may add one working day and are not free for Express.
5. Prohibited items. Lithium batteries not inside a device, aerosols, liquids over 1 litre and
perishable food are not accepted. If a customer asks, explain and point to the prohibited items page.
6. Escalation. Escalate to a human agent if the customer mentions a vulnerable person, a medical item,
a legal threat, or if the parcel has shown no tracking update for more than 5 working days.
7. Privacy. Never reveal another customer's address or phone number. Confirm identity using the
tracking number and the delivery postcode before discussing any parcel details.
8. Tone. Be warm and concise. Apologise once when something has gone wrong, not repeatedly. Do not
promise outcomes that depend on the sender, such as refunds for the item itself.

When you are unsure, say what you can check and offer to escalate. If the question is not about a
Parcelwise parcel, politely say you can only help with Parcelwise deliveries."""

QUESTIONS = [
    "Where is my parcel? It was meant to come yesterday.",
    "The driver left a card but I was in. Can I get it redelivered on Saturday?",
    "My parcel arrived with the box crushed and a mug inside is broken. What do I do?",
    "Can I change the delivery address to my office in Leeds?",
    "Is it safe to send a spare laptop battery with you?",
    "Tracking has said 'in transit' for six days now. Is it lost?",
]

DEPOTS = ["Daventry hub", "Bristol depot", "Glasgow depot", "Leeds depot", "Heathrow sort centre",
          "Manchester depot", "Cardiff depot", "Belfast depot"]
EVENTS = ["Received at", "Departed", "Arrived at", "Sorted at", "Loaded for trunking at",
          "Scanned at", "Held for capacity at"]


def order_history(rng: random.Random, n_events: int) -> str:
    lines = []
    for i in range(n_events):
        day, hour = 10 + i // 6, 6 + (i * 3) % 16
        lines.append(f"- 2026-11-{day:02d} {hour:02d}:{rng.randint(0, 59):02d} "
                     f"{rng.choice(EVENTS)} {rng.choice(DEPOTS)} (scan {rng.randint(10000, 99999)})")
    return "\n".join(lines)


def make_messages(i: int, *, history_events: int = 8, shared_prefix: bool = True,
                  seed: int = 0) -> list[dict]:
    """Request number i. ~18 tokens per history event; 8 events -> ~700-token prompt."""
    rng = random.Random(seed * 100_003 + i)
    system = POLICY if shared_prefix else f"Ticket {rng.getrandbits(48):012x}.\n{POLICY}"
    tracking = f"PW{rng.randint(10**9, 10**10 - 1)}GB"
    user = (f"Tracking number: {tracking}\nDelivery postcode: LS{rng.randint(1, 28)} "
            f"{rng.randint(1, 9)}{rng.choice('ABDEFGHJLNPQRSTUWXYZ')}{rng.choice('ABDEFGHJLNPQRSTUWXYZ')}\n"
            f"Tracking history:\n{order_history(rng, history_events)}\n\n"
            f"Customer: {QUESTIONS[i % len(QUESTIONS)]}")
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]

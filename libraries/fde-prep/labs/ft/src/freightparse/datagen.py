"""Synthetic training data, labels FIRST.

We sample the gold JSON in code (so labels are correct by construction), then ask an LLM to
write a realistic customer message that expresses exactly those facts in a given persona and
format. The LLM is a writer, not a labeller. Automated checks + a human spot-check catch
messages that drift from their labels.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import random
import re
from pathlib import Path

from .llm_adapter import get_llm

# persona = the "template" we split on. Test personas are never seen in training.
PERSONAS = {
    "warehouse_formal": "a warehouse manager writing a formal, well-structured email",
    "etail_casual": "a small online shop owner writing a friendly, chatty email",
    "sms_terse": "someone sending a terse SMS/WhatsApp message, minimal words",
    "non_native": "a non-native English speaker; slightly unusual grammar but clear",
    "forwarded_thread": "a forwarded email thread with greetings, an email signature and a disclaimer",
    "angry_complaint": "an annoyed customer, a bit rude, adds complaints about past service",
    "procurement_po": "a procurement officer who includes PO numbers, cost centres and phone numbers",
    "bullet_points": "a retail store manager who writes in bullet points",
    "voicemail": "a voicemail transcript: spoken style, numbers often spelled out in words, filler words",
    "lowercase_chat": "a live-chat message all in lowercase with no punctuation and typos",
    "ops_abbrev": "an ops coordinator using heavy abbreviations (pcs, kgs, DG, ETA, coll, del, pls)",
    "polite_verbose": "a very polite, verbose older customer who explains a lot of background",
}
SPLIT_OF_PERSONA = {p: "train" for p in PERSONAS}
SPLIT_OF_PERSONA.update({"polite_verbose": "val", "voicemail": "test_ood",
                         "lowercase_chat": "test_ood", "ops_abbrev": "test_ood"})

AREAS = ["M", "LS", "B", "G", "BS", "NG", "DN", "CV", "S", "NE", "EH", "CF", "MK", "PE", "WN",
         "L", "HU", "ST", "RG", "DA", "LE", "WF", "BD", "SO", "PO", "AB", "DD", "NN", "OX", "TS"]
HAZ_GOODS = ["lithium-ion battery packs", "aerosol spray paint", "UN1263 paint tins",
             "corrosive cleaning chemicals", "flammable adhesive", "compressed gas cylinders"]
SAFE_GOODS = ["office furniture", "boxed textiles", "car parts", "ceramic tiles", "books",
              "garden tools", "flat-pack shelving", "printed leaflets", "bottled water",
              "battery-free kids' toys"]
DATE_FORMATS = ["%d/%m", "%-d %B", "%B %-d", "%a %-d %b", "%d.%m.%Y", "%Y-%m-%d", "the %-d of %B"]
INTENT_WEIGHTS = {"book_pickup": 40, "reschedule": 15, "change_address": 15, "track": 12,
                  "cancel": 9, "report_damage": 9}


def postcode(rng: random.Random) -> str:
    return (f"{rng.choice(AREAS)}{rng.randint(1, 28)} "
            f"{rng.randint(0, 9)}{rng.choice('ABDEFGHJLNPQRSTUWXYZ')}{rng.choice('ABDEFGHJLNPQRSTUWXYZ')}")


def sample_label(rng: random.Random) -> tuple[dict, dict]:
    """Return (gold_json, writer_hints). Hints tell the writer HOW to phrase each fact."""
    intent = rng.choices(list(INTENT_WEIGHTS), weights=list(INTENT_WEIGHTS.values()))[0]
    g = {"intent": intent, "reference": None, "pickup_date": None, "origin_postcode": None,
         "destination_postcode": None, "pieces": None, "weight_kg": None,
         "service": "standard", "hazardous": False}
    h: dict = {}
    if intent != "book_pickup":
        g["reference"] = f"KF{rng.randint(1000000, 9999999)}"
    if intent in ("book_pickup", "reschedule"):
        d = dt.date(2026, 1, 1) + dt.timedelta(days=rng.randint(0, 364))
        g["pickup_date"] = d.isoformat()
        h["write_date_as"] = d.strftime(rng.choice(DATE_FORMATS)) + " (year 2026 may be omitted)"
        if intent == "reschedule":
            old = d - dt.timedelta(days=rng.randint(1, 6))
            h["also_mention_old_date"] = old.strftime("%-d %B") + " (the ORIGINAL date, do not confuse)"
    if intent == "book_pickup":
        g["origin_postcode"], g["destination_postcode"] = postcode(rng), postcode(rng)
        g["pieces"] = rng.randint(1, 26)
        unit = rng.choice(["pallets", "cartons", "boxes", "pieces", "crates"])
        tonnes = rng.random() < 0.15
        per_piece = {"pallets": (150, 600), "crates": (40, 250)}.get(unit, (2, 30))
        w = (round(rng.uniform(1.1, 4.8), 1) * 1000 if tonnes
             else max(1, round(g["pieces"] * rng.uniform(*per_piece))))
        g["weight_kg"] = int(w)
        h["pieces_as"] = f"{g['pieces']} {unit if g['pieces'] > 1 else unit[:-1]}"
        h["weight_as"] = f"{w / 1000:g} tonnes" if tonnes else f"{int(w)} {rng.choice(['kg', 'kgs', 'kilos'])}"
        g["service"] = rng.choices(["standard", "express", "same_day"], weights=[55, 30, 15])[0]
        g["hazardous"] = rng.random() < 0.25
        h["goods"] = rng.choice(HAZ_GOODS if g["hazardous"] else SAFE_GOODS)
    if intent == "change_address":
        g["destination_postcode"] = postcode(rng)
        if rng.random() < 0.5:
            h["also_mention_old_postcode"] = postcode(rng) + " (the OLD address being replaced)"
    h["service_phrase"] = {"standard": rng.choice(["do not mention service speed at all"] * 2
                                                  + ["say standard/economy service is fine"]),
                           "express": "ask for express / next-day service",
                           "same_day": "ask for same-day collection and delivery"}[g["service"]]
    if intent != "book_pickup":
        h.pop("service_phrase")
    return g, h


WRITER_SYSTEM = ("You write realistic synthetic customer messages to Kestrel Freight, a UK road-freight "
                 "company, for training an extraction model. Return ONLY a JSON array.")


def writer_prompt(persona: str, items: list[dict]) -> str:
    def stated(g: dict) -> dict:  # only facts the customer would actually say
        return {k: v for k, v in g.items() if v is not None and not (k == "service" and v == "standard")
                and not (k == "hazardous" and v is False)}
    spec = json.dumps([{"id": it["id"], "facts": stated(it["gold"]), "how_to_phrase": it["hints"]}
                       for it in items], indent=1)
    return (f"Persona for ALL messages: {PERSONAS[persona]}.\n\n"
            "For each item write ONE message (25-110 words) a customer would send. The message must "
            "contain every listed fact (use the given phrasing for dates, weights and pieces), must "
            "NOT add pickup dates, postcodes, weights, piece counts or KF references that are not listed "
            "(except an old date or old postcode when how_to_phrase asks for one), "
            "must not mention dangerous goods unless 'hazardous' is listed, and must make the intent clear without using the intent "
            "label word itself. Vary openings and structure. Invent names and company names freely "
            "(never 'Kestrel' as the sender). For 'hazardous': true, mention the goods; for false, "
            "mention the goods if given.\n\n"
            f"Items:\n{spec}\n\n"
            'Return a JSON array: [{"id": ..., "message": "..."}, ...]')


def check_message(gold: dict, msg: str) -> list[str]:
    """Cheap automatic label checks. Returns a list of problems (empty = passed)."""
    probs = []
    flat = re.sub(r"\s+", "", msg).upper()
    for f in ("reference", "origin_postcode", "destination_postcode"):
        v = gold.get(f)
        if v and re.sub(r"\s+", "", v).upper() not in flat:
            probs.append(f"{f} {v} not found")
    refs = set(re.findall(r"KF\d{7}", flat))
    if gold["reference"] is None and refs:
        probs.append(f"unexpected reference {refs}")
    if not 15 <= len(msg.split()) <= 160:
        probs.append(f"length {len(msg.split())} words")
    return probs


def generate(out_path: Path, n_per_persona: int, seed: int = 7, batch: int = 8,
             cache_dir: Path = Path("data/llm_cache"), workers: int = 4) -> dict:
    """Generate n_per_persona messages for every persona. Cached by prompt hash: reruns are free."""
    from concurrent.futures import ThreadPoolExecutor

    rng = random.Random(seed)
    llm = get_llm()
    cache_dir.mkdir(parents=True, exist_ok=True)
    stats = {"calls": 0, "cached": 0, "rejected": 0}
    jobs = []  # (persona, chunk) in a fixed order so the output is deterministic
    for persona in PERSONAS:
        items = []
        for i in range(n_per_persona):
            g, h = sample_label(rng)
            items.append({"id": f"{persona}-{i:03d}", "gold": g, "hints": h})
        jobs += [(persona, items[b:b + batch]) for b in range(0, len(items), batch)]

    def write(job):
        persona, chunk = job
        prompt = writer_prompt(persona, chunk)
        key = hashlib.sha256((WRITER_SYSTEM + prompt).encode()).hexdigest()[:16]
        cpath = cache_dir / f"{key}.json"
        if cpath.exists():
            stats["cached"] += 1
            return json.loads(cpath.read_text())["reply"]
        reply = llm.complete(prompt, system=WRITER_SYSTEM)
        stats["calls"] += 1
        cpath.write_text(json.dumps({"prompt": prompt, "reply": reply}))
        return reply

    with ThreadPoolExecutor(workers) as pool:  # 4 CLI calls in flight; still deterministic output
        replies = list(pool.map(write, jobs))

    rows = []
    for (persona, chunk), reply in zip(jobs, replies):
        try:
            arr = json.loads(reply[reply.find("["): reply.rfind("]") + 1])
            by_id = {a["id"]: a["message"] for a in arr}
        except (json.JSONDecodeError, KeyError, TypeError):
            by_id = {}
        for it in chunk:
            msg = by_id.get(it["id"])
            probs = check_message(it["gold"], msg) if msg else ["missing"]
            stats["rejected"] += bool(probs)
            rows.append({"id": it["id"], "persona": persona, "split": SPLIT_OF_PERSONA[persona],
                         "message": msg or "", "gold": it["gold"], "problems": probs})
    out_path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    stats["cost_usd"] = round(llm.usage.cost_usd, 4)
    stats["llm_seconds"] = round(llm.usage.seconds, 1)
    return stats

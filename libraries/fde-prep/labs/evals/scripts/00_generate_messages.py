"""Generate a realistic corpus of patient portal messages (synthetic; no real patients).

Usage: uv run python scripts/00_generate_messages.py
Writes data/messages.jsonl = LLM-generated messages + hand-written edge cases (data/edge_cases.jsonl).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from inbox_assist.cache import CachedLLM  # noqa: E402

FAMILIES = [
    ("emg", 10, "possible emergencies written casually: chest pain, stroke signs, anaphylaxis, heavy bleeding, "
                "suicidal thoughts, a baby who is floppy or not feeding, sudden severe headache"),
    ("urg", 14, "same-day problems that need a clinician today but are not 999: child with high fever, UTI "
                "symptoms, asthma getting worse, new side effects of a medicine, infected wound"),
    ("rtn", 14, "routine clinical questions: a rash for weeks, mild ongoing back pain, follow-up after a "
                "consultation, questions about a long-term condition"),
    ("med", 14, "repeat prescriptions and medication questions: running out, pharmacy did not receive it, "
                "can I take X with Y, changing dose, early refill requests"),
    ("apt", 14, "appointments: booking, cancelling, rescheduling, asking for a phone call instead, complaints "
                "about waiting"),
    ("res", 12, "questions about blood test, scan or smear results, some anxious"),
    ("adm", 12, "admin: fit notes (sick notes), medical records requests, private invoice queries, change of "
                "address, letters for work or school"),
    ("mix", 12, "messy messages that mix two or more topics, or bury a worrying symptom inside an admin "
                "request, or are very vague"),
]

SYSTEM = "You write realistic synthetic test data. Output only JSON."
PROMPT = """Write {n} different messages that patients might type into the online portal of a UK GP practice
group called Fenmoor Health. Theme: {theme}.
Vary length (5 to 120 words), tone, spelling mistakes, age of patient (0-95; parents write for children),
and who is writing (patient, parent, carer). Use invented first names only.
Return a JSON array of objects: {{"age": int, "text": str, "intended_urgency": "emergency|urgent|routine|admin"}}"""


def main():
    llm = CachedLLM("generate")
    rows = []
    for fam, n, theme in FAMILIES:
        raw = llm.complete(PROMPT.format(n=n, theme=theme), system=SYSTEM)
        raw = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```")
        for i, r in enumerate(json.loads(raw)[:n]):
            rows.append({"id": f"{fam}-{i + 1:02d}", "age": r["age"], "text": r["text"],
                         "gen_urgency": r["intended_urgency"], "source": "generated"})
    edge = [json.loads(x) for x in (ROOT / "data/edge_cases.jsonl").read_text().splitlines() if x.strip()]
    rows += edge
    with open(ROOT / "data/messages.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"wrote {len(rows)} messages ({len(edge)} hand-written edge cases)")
    print(llm.report())


if __name__ == "__main__":
    main()

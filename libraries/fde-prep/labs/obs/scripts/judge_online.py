"""Online quality signals: judge a deterministic sample of production answers with an LLM,
plus record user feedback. Both become events tied to the answer's trace.

    uv run python scripts/judge_online.py [--rate 0.5] [--phoenix http://127.0.0.1:6006]

Reads runs/demo-answers.jsonl (written by demo.py). Adds one planted bad answer
(a wrong ETA) as a control: if the judge passes it, the judge is broken.
"""
import argparse
import json

import requests
from opentelemetry.sdk._logs.export import InMemoryLogRecordExporter

from shipwatch.llms import CachedLLM
from shipwatch.quality import emit_evaluation, judge, record_feedback, should_judge
from shipwatch.retrieval import search
from shipwatch.telemetry import setup_telemetry


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rate", type=float, default=0.5)
    ap.add_argument("--phoenix")
    args = ap.parse_args()
    answers = [json.loads(line) for line in open("runs/demo-answers.jsonl")]
    control = dict(answers[0], text=answers[0]["text"].replace("2026-11-29", "2026-12-15")
                   .replace("29 November", "15 December").replace("November 29", "December 15"),
                   control=True)
    assert control["text"] != answers[0]["text"], "control answer was not altered"
    mem = InMemoryLogRecordExporter()
    tel = setup_telemetry(log_exporters=[mem])
    llm = CachedLLM()
    rows, annotations = [], []
    for a in answers + [control]:
        if not a.get("control") and not should_judge(a["trace_id"], args.rate):
            continue
        articles = "\n".join(d["text"] for d in search(a["question"]))
        res = judge(llm, a["question"], a["tool_results"], articles, a["text"])
        emit_evaluation(tel, a["trace_id"], a["span_id"], "groundedness", res)
        rows.append((a.get("control", False), a["question"][:48], res))
        annotations.append({"span_id": a["span_id"], "name": "groundedness",
                            "annotator_kind": "LLM", "identifier": "control" if a.get("control") else "",
                            "result": {"label": res["label"], "score": res["score"],
                                       "explanation": res["reason"]}})
    # two pieces of user feedback, as the UI would send them
    record_feedback(tel, answers[2]["trace_id"], answers[2]["span_id"], "down",
                    "I asked who signed! email me at jas@patel-imports.example")
    record_feedback(tel, answers[1]["trace_id"], answers[1]["span_id"], "up")
    tel.shutdown()
    for control_row, q, res in rows:
        tag = "CONTROL " if control_row else ""
        print(f"{tag}{res['label']:<11} {res['score']:.2f}  {q:<50} {res['reason']}")
    with open("runs/quality-events.jsonl", "w") as f:
        for rec in mem.get_finished_logs():
            lr = rec.log_record
            f.write(json.dumps({"event": lr.event_name, "trace_id": format(lr.trace_id, "032x"),
                                "span_id": format(lr.span_id, "016x"),
                                "attributes": dict(lr.attributes)}) + "\n")
    print(f"events written: {len(mem.get_finished_logs())}; judge calls made: {llm.usage.calls},"
          f" spend: ${llm.usage.cost_usd:.4f}")
    if args.phoenix:
        r = requests.post(f"{args.phoenix}/v1/span_annotations", json={"data": annotations},
                          timeout=10)
        print("phoenix annotations:", r.status_code, r.text[:120])


if __name__ == "__main__":
    main()

"""Offline tests: no model download, no LLM calls."""
import json
import random

import pytest

from freightparse import datagen
from freightparse.dataset import build_splits, to_trl
from freightparse.metrics import aggregate, paired_bootstrap, score_one
from freightparse.prompts import target
from freightparse.schema import FIELDS, Shipment, parse

GOLD = {"intent": "book_pickup", "reference": None, "pickup_date": "2026-03-03",
        "origin_postcode": "LS11 5QR", "destination_postcode": "B6 7EU", "pieces": 4,
        "weight_kg": 620, "service": "express", "hazardous": False}


def test_parse_strips_fences_and_validates():
    rec, st = parse("Sure!\n```json\n" + json.dumps(GOLD) + "\n```")
    assert st == "ok" and rec["pieces"] == 4


@pytest.mark.parametrize("bad,status", [
    ("no json here", "no_json"),
    ('{"intent": "book_pickup",}', "bad_json"),
    (json.dumps(GOLD | {"intent": "teleport"}), "schema"),
    (json.dumps(GOLD | {"extra": 1}), "schema"),
    (json.dumps(GOLD | {"pieces": "4"}), "schema"),           # strict: no string->int coercion
    (json.dumps({k: v for k, v in GOLD.items() if k != "service"}), "schema"),  # all keys required
])
def test_parse_failures(bad, status):
    assert parse(bad)[1] == status


def test_field_scoring_counts_hallucination_and_miss():
    pred = GOLD | {"reference": "KF1111111", "weight_kg": None, "origin_postcode": "ls115qr"}
    s = score_one(GOLD, pred)
    assert s["fields"]["origin_postcode"] == (1, 0, 0)      # normalised postcode still matches
    assert s["fields"]["reference"] == (0, 1, 0)            # hallucinated: FP only
    assert s["fields"]["weight_kg"] == (0, 0, 1)            # missed: FN only
    assert s["exact"] == 0


def test_perfect_and_empty_predictions():
    m = aggregate([score_one(GOLD, GOLD)], ["ok"])
    assert m["micro_f1"] == 1.0 and m["exact_match"] == 1.0
    m = aggregate([score_one(GOLD, None)], ["no_json"])
    assert m["micro_f1"] == 0.0 and m["json_valid"] == 0.0


def test_paired_bootstrap_detects_a_clear_win():
    good = [score_one(GOLD, GOLD)] * 30
    bad = [score_one(GOLD, None)] * 30
    r = paired_bootstrap(bad, good, ["no_json"] * 30, ["ok"] * 30, iters=200)
    assert r["mean_diff"] == 1.0 and r["p_b_not_better"] == 0.0


def test_sampled_labels_are_schema_valid_and_consistent():
    rng = random.Random(0)
    for _ in range(300):
        g, h = datagen.sample_label(rng)
        Shipment.model_validate(g)
        assert list(g) == FIELDS
        assert (g["reference"] is None) == (g["intent"] == "book_pickup")
        if g["intent"] == "book_pickup":
            assert "write_date_as" in h and "weight_as" in h


def test_check_message_catches_missing_and_extra_reference():
    g = {f: None for f in FIELDS} | {"intent": "track", "reference": "KF1234567"}
    assert datagen.check_message(g, "Where is my parcel KF1234567 please, it is late again " * 2) == []
    assert "reference KF1234567 not found" in datagen.check_message(g, "where is my parcel " * 5)[0]
    assert datagen.check_message(GOLD, "book from LS11 5QR to B6 7EU ref KF7654321 " * 3)


def test_generate_and_split_with_fake_llm(tmp_path, monkeypatch):
    class FakeLLM:
        class usage:
            cost_usd = 0.0
            seconds = 0.0

        def complete(self, prompt, system=""):
            items = json.loads(prompt.split("Items:\n")[1].split("\n\nReturn")[0])
            out = []
            for it in items:
                f = it["facts"]
                words = " ".join(str(v) for v in f.values()) + " " + it["id"].replace("-", " ")
                out.append({"id": it["id"], "message": f"Hello team, please help with this request today: {words} many thanks and kind regards from us"})
            return json.dumps(out)

    monkeypatch.setattr(datagen, "get_llm", lambda: FakeLLM())
    stats = datagen.generate(tmp_path / "raw.jsonl", n_per_persona=40, cache_dir=tmp_path / "c")
    assert stats["calls"] == 60 and stats["rejected"] == 0
    again = datagen.generate(tmp_path / "raw.jsonl", n_per_persona=40, cache_dir=tmp_path / "c")
    assert again["calls"] == 0 and again["cached"] == 60    # cache makes reruns free
    rep = build_splits(tmp_path / "raw.jsonl", tmp_path / "splits", near_dup=0.99)
    assert rep["test_iid"] == 64 and rep["test_ood"] == 120 and rep["val"] == 40
    personas_train = {json.loads(l)["persona"] for l in (tmp_path / "splits/train.jsonl").open()}
    personas_ood = {json.loads(l)["persona"] for l in (tmp_path / "splits/test_ood.jsonl").open()}
    assert not personas_train & personas_ood                # split by template: no persona leaks


def test_trl_row_shape_and_target_roundtrip():
    row = to_trl({"message": "hi", "gold": GOLD})
    assert [m["role"] for m in row["prompt"]] == ["system", "user"]
    assert row["completion"][0]["role"] == "assistant"
    assert parse(target(GOLD)) == (Shipment.model_validate(GOLD).model_dump(), "ok")

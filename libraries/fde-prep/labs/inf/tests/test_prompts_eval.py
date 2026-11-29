from servekit import evalset
from servekit.prompts import POLICY, make_messages


def test_prompts_are_deterministic_and_vary_by_index():
    assert make_messages(1) == make_messages(1)
    assert make_messages(1) != make_messages(2)


def test_shared_prefix_controls_cacheability():
    shared = [make_messages(i)[0]["content"] for i in range(3)]
    unique = [make_messages(i, shared_prefix=False)[0]["content"] for i in range(3)]
    assert len(set(shared)) == 1 and shared[0] == POLICY
    assert len(set(unique)) == 3 and all(u.startswith("Ticket ") for u in unique)


def test_history_length_knob():
    short = make_messages(0, history_events=0)[1]["content"]
    long = make_messages(0, history_events=60)[1]["content"]
    assert len(long) > len(short) + 60 * 40


def test_eval_set_is_balanced():
    items = evalset.load()
    assert len(items) == 36
    for lab in evalset.LABELS:
        assert sum(it["intent"] == lab for it in items) == 6


def test_parse_takes_first_label_and_tolerates_noise():
    assert evalset.parse("Label: damaged_item.") == "damaged_item"
    assert evalset.parse("where is parcel") == "where_is_parcel"
    assert evalset.parse("redelivery (not address_change)") == "redelivery"
    assert evalset.parse("I am not sure") is None

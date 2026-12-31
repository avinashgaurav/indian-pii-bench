import json
from pathlib import Path

from bench.adapters.base import utf16_to_cp
from bench.adapters.node_adapters import align_redacted
from bench.checksums import gstin_ok, luhn_ok, verhoeff_ok
from bench.labels import ALL_LABELS
from bench.scoring import score

ROOT = Path(__file__).resolve().parents[1]


def test_checksums():
    assert gstin_ok("27AAPFU0939F1ZV") and not gstin_ok("27AAPFU0939F1ZW")
    assert verhoeff_ok("234567890124") and not verhoeff_ok("234567890125")
    assert luhn_ok("4111111111111111") and not luhn_ok("4111111111111112")


def test_dataset_ids_are_checksum_valid_and_decoys_fail():
    cases = [json.loads(l) for l in open(ROOT / "data/cases.jsonl", encoding="utf-8")]
    deva = str.maketrans("०१२३४५६७८९", "0123456789")
    for c in cases:
        for s in c["spans"]:
            digits = "".join(ch for ch in s["text"].translate(deva) if ch.isdigit())
            if c["category"] == "ocr_noise":
                continue  # OCR swaps can break the checksum on purpose
            if s["label"] in ("AADHAAR", "VID"):
                assert verhoeff_ok(digits), (c["id"], s)
            if s["label"] == "CARD":
                assert luhn_ok(digits), (c["id"], s)
            if s["label"] == "GSTIN":
                assert gstin_ok("".join(ch for ch in s["text"] if ch.isalnum())), (c["id"], s)
        for d in c["decoys"]:
            digits = "".join(ch for ch in d["text"] if ch.isdigit())
            if d["kind"] in ("AADHAAR_BAD", "VID_BAD"):
                assert not verhoeff_ok(digits)
            if d["kind"] == "CARD_BAD":
                assert not luhn_ok(digits)
            if d["kind"] == "GSTIN_BAD":
                assert not gstin_ok(d["text"])


def test_generator_is_reproducible():
    import subprocess, sys
    r = subprocess.run([sys.executable, str(ROOT / "scripts/generate.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_align_redacted():
    orig = "PAN ABCPE1234F, a/c 123456789 and UPI ravi@ybl."
    red = "PAN [PAN], a/c [ACCOUNT] and UPI [UPI]."
    got = [(orig[s:e], k) for s, e, k in align_redacted(orig, red)]
    assert got == [("ABCPE1234F", "pan"), ("123456789", "account"), ("ravi@ybl", "upi")]
    assert align_redacted("nothing here", "nothing here") == []


def test_utf16_offsets():
    t = "a\U0001F600b"  # emoji is 2 UTF-16 units
    assert utf16_to_cp(t, 3) == 2


def _case(cid, text, spans, decoys=()):
    return {"id": cid, "category": "x", "text": text, "decoys": list(decoys),
            "spans": [{"start": s, "end": e, "label": l} for s, e, l in spans]}


def test_scoring_exact_overlap_hidden_and_decoys():
    text = "PAN ABCPE1234F phone 98765 43210"
    c1 = _case("a", text, [(4, 14, "PAN"), (21, 32, "IN_PHONE")])
    c2 = _case("b", "Ticket 2345 6789 0125", [], [{"start": 7, "end": 21, "kind": "AADHAAR_BAD"}])
    preds = {
        "a": [{"start": 4, "end": 14, "label": "PAN"},              # exact
              {"start": 21, "end": 26, "label": "IN_PHONE"},         # overlap only, half hidden
              {"start": 27, "end": 32, "label": None}],              # unmapped, but hides the rest
        "b": [{"start": 7, "end": 21, "label": "AADHAAR"}],          # false flag on a decoy
    }
    r = score([c1, c2], preds)["overall"]
    assert r["exact"]["tp"] == 1 and r["exact"]["fn"] == 1
    assert r["overlap"]["tp"] == 2 and r["overlap"]["fp"] == 1
    assert r["hidden_recall"] == 1.0  # PAN fully, phone covered by mapped + unmapped spans together
    assert r["decoy_flag_rate"] == 1.0 and r["negative_flag_rate"] == 1.0


def test_min_score_filter():
    c = _case("a", "PAN ABCPE1234F", [(4, 14, "PAN")])
    preds = {"a": [{"start": 4, "end": 14, "label": "PAN", "score": 0.3}]}
    assert score([c], preds)["overall"]["exact"]["tp"] == 1
    assert score([c], preds, min_score=0.5)["overall"]["exact"]["tp"] == 0


def test_right_label_messy_and_supported():
    from bench.adapters import REGISTRY
    from bench.report import messy_hidden, speed_text
    text = "PAN ABCDE1234F and IFSC HDFC0123456"
    case = {"id": "x", "category": "ocr_noise", "text": text, "decoys": [], "spans": [
        {"start": 4, "end": 14, "label": "PAN"}, {"start": 24, "end": 35, "label": "IFSC"}]}
    split = {**case, "id": "y", "category": "split_format"}
    r = score([case, split], {"x": [{"start": 4, "end": 14, "label": "PAN"}, {"start": 24, "end": 35, "label": "UPI"}]})
    assert r["overall"]["right_label_rate"] == 0.5
    assert messy_hidden(r) == 0.5
    assert speed_text(0.02) == "under 0.1 s" and speed_text(None) == "not timed"
    for name, make in REGISTRY.items():
        ad = make()
        assert set(ad.supported or []) <= set(ALL_LABELS), name
        assert {v for v in ad.label_map.values() if v} <= set(ALL_LABELS), name


def test_openai_filter_decoding_keeps_an_id_whole():
    import pytest
    torch = pytest.importorskip("torch")
    from bench.adapters.hf_models import best_tag_path
    tags = ["O", "B-id", "I-id", "E-id", "S-id", "B-date", "I-date", "E-date", "S-date"]
    # Token by token the best tags are B-id, I-id, E-date, which is not a valid sequence.
    p = torch.full((3, len(tags)), 0.01)
    p[0, 1], p[1, 2], p[2, 7], p[2, 3] = 0.9, 0.9, 0.5, 0.4
    assert [tags[i] for i in best_tag_path(p.log(), tags)] == ["B-id", "I-id", "E-id"]


def test_names_and_addresses_do_not_change_the_id_numbers():
    text = "Asha Rao, 12, MG Road, PAN ABCPE1234F at Rock Garden"
    c = _case("a", text, [(0, 8, "PERSON"), (10, 21, "ADDRESS"), (27, 37, "PAN")], [{"start": 41, "end": 52, "kind": "PLACE"}])
    preds = {"a": [{"start": 0, "end": 8, "label": "PERSON"}, {"start": 10, "end": 12, "label": "ADDRESS"},
                   {"start": 14, "end": 21, "label": "ADDRESS"}, {"start": 41, "end": 52, "label": "ADDRESS"}]}
    o = score([c], preds)["overall"]
    assert o["gold_spans"] == 1 and o["hidden_recall"] == 0.0 and o["overlap"]["fp"] == 0
    assert o["names_hidden"] == 1.0 and o["addresses_hidden"] == 1.0  # the comma may stay visible
    assert o["decoys"] == 0 and o["name_lookalike_flag_rate"] == 1.0


def test_pairs_join_both_tools():
    from bench.pairs import rates, tally
    c = {**_case("a", "PAN ABCPE1234F ref 123456", [(4, 14, "PAN")], [{"start": 19, "end": 25, "kind": "ORDER_ID"}]), "template": "t"}
    a, b = {"a": [{"start": 4, "end": 9, "label": "PAN"}]}, {"a": [{"start": 9, "end": 25, "label": "CARD"}]}
    h = list(tally([c], a))
    assert rates(tally([c], a), h) == (0.0, 0.0) and rates(tally([c], a, b), h) == (1.0, 1.0)


def test_look_alikes_count_under_any_label_except_dates_and_inner_pans():
    text = "ref 19BORPJ0839Z9Z6 on 01/02/2026 ticket 2345 6789 0125"
    dec = [{"start": 4, "end": 19, "kind": "GSTIN_BAD"}, {"start": 23, "end": 33, "kind": "DATE"}, {"start": 41, "end": 55, "kind": "AADHAAR_BAD"}]
    c = _case("a", text, [], dec)
    pan, date = {"start": 6, "end": 16, "label": "PAN"}, {"start": 23, "end": 33, "label": None}
    assert score([c], {"a": [pan, date]})["overall"]["decoy_flag_rate"] == 0.0
    assert score([c], {"a": [{"start": 41, "end": 55, "label": "PERSON"}]})["overall"]["decoy_flag_rate"] == 0.5

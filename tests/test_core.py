import json
from pathlib import Path

from bench.adapters.base import utf16_to_cp
from bench.adapters.node_adapters import align_redacted
from bench.checksums import gstin_ok, luhn_ok, verhoeff_ok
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

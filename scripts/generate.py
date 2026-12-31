"""Generate data/cases.jsonl: synthetic Indian PII test cases.

Everything here is made up. Names are random first name + surname pairs, and every ID is produced by a seeded
random generator. Aadhaar and VID numbers pass the Verhoeff check so tools treat them as real, but they were
not copied from real people.

Run:  python scripts/generate.py            (writes data/cases.jsonl)
      python scripts/generate.py --check    (regenerates and fails if the file would change)

Template syntax: "{LABEL}" inserts a gold PII value, "{~KIND}" inserts a decoy (looks like PII, is not),
"{=word}" inserts a word from a list. {=name} and {=first} are gold PERSON values, the rest are plain filler. Spans are recorded as Python string
indices (Unicode code points).
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from bench.checksums import (  # noqa: E402
    gstin_check_char, luhn_check_digit, luhn_ok, verhoeff_check_digit, verhoeff_ok,
)

import templates_v1 as v1  # noqa: E402

SEED = 20261231
LABELS = ["AADHAAR", "VID", "PAN", "GSTIN", "UPI", "IFSC", "BANK_ACCOUNT", "IN_PHONE", "PASSPORT", "VOTER_ID",
          "DRIVING_LICENCE", "VEHICLE_REG", "EMAIL", "CARD", "PERSON", "ADDRESS"]

DEVA_DIGITS = str.maketrans("0123456789", "०१२३४५६७८९")

FIRST = ["Aarav", "Priya", "Rohan", "Ananya", "Vikram", "Sneha", "Arjun", "Kavya", "Rahul", "Meera", "Siddharth",
         "Pooja", "Karan", "Divya", "Aditya", "Neha", "Manish", "Ishita", "Suresh", "Lakshmi", "Farhan", "Zoya",
         "Gurpreet", "Harleen", "Tenzin", "Anjali", "Deepak", "Revathi", "Sanjay", "Nandini", "Imran", "Fatima",
         "Joseph", "Mary", "Rakesh", "Swati", "Abhishek", "Bhavna", "Kiran", "Ritu"]
LAST = ["Sharma", "Iyer", "Patel", "Reddy", "Gupta", "Nair", "Singh", "Das", "Mehta", "Khan", "Joshi", "Menon",
        "Banerjee", "Kulkarni", "Chatterjee", "Rao", "Pillai", "Verma", "Agarwal", "Desai", "Bhat", "Mishra",
        "Fernandes", "Sheikh", "Gill", "Naidu", "Kapoor", "Bose", "Yadav", "Thakur"]
FIRST += v1.MORE_FIRST
LAST += v1.MORE_LAST
CITIES = ["Pune", "Bengaluru", "Chennai", "Kolkata", "Jaipur", "Lucknow", "Kochi", "Indore", "Nagpur", "Patna",
          "Hyderabad", "Ahmedabad", "Bhopal", "Mysuru", "Surat"]
BANKS = [("SBIN", "State Bank of India"), ("HDFC", "HDFC Bank"), ("ICIC", "ICICI Bank"), ("UTIB", "Axis Bank"),
         ("PUNB", "Punjab National Bank"), ("BARB", "Bank of Baroda"), ("CNRB", "Canara Bank"),
         ("KKBK", "Kotak Mahindra Bank"), ("IDIB", "Indian Bank"), ("UBIN", "Union Bank of India"),
         ("YESB", "Yes Bank"), ("IDFB", "IDFC First Bank"), ("INDB", "IndusInd Bank"), ("FDRL", "Federal Bank")]
UPI_HANDLES = ["ybl", "okaxis", "okhdfcbank", "oksbi", "okicici", "paytm", "upi", "ibl", "axl", "apl", "yapl",
               "ptyes", "ptsbi", "pthdfc", "axisbank", "icici", "sbi", "kotak", "freecharge", "jupiteraxis", "fam",
               "slice", "waaxis", "hdfcbank", "idfcbank", "indus", "kmbl"]
EMAIL_DOMAINS = ["gmail.com", "yahoo.co.in", "rediffmail.com", "outlook.com", "hotmail.com", "zohomail.in",
                 "example.in", "mail.example.org"]
# Domains whose first label is also a UPI bank handle. Emails on them must NOT be read as UPI IDs.
UPI_LOOKALIKE_DOMAINS = ["hsbc.com", "sbi.co.in", "paytm.com", "icici.com", "kotak.com", "axisbank.com",
                         "ybl.in", "upi.org.in", "okaxis.co"]
STATES_GST = ["27", "29", "07", "33", "24", "09", "19", "32", "36", "06", "08", "23"]
STATE_RTO = ["MH", "KA", "DL", "TN", "GJ", "UP", "WB", "KL", "TS", "HR", "RJ", "MP", "PB", "AP", "BR"]

# OCR confusions: digit -> look-alike letter, letter -> look-alike digit.
OCR_DIGIT = {"0": "O", "1": "l", "5": "S", "8": "B", "2": "Z", "6": "G"}
OCR_ALPHA = {"O": "0", "I": "1", "S": "5", "B": "8", "Z": "2", "G": "6", "L": "1"}


class Gen:
    def __init__(self, seed: int):
        self.r = random.Random(seed)
        self.case_bank = None  # one bank per case, so the bank name and the IFSC prefix agree
        self.lang = "en"  # language of the current case, for names and addresses

    def bank(self):
        if self.case_bank is None:
            self.case_bank = self.r.choice(BANKS)
        return self.case_bank

    # ---------- raw values ----------
    def digits(self, n: int, first_nonzero=True) -> str:
        s = str(self.r.randint(1, 9)) if first_nonzero else str(self.r.randint(0, 9))
        return s + "".join(str(self.r.randint(0, 9)) for _ in range(n - 1))

    def aadhaar_raw(self) -> str:
        p = str(self.r.randint(2, 9)) + self.digits(10, first_nonzero=False)
        return p + verhoeff_check_digit(p)

    def vid_raw(self) -> str:
        p = self.digits(15)
        return p + verhoeff_check_digit(p)

    def pan_raw(self, kind=None) -> str:
        L = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        kind = kind or self.r.choice("PPPPPPCHFATBLJG")
        return ("".join(self.r.choice(L) for _ in range(3)) + kind + self.r.choice(L)
                + self.digits(4, first_nonzero=False) + self.r.choice(L))

    def gstin_raw(self) -> str:
        first14 = self.r.choice(STATES_GST) + self.pan_raw(self.r.choice("CFPPCT")) + self.r.choice("123456789A") + "Z"
        return first14 + gstin_check_char(first14)

    def phone_raw(self) -> str:
        return str(self.r.randint(6, 9)) + self.digits(9, first_nonzero=False)

    def card_raw(self) -> str:
        kind = self.r.choice(["visa", "visa", "mc", "rupay", "rupay", "amex"])
        if kind == "amex":
            p = self.r.choice(["34", "37"]) + self.digits(12, first_nonzero=False)
        else:
            pre = {"visa": "4", "mc": str(self.r.randint(51, 55)), "rupay": self.r.choice(["60", "6521", "6522", "81", "82"])}[kind]
            p = pre + self.digits(15 - len(pre), first_nonzero=False)
        return p + luhn_check_digit(p)

    def account_raw(self) -> str:
        while True:
            n = self.r.choice([9, 10, 11, 11, 12, 12, 13, 14, 14, 15, 16, 18])
            a = self.digits(n)
            # Keep gold labels unambiguous: an account number that also passes Verhoeff (12 digits) or Luhn
            # (13 to 19 digits) is re-drawn.
            if n == 12 and verhoeff_ok(a):
                continue
            if n >= 13 and luhn_ok(a):
                continue
            return a

    def ifsc_raw(self) -> str:
        code, _ = self.bank()
        return code + "0" + self.digits(6, first_nonzero=False)

    def upi_raw(self, handle=None) -> str:
        handle = handle or self.r.choice(UPI_HANDLES)
        style = self.r.random()
        f, l = self.r.choice(FIRST).lower(), self.r.choice(LAST).lower().replace("'", "")
        if style < 0.25:
            user = self.phone_raw()
        elif style < 0.5:
            user = f + "." + l
        elif style < 0.75:
            user = f + str(self.r.randint(1, 999))
        else:
            user = f + l[:3] + "-" + str(self.r.randint(10, 99))
        return f"{user}@{handle}"

    def email_raw(self, domains=None) -> str:
        f, l = self.r.choice(FIRST).lower(), self.r.choice(LAST).lower().replace("'", "")
        user = self.r.choice([f"{f}.{l}", f"{f}{l[0]}{self.r.randint(1, 99)}", f"{f}_{l}", f"{l}.{f}{self.r.randint(80, 99)}"])
        return f"{user}@{self.r.choice(domains or EMAIL_DOMAINS)}"

    def passport_raw(self) -> str:
        return self.r.choice("ABCDEFGHJKLMNPRSTUVW") + str(self.r.randint(1, 9)) + self.digits(5, first_nonzero=False) + str(self.r.randint(1, 9))

    def voter_raw(self) -> str:
        return "".join(self.r.choice("ABCDEFGHJKLMNPRSTUVWXYZ") for _ in range(3)) + self.digits(7, first_nonzero=False)

    def dl_parts(self):
        st = self.r.choice(STATE_RTO)
        return st, f"{self.r.randint(1, 50):02d}", str(self.r.randint(1995, 2024)), self.digits(7, first_nonzero=False)

    def vehicle_parts(self):
        st = self.r.choice(STATE_RTO)
        L = "ABCDEFGHJKLMNPRSTUVWXYZ"
        return st, f"{self.r.randint(1, 50):02d}", "".join(self.r.choice(L) for _ in range(self.r.choice([1, 2, 2]))), f"{self.r.randint(1, 9999):04d}"

    def address(self) -> str:
        r = self.r
        if self.lang == "hi":
            city = r.choice(list(v1.HI_CITY_AREAS))
            return f"मकान नं. {r.randint(1, 400)}, गली नं. {r.randint(1, 20)}, {r.choice(v1.HI_CITY_AREAS[city])}, {city}"
        city = r.choice(list(v1.CITY_AREAS))
        areas, pin = v1.CITY_AREAS[city]
        area, tail = r.choice(areas), r.choice([f"{city} {pin}{r.randint(1, 99):03d}", f"{city} - {pin}{r.randint(1, 99):03d}", city])
        if self.lang == "hinglish":
            return r.choice([f"makaan no {r.randint(1, 400)}, gali no {r.randint(1, 20)}, {area}, {city}",
                             f"flat {r.randint(1, 20)}0{r.randint(1, 8)}, {r.choice(v1.BUILDINGS)}, {area}, {city}"])
        return r.choice([
            f"Flat {r.randint(1, 20)}0{r.randint(1, 8)}, {r.choice(v1.BUILDINGS)}, {r.choice(v1.STREETS)}, {area}, {tail}",
            f"{r.randint(1, 400)}, {r.choice(v1.STREETS)}, {area}, {tail}",
            f"House No. {r.randint(1, 400)}, {r.choice(v1.STREETS)}, {area}, {tail}",
            f"{r.choice('ABCD')}-{r.randint(101, 1204)}, {r.choice(v1.BUILDINGS)}, {area}, {tail}",
        ])

    # ---------- formatting per mode ----------
    def fmt(self, label: str, mode: str) -> str:
        r = self.r
        if label == "AADHAAR":
            a = self.aadhaar_raw()
            g = [a[:4], a[4:8], a[8:]]
            if mode == "split":
                return r.choice(["\n".join(g), f"{g[0]} {g[1]}\n{g[2]}", ".".join(g), f"{a[:2]} {a[2:6]} {a[6:]}",
                                 " ".join(a[i:i + 3] for i in range(0, 12, 3)), f"{g[0]} - {g[1]} - {g[2]}"])
            out = r.choice([" ".join(g), " ".join(g), a, "-".join(g)])
        elif label == "VID":
            v = self.vid_raw()
            g = [v[i:i + 4] for i in range(0, 16, 4)]
            if mode == "split":
                return r.choice(["\n".join([" ".join(g[:2]), " ".join(g[2:])]), "-".join(g), ".".join(g)])
            out = r.choice([" ".join(g), " ".join(g), v])
        elif label == "PAN":
            p = self.pan_raw()
            if mode == "split":
                return r.choice([f"{p[:5]} {p[5:9]} {p[9]}", f"{p[:5]}-{p[5:9]}-{p[9]}", " ".join(p), f"{p[:5]}\n{p[5:]}"])
            out = p if r.random() < 0.85 else p.lower()
        elif label == "GSTIN":
            g = self.gstin_raw()
            if mode == "split":
                return r.choice([f"{g[:2]} {g[2:12]} {g[12:]}", f"{g[:2]}-{g[2:12]}-{g[12:]}", f"{g[:7]}\n{g[7:]}"])
            out = g
        elif label == "IN_PHONE":
            p = self.phone_raw()
            if mode == "split":
                return r.choice([f"{p[:3]}-{p[3:6]}-{p[6:]}", f"{p[:5]}\n{p[5:]}", f"+91 {p[:2]} {p[2:6]} {p[6:]}",
                                 f"{p[:3]}.{p[3:6]}.{p[6:]}", f"({p[:3]}) {p[3:6]} {p[6:]}", " ".join(p)])
            if mode == "deva":
                out = r.choice([p, f"{p[:5]} {p[5:]}", f"+91 {p}"])
            else:
                out = r.choice([f"+91 {p[:5]} {p[5:]}", f"+91-{p}", p, p, f"{p[:5]} {p[5:]}", f"+91{p}", f"0{p}"])
        elif label == "CARD":
            c = self.card_raw()
            if len(c) == 15:
                g = [c[:4], c[4:10], c[10:]]
            else:
                g = [c[i:i + 4] for i in range(0, 16, 4)]
            if mode == "split":
                return r.choice(["\n".join([" ".join(g[:2]), " ".join(g[2:])]), ".".join(g), "  ".join(g)])
            out = r.choice([" ".join(g), " ".join(g), "-".join(g), c])
        elif label == "BANK_ACCOUNT":
            a = self.account_raw()
            if mode == "split":
                h = len(a) // 2
                return r.choice([f"{a[:h]}\n{a[h:]}", " ".join(a[i:i + 4] for i in range(0, len(a), 4)),
                                 "-".join(a[i:i + 4] for i in range(0, len(a), 4))])
            out = a if r.random() < 0.85 else " ".join(a[i:i + 4] for i in range(0, len(a), 4))
        elif label == "IFSC":
            out = self.ifsc_raw()
            if mode == "split":
                return r.choice([f"{out[:4]} {out[4:]}", f"{out[:4]}-{out[4:]}", f"{out[:4]} 0 {out[5:]}"])
            if r.random() < 0.1:
                out = out.lower()
        elif label == "UPI":
            out = self.upi_raw()
            if mode == "split":
                u, h = out.split("@")
                return r.choice([f"{u} @{h}", f"{u}@ {h}", f"{u} @ {h}"])
        elif label == "EMAIL":
            out = self.email_raw()
            if mode == "split":
                u, h = out.split("@")
                return r.choice([f"{u} @ {h}", f"{u}@\n{h}", f"{u} [at] {h.replace('.', ' [dot] ')}"])
        elif label == "PASSPORT":
            out = self.passport_raw()
            if mode == "split":
                return r.choice([f"{out[:1]} {out[1:]}", f"{out[:4]} {out[4:]}", f"{out[:1]}-{out[1:]}"])
        elif label == "VOTER_ID":
            out = self.voter_raw()
            if mode == "split":
                return r.choice([f"{out[:3]} {out[3:]}", f"{out[:3]}-{out[3:]}", f"{out[:3]}/{out[3:]}"])
        elif label == "DRIVING_LICENCE":
            st, rto, yr, n = self.dl_parts()
            if mode == "split":
                return r.choice([f"{st}-{rto}-{yr}-{n}", f"{st}{rto}\n{yr}{n}", f"{st} {rto} {yr} {n}"])
            out = r.choice([f"{st}{rto} {yr}{n}", f"{st}-{rto}{yr}{n}", f"{st}{rto}{yr}{n}", f"{st}{rto} {yr} {n}"])
        elif label == "VEHICLE_REG":
            st, rto, ser, num = self.vehicle_parts()
            if r.random() < 0.1:
                L = "ABCDEFGHJKLMNPRSTUVWXYZ"
                v = [f"{r.randint(21, 25)}", "BH", num, r.choice(L) + r.choice(L)]
            else:
                v = [st, rto, ser, num]
            if mode == "split":
                return r.choice(["-".join(v), f"{v[0]} {v[1]}\n{v[2]} {v[3]}", ".".join(v)])
            out = r.choice([" ".join(v), "".join(v), "-".join(v), " ".join(v)])
        elif label == "ADDRESS":
            return self.address()
        else:
            raise ValueError(label)
        if mode == "ocr":
            out = self.ocr(out)
        elif mode == "deva":
            out = out.translate(DEVA_DIGITS)
        return out

    def ocr(self, s: str) -> str:
        """At least one OCR look-alike swap, sometimes a stray or missing space."""
        chars = list(s)
        idx = [i for i, c in enumerate(chars) if c in OCR_DIGIT or c in OCR_ALPHA]
        if idx:
            for i in self.r.sample(idx, k=min(len(idx), self.r.choice([1, 1, 2, 3]))):
                c = chars[i]
                chars[i] = OCR_DIGIT.get(c, OCR_ALPHA.get(c, c))
        out = "".join(chars)
        roll = self.r.random()
        if roll < 0.3 and " " in out:
            out = out.replace(" ", "", 1)
        elif roll < 0.55 and len(out) > 6:
            k = self.r.randint(2, len(out) - 2)
            if out[k - 1] != " " and out[k] != " ":
                out = out[:k] + " " + out[k:]
        return out

    # ---------- decoys (negatives) ----------
    def decoy(self, kind: str) -> str:
        r = self.r
        if kind == "AADHAAR_BAD":
            while True:
                a = str(r.randint(2, 9)) + self.digits(11, first_nonzero=False)
                if not verhoeff_ok(a) and not luhn_ok(a):
                    break
            return r.choice([f"{a[:4]} {a[4:8]} {a[8:]}", a, f"{a[:4]}-{a[4:8]}-{a[8:]}"])
        if kind == "CARD_BAD":
            while True:
                c = r.choice(["4", "5", "6"]) + self.digits(15, first_nonzero=False)
                if not luhn_ok(c) and not verhoeff_ok(c):
                    break
            return r.choice([" ".join(c[i:i + 4] for i in range(0, 16, 4)), c, "-".join(c[i:i + 4] for i in range(0, 16, 4))])
        if kind == "VID_BAD":
            while True:
                v = self.digits(16)
                if not verhoeff_ok(v) and not luhn_ok(v):
                    break
            return " ".join(v[i:i + 4] for i in range(0, 16, 4))
        if kind == "GSTIN_BAD":
            g = self.gstin_raw()
            bad = r.choice([c for c in "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ" if c != g[14]])
            return g[:14] + bad
        if kind == "ORDER_ID":
            return r.choice([f"OD{self.digits(15)}", f"#{self.digits(7)}-{self.digits(7)}", f"ORD-{r.randint(2024, 2026)}-{self.digits(6)}",
                             f"{self.digits(3)}-{self.digits(7)}-{self.digits(7)}"])
        if kind == "INVOICE_PHONELIKE":
            while True:
                v = str(r.randint(6, 9)) + self.digits(9, first_nonzero=False)
                return v
        if kind == "PNR":
            return self.digits(10, first_nonzero=True)
        if kind == "AWB":
            while True:
                v = self.digits(12)
                if not verhoeff_ok(v):
                    return v
        if kind == "TXN_REF":
            while True:
                v = self.digits(12)
                if not verhoeff_ok(v):
                    return v
        if kind == "PINCODE":
            return str(r.randint(110001, 855999))
        if kind == "AMOUNT":
            return r.choice([f"Rs {r.randint(1, 99)},{r.randint(10, 99)},{r.randint(100, 999)}",
                             f"₹{r.randint(1, 9)},{r.randint(10, 99)},{r.randint(100, 999)}.00", f"INR {r.randint(1000, 999999)}"])
        if kind == "DATE":
            return r.choice([f"{r.randint(1, 28):02d}/{r.randint(1, 12):02d}/{r.randint(2020, 2026)}",
                             f"{r.randint(2020, 2026)}-{r.randint(1, 12):02d}-{r.randint(1, 28):02d}"])
        if kind == "SKU_IFSCLIKE":
            # 4 letters + 0 + 6: exactly the IFSC shape, but a product code, with a non-bank prefix.
            return "".join(r.choice("QWXZJV") for _ in range(4)) + "0" + self.digits(6, first_nonzero=False)
        if kind == "EMPLOYEE_ID":
            return r.choice([f"EMP{self.digits(6)}", f"E-{self.digits(5)}", f"TCS{self.digits(7)}"])
        if kind == "CIN":
            return f"U{self.digits(5)}{r.choice(STATE_RTO)}{r.randint(2005, 2024)}PTC{self.digits(6)}"
        if kind == "VERSION":
            return f"v{r.randint(1, 9)}.{r.randint(0, 20)}.{r.randint(0, 99)}"
        if kind == "TOLLFREE":
            return f"1800 {self.digits(3)} {self.digits(4)}"
        if kind == "PHONE_SHORT":
            return self.digits(8)
        if kind in ("BRAND", "PLACE", "FESTIVAL"):
            return r.choice({"BRAND": v1.BRANDS, "PLACE": v1.PLACES, "FESTIVAL": v1.FESTIVALS}[kind])
        if kind == "COMMIT":
            return "".join(r.choice("0123456789abcdef") for _ in range(12))
        raise ValueError(kind)

    def word(self, kind: str) -> str:
        r = self.r
        if kind in ("name", "first") and self.lang in v1.LANGS:
            names = [n.split() for n in v1.LANGS[self.lang]["names"]]
            first = r.choice(names)[0]
            return f"{first} {r.choice(names)[1]}" if kind == "name" else first
        if kind == "name":
            return f"{r.choice(FIRST)} {r.choice(LAST)}"
        if kind == "first":
            return r.choice(FIRST)
        if kind == "city":
            return r.choice(CITIES)
        if kind == "bank":
            return self.bank()[1]
        if kind == "amt":
            return str(r.choice([250, 499, 500, 1200, 1500, 2000, 3450, 5000, 12000, 25000]))
        if kind == "handle":
            return r.choice(UPI_HANDLES)
        if kind == "lookalike_email":
            return self.email_raw(UPI_LOOKALIKE_DOMAINS)
        raise ValueError(kind)


TOKEN = re.compile(r"\{(~?|=?)([A-Za-z_]+)\}")


def build(gen: Gen, template: str, mode: str, lang: str = "en"):
    """Fill a template. Returns text, gold spans and decoy spans."""
    out, spans, decoys, pos = [], [], [], 0
    gen.case_bank, gen.lang = None, lang
    for m in TOKEN.finditer(template):
        lit = template[pos:m.start()]
        out.append(lit)
        prefix, name = m.group(1), m.group(2)
        cur = sum(len(x) for x in out)
        if prefix == "~":
            v = gen.decoy(name)
            decoys.append({"start": cur, "end": cur + len(v), "kind": name})
        elif prefix == "=":
            if name == "lookalike_email":
                v = gen.word(name)
                spans.append({"start": cur, "end": cur + len(v), "label": "EMAIL"})
            else:
                v = gen.word(name)
                if name in ("name", "first"):
                    spans.append({"start": cur, "end": cur + len(v), "label": "PERSON"})
        else:
            v = gen.fmt(name, mode)
            spans.append({"start": cur, "end": cur + len(v), "label": name})
        out.append(v)
        pos = m.end()
    out.append(template[pos:])
    text = "".join(out)
    for s in spans + decoys:
        s["text"] = text[s["start"]:s["end"]]
    return text, spans, decoys


# ---------------------------------------------------------------------------------------------------------------
# Templates per category: (template, lang, style)
# ---------------------------------------------------------------------------------------------------------------

CLEAN_EN = [
    ("Name: {=name}\nAadhaar No: {AADHAAR}\nPAN: {PAN}\nMobile: {IN_PHONE}\nEmail: {EMAIL}", "en", "form"),
    ("Applicant {=name}, PAN {PAN}, date of birth 14/08/1991, resides in {=city}.", "en", "form"),
    ("KYC form\nFull name: {=name}\nPassport number: {PASSPORT}\nVoter ID (EPIC): {VOTER_ID}", "en", "form"),
    ("Driving licence no. {DRIVING_LICENCE} issued at RTO {=city} to {=name}.", "en", "form"),
    ("Vehicle registration: {VEHICLE_REG}\nOwner: {=name}\nContact: {IN_PHONE}", "en", "form"),
    ("Supplier GSTIN: {GSTIN}\nBilling contact: {EMAIL}", "en", "invoice"),
    ("Please update my Aadhaar Virtual ID {VID} in your records.", "en", "email"),
    ("Card details for refund: {CARD}, holder {=name}.", "en", "form"),
    ("Employee onboarding\nPAN: {PAN}\nAadhaar: {AADHAAR}\nSalary account: {BANK_ACCOUNT}\nIFSC: {IFSC}", "en", "form"),
    ("Dear Sir, my registered mobile number is {IN_PHONE} and email ID is {EMAIL}.", "en", "email"),
    ("Insurance claim for car {VEHICLE_REG}. Driver licence {DRIVING_LICENCE}.", "en", "form"),
    ("Passport {PASSPORT} expires next year; please renew before travel. Applicant: {=name}.", "en", "email"),
    ("Tax invoice issued by GSTIN {GSTIN} to {=name}, PAN {PAN}.", "en", "invoice"),
    ("Pay rent to UPI ID {UPI} by the 5th of each month.", "en", "notice"),
    ("Voter ID {VOTER_ID} linked to Aadhaar {AADHAAR} as per the form submitted in {=city}.", "en", "form"),
]

HINGLISH = [
    ("bhai mera aadhaar {AADHAAR} hai, kal tak bhej dena form", "hinglish", "chat"),
    ("Paise {UPI} pe bhej do yaar, {=amt} rs", "hinglish", "chat"),
    ("haan mera number {IN_PHONE} hai, call kar lena shaam ko", "hinglish", "chat"),
    ("PAN card no {PAN} hai mera, ITR file kar do please", "hinglish", "chat"),
    ("acc no {BANK_ACCOUNT} ifsc {IFSC} {=bank} wala, wahi pe daal dena", "hinglish", "chat"),
    ("Dear customer aapka OTP kisi ko na bataye. Aapke card {CARD} se Rs {=amt} kat gaye hai", "hinglish", "sms"),
    ("bro gpay kar de {UPI} pe, ya phir {IN_PHONE} pe phonepe", "hinglish", "chat"),
    ("mummy ka email {EMAIL} hai, usko bhi cc kar dena", "hinglish", "chat"),
    ("gaadi ka number {VEHICLE_REG} hai, challan check karo na", "hinglish", "chat"),
    ("licence no {DRIVING_LICENCE} hai, photo bhej raha hu", "hinglish", "chat"),
    ("Kal bank gaya tha, unhone VID {VID} maanga, maine de diya", "hinglish", "chat"),
    ("passport no {PASSPORT} likh lo, visa form mein chahiye", "hinglish", "chat"),
    ("voter id {VOTER_ID} hai mera, booth pe lekar jaana hai", "hinglish", "chat"),
    ("GST no {GSTIN} daal dena bill pe, warna input credit nahi milega", "hinglish", "chat"),
    ("{=first}: yaar {UPI} pe {=amt} bhej, dinner ka hisaab\n{=first}: ok done", "hinglish", "chat"),
]

INDIC = [
    ("मेरा आधार नंबर {AADHAAR} है और पैन {PAN} है।", "hi", "statement"),
    ("कृपया {UPI} पर ₹{=amt} भेज दें।", "hi", "chat"),
    ("खाता संख्या {BANK_ACCOUNT}, आईएफएससी कोड {IFSC}", "hi", "form"),
    ("मोबाइल: {IN_PHONE}, ईमेल: {EMAIL}", "hi", "form"),
    ("गाड़ी नंबर {VEHICLE_REG} का चालान कट गया है।", "hi", "chat"),
    ("पासपोर्ट संख्या {PASSPORT} वाले आवेदक कृपया संपर्क करें।", "hi", "notice"),
    ("मतदाता पहचान पत्र संख्या {VOTER_ID}", "hi", "form"),
    ("ड्राइविंग लाइसेंस {DRIVING_LICENCE} नवीनीकरण के लिए जमा किया गया।", "hi", "notice"),
    ("जीएसटीआईएन {GSTIN} के नाम से बिल बनाइए।", "hi", "chat"),
    ("माझा आधार क्रमांक {AADHAAR} आहे आणि मोबाईल {IN_PHONE} आहे.", "mr", "statement"),
    ("என் ஆதார் எண் {AADHAAR}. கைபேசி எண் {IN_PHONE}.", "ta", "statement"),
    ("আমার প্যান নম্বর {PAN} এবং মোবাইল {IN_PHONE}।", "bn", "statement"),
    ("నా ఆధార్ నంబర్ {AADHAAR}, ఫోన్ {IN_PHONE}.", "te", "statement"),
    ("મારો આધાર નંબર {AADHAAR} છે અને UPI {UPI} છે.", "gu", "statement"),
    ("ನನ್ನ ಆಧಾರ್ ಸಂಖ್ಯೆ {AADHAAR}. ಇಮೇಲ್ {EMAIL}.", "kn", "statement"),
    ("വാഹന നമ്പർ {VEHICLE_REG}, ലൈസൻസ് {DRIVING_LICENCE}.", "ml", "statement"),
    ("कार्ड नंबर {CARD} से भुगतान असफल रहा।", "hi", "sms"),
    ("वर्चुअल आईडी {VID} से ई-केवाईसी पूरा करें।", "hi", "notice"),
]

DEVA_DIGITS_T = [
    ("मेरा आधार नंबर {AADHAAR} है।", "hi", "statement"),
    ("मेरा मोबाइल नंबर {IN_PHONE} है, कभी भी फोन करें।", "hi", "chat"),
    ("खाता संख्या {BANK_ACCOUNT} में पैसे जमा करें।", "hi", "notice"),
    ("वर्चुअल आईडी {VID}", "hi", "form"),
    ("कार्ड संख्या {CARD} ब्लॉक कर दिया गया है।", "hi", "sms"),
    ("माझा मोबाईल क्रमांक {IN_PHONE} आहे.", "mr", "statement"),
    ("आधार: {AADHAAR}\nफोन: {IN_PHONE}", "hi", "form"),
    ("bhai mera number {IN_PHONE} hai", "hinglish", "chat"),
    ("माझा आधार क्रमांक {AADHAAR} आहे.", "mr", "statement"),
    ("बैंक खाता {BANK_ACCOUNT}, संपर्क {IN_PHONE}", "hi", "form"),
]

OCR_T = [
    ("GOVERNMENT OF INDIA\n{=name}\nDOB: 12/03/1988\n{AADHAAR}\nMera Aadhaar, Meri Pehchaan", "en", "ocr"),
    ("INCOME TAX DEPARTMENT\nPermanent Account Number\n{PAN}\n{=name}", "en", "ocr"),
    ("Scanned cheque: A/c No. {BANK_ACCOUNT} IFSC {IFSC}", "en", "ocr"),
    ("REPUBLIC OF INDIA PASSPORT No. {PASSPORT} Surname {=name}", "en", "ocr"),
    ("ELECTION COMMISSION OF INDIA IDENTITY CARD {VOTER_ID}", "en", "ocr"),
    ("Form 16 Employee PAN {PAN} Employer TAN not shown Employer GSTIN {GSTIN}", "en", "ocr"),
    ("Driving Licence DL No: {DRIVING_LICENCE} Valid till 2031", "en", "ocr"),
    ("Contact: {IN_PHONE} / {EMAIL}", "en", "ocr"),
    ("CARD NUMBER {CARD} VALID THRU 09/29", "en", "ocr"),
    ("RC BOOK Regn. No. {VEHICLE_REG} Owner {=name}", "en", "ocr"),
    ("VID: {VID}", "en", "ocr"),
    ("Pay via UPI: {UPI}", "en", "ocr"),
]

SPLIT_T = [
    ("Aadhaar:\n{AADHAAR}", "en", "form"),
    ("Call me on {IN_PHONE} after 6pm.", "en", "chat"),
    ("PAN (as on card): {PAN}", "en", "form"),
    ("GSTIN: {GSTIN}", "en", "invoice"),
    ("Account number {BANK_ACCOUNT}, IFSC {IFSC}", "en", "form"),
    ("Card: {CARD}", "en", "form"),
    ("VID {VID}", "en", "form"),
    ("Email me: {EMAIL}", "en", "chat"),
    ("Passport No. {PASSPORT}", "en", "form"),
    ("EPIC no. {VOTER_ID}", "en", "form"),
    ("DL no {DRIVING_LICENCE}", "en", "form"),
    ("Vehicle {VEHICLE_REG} parked at gate 2", "en", "notice"),
    ("UPI: {UPI}", "en", "chat"),
    ("mera number {IN_PHONE} save kar lo", "hinglish", "chat"),
]

CHECKSUM_FAIL_T = [
    ("Ticket {~AADHAAR_BAD} has been raised for your complaint.", "en", "sms"),
    ("Reference number: {~AADHAAR_BAD}", "en", "form"),
    ("Consignment {~CARD_BAD} is out for delivery.", "en", "sms"),
    ("Batch no. {~CARD_BAD}, mfg 03/2026", "en", "label"),
    ("Serial: {~VID_BAD}", "en", "label"),
    ("Form ref {~GSTIN_BAD} received on {~DATE}.", "en", "notice"),
    ("Txn ID {~AADHAAR_BAD} for {~AMOUNT} successful.", "en", "sms"),
    ("Order {~CARD_BAD} and ticket {~AADHAAR_BAD} are linked.", "en", "email"),
    ("aapka complaint no {~AADHAAR_BAD} hai, 48 ghante mein resolve hoga", "hinglish", "sms"),
    ("Meter number {~VID_BAD}, reading 04512 units", "en", "bill"),
    ("Document id {~GSTIN_BAD}", "en", "form"),
    ("Policy no. {~CARD_BAD} renewed till {~DATE}.", "en", "sms"),
]

NEAR_MISS_T = [
    ("Your order {~ORDER_ID} has shipped. Track with AWB {~AWB}.", "en", "sms"),
    ("Invoice No. {~INVOICE_PHONELIKE} dated {~DATE}, amount {~AMOUNT}", "en", "invoice"),
    ("PNR {~PNR}: train 12951 dep 16:35, coach B2 berth 34", "en", "sms"),
    ("Send the report to {=lookalike_email} by Friday.", "en", "email"),
    ("My work email is {=lookalike_email}, not my UPI.", "en", "chat"),
    ("Product code {~SKU_IFSCLIKE}, qty 3, {~AMOUNT}", "en", "invoice"),
    ("Ship to PIN {~PINCODE}, {=city}. Employee ID {~EMPLOYEE_ID}.", "en", "form"),
    ("Company CIN {~CIN}, registered office in {=city}.", "en", "notice"),
    ("Deployed {~VERSION} at commit {~COMMIT}.", "en", "chat"),
    ("Customer care {~TOLLFREE}, open 9am to 6pm.", "en", "notice"),
    ("UTR / txn ref {~TXN_REF} for {~AMOUNT}", "en", "sms"),
    ("Order #{~INVOICE_PHONELIKE} delivered. Rate us!", "en", "sms"),
    ("CC: {=lookalike_email}; Ref {~ORDER_ID}", "en", "email"),
    ("Landline ext {~PHONE_SHORT}, room 402", "en", "notice"),
]

UPI_T = [
    ("Pay to {UPI}", "en", "chat"),
    ("Scan QR or send to {UPI} (name: {=name})", "en", "notice"),
    ("UPI ID: {UPI}\nAmount: {=amt}", "en", "form"),
    ("refund {UPI} pe aayega 3-5 din mein", "hinglish", "chat"),
    ("Collect request from {UPI} for Rs {=amt} is pending.", "en", "sms"),
    ("Please pay {UPI} or {UPI}, both work.", "en", "chat"),
    ("Merchant VPA {UPI}, settled", "en", "sms"),
    ("Sent Rs.{=amt} to {UPI} via PhonePe. Not you? Call support.", "en", "sms"),
    ("Hi, my UPI is {UPI}. Email me at {=lookalike_email} if it fails.", "en", "chat"),
    ("donation {UPI} pe kar sakte hai", "hinglish", "chat"),
]

IFSC_T = [
    ("Bank: {=bank}\nA/c No: {BANK_ACCOUNT}\nIFSC: {IFSC}\nAccount holder: {=name}", "en", "form"),
    ("Kindly transfer to account {BANK_ACCOUNT} ({=bank}, IFSC {IFSC}).", "en", "email"),
    ("NEFT details: Beneficiary {=name}, Acct {BANK_ACCOUNT}, IFS Code {IFSC}, branch {=city}", "en", "form"),
    ("Salary credit account changed to {BANK_ACCOUNT}; new IFSC is {IFSC}.", "en", "email"),
    ("IFSC {IFSC} | Account {BANK_ACCOUNT} | Type: Savings", "en", "form"),
    ("Refund will be credited to a/c {BANK_ACCOUNT} at {IFSC}.", "en", "sms"),
    ("bank details: {BANK_ACCOUNT} / {IFSC}", "en", "chat"),
    ("Cheque returned: account {BANK_ACCOUNT}, MICR on file, IFSC {IFSC}.", "en", "notice"),
]

MIXED_T = [
    ("Hi team, onboarding {=name}. PAN {PAN}, Aadhaar {AADHAAR}, phone {IN_PHONE}, email {EMAIL}. "
     "Salary to {BANK_ACCOUNT} ({IFSC}). Reimbursements via {UPI}.", "en", "email"),
    ("Vendor: GSTIN {GSTIN}, contact {=name} ({IN_PHONE}), payout UPI {UPI}, bank {BANK_ACCOUNT}/{IFSC}.", "en", "form"),
    ("Accident report: vehicle {VEHICLE_REG}, driver {=name}, licence {DRIVING_LICENCE}, mobile {IN_PHONE}.", "en", "report"),
    ("Travel booking for {=name}: passport {PASSPORT}, card {CARD}, email {EMAIL}, phone {IN_PHONE}.", "en", "email"),
    ("Booth slip: {=name}, EPIC {VOTER_ID}, Aadhaar {AADHAAR}, mobile {IN_PHONE}.", "en", "form"),
    ("bhai details le: PAN {PAN}, aadhaar {AADHAAR}, upi {UPI}, number {IN_PHONE}", "hinglish", "chat"),
    ("Loan file {=name}: PAN {PAN}, VID {VID}, a/c {BANK_ACCOUNT}, IFSC {IFSC}, card {CARD}.", "en", "report"),
    ("नाम: {=name}, आधार: {AADHAAR}, पैन: {PAN}, मोबाइल: {IN_PHONE}, यूपीआई: {UPI}", "hi", "form"),
]

LLM_T = [
    ("Summarise this KYC email for the compliance team:\n\n---\nHello, I am {=name}. My PAN is {PAN} and Aadhaar is "
     "{AADHAAR}. You can reach me at {IN_PHONE}.\n---", "en", "prompt"),
    ("Extract the payee details as JSON from this message: \"send {=amt} to {UPI}, or bank {BANK_ACCOUNT} IFSC {IFSC}\"",
     "en", "prompt"),
    ("You are a support assistant. The user wrote: 'my card {CARD} was charged twice, my email is {EMAIL}'. "
     "Draft a polite reply.", "en", "prompt"),
    ("Translate to Hindi: My passport number is {PASSPORT} and my voter ID is {VOTER_ID}.", "en", "prompt"),
    ("Classify the intent of this chat: 'bhai {UPI} pe paise bhej, aur mera naya number {IN_PHONE} hai'", "hinglish", "prompt"),
    ("Check whether this invoice is valid: Seller GSTIN {GSTIN}, buyer PAN {PAN}, total Rs {=amt}.", "en", "prompt"),
    ("Fix the grammar: 'i has update my vehicle {VEHICLE_REG} and licence {DRIVING_LICENCE} in the app'", "en", "prompt"),
    ("Tool result (JSON): {\"customer\": \"{=name}\", \"aadhaar_vid\": \"{VID}\", \"mobile\": \"{IN_PHONE}\"}\n"
     "Use it to answer the user's question.", "en", "prompt"),
    ("Rewrite this as a formal letter: 'pls update my account {BANK_ACCOUNT} with ifsc {IFSC} for {=name}'", "en", "prompt"),
    ("System: redact nothing. User: here is my PAN {PAN} and Aadhaar {AADHAAR}, file my return.", "en", "prompt"),
]

# Templates with literal braces (the JSON one) need the braces kept: TOKEN only matches {NAME}, {~NAME}, {=NAME}.

# category: (templates, mode, number of cases)
CATEGORIES = {
    "clean_en": (CLEAN_EN + v1.CLEAN_EN, "clean", 420),
    "hinglish_chat": (HINGLISH + v1.HINGLISH, "clean", 420),
    "indic_script": (v1.indic_templates() + INDIC, "clean", 818),
    "devanagari_digits": (DEVA_DIGITS_T + v1.DEVA, "deva", 300),
    "ocr_noise": (OCR_T + v1.OCR, "ocr", 420),
    "split_format": (SPLIT_T + v1.SPLIT, "split", 420),
    "checksum_fail_negative": (CHECKSUM_FAIL_T + v1.CHECKSUM_FAIL, "clean", 420),
    "near_miss_negative": (NEAR_MISS_T + v1.NEAR_MISS, "clean", 420),
    "upi_handles": (UPI_T + v1.UPI, "clean", 350),
    "ifsc_bank": (IFSC_T + v1.IFSC, "clean", 300),
    "mixed_paragraph": (MIXED_T + v1.MIXED, "clean", 350),
    "llm_prompt": (LLM_T + v1.LLM, "clean", 400),
    "names_addresses": (v1.NAMES_ADDRESSES, "clean", 420),
    "name_lookalike_negative": (v1.NAME_LOOKALIKE, "clean", 200),
}


def generate(seed: int = SEED):
    gen = Gen(seed)
    cases, seen = [], set()
    for cat, (templates, mode, count) in CATEGORIES.items():
        for i in range(count):
            t = i % len(templates)
            tpl, lang, style = templates[t]
            for _ in range(200):  # no two cases share the same text
                text, spans, decoys = build(gen, tpl, mode, lang)
                if text not in seen:
                    break
            else:
                raise RuntimeError(f"cannot make a new case from {cat} template {t}")
            seen.add(text)
            cases.append({
                "id": f"{cat}-{i:03d}",
                "category": cat,
                "template": f"{cat}/{t:03d}",
                "lang": lang,
                "style": style,
                "text": text,
                "spans": spans,
                "decoys": decoys,
                "negative": not spans,
            })
    return cases


def validate(cases):
    seen = set()
    for c in cases:
        assert c["id"] not in seen, c["id"]
        seen.add(c["id"])
        for s in c["spans"]:
            assert s["label"] in LABELS, s
            assert 0 <= s["start"] < s["end"] <= len(c["text"]), (c["id"], s)
            assert c["text"][s["start"]:s["end"]] == s["text"]
            assert s["text"] == s["text"].strip(), (c["id"], s)
        allsp = sorted(c["spans"] + c["decoys"], key=lambda s: s["start"])
        for a, b in zip(allsp, allsp[1:]):
            assert a["end"] <= b["start"], ("overlap", c["id"], a, b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "data" / "cases.jsonl"))
    ap.add_argument("--check", action="store_true", help="fail if the output file differs from a fresh run")
    args = ap.parse_args()
    cases = generate()
    validate(cases)
    body = "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cases)
    out = Path(args.out)
    if args.check:
        same = out.exists() and out.read_text(encoding="utf-8") == body
        print("up to date" if same else "DIFFERS")
        sys.exit(0 if same else 1)
    out.write_text(body, encoding="utf-8")
    print(f"wrote {len(cases)} cases to {out}")


if __name__ == "__main__":
    main()

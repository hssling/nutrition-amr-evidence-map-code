"""
Targeted re-screen of gate exclusions, prompted by the exclusion audit.

The audit (validation_samples.py) found that gates 1 and 3 removed eligible records: typhoid and
animal-AMR studies whose abstracts lacked a search-block term, and aquaculture or livestock AMR
studies caught by the animal-production exclusion class. Every record excluded at gate 1 or gate 3
whose TITLE carries terms of at least two domains, in an Indian setting, is therefore re-read
against the stage-2 criteria. Decisions are recorded in search/rescue_decisions.csv
(dedup_key, decision, code), and eligible records join the evidence map through stage2_apply.py.

Usage:  python rescue_prepare.py
"""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart import AMR, ZOO, ZOO_PROD, NUT_STRONG, clean  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
SEARCH = os.path.join(ROOT, "search")
INDIA = re.compile(r"\b(India|Indian|Andhra|Assam|Bihar|Gujarat|Haryana|Karnataka|Kerala|"
                   r"Maharashtra|Odisha|Punjab|Rajasthan|Sikkim|Tamil ?Nadu|Telangana|West Bengal|"
                   r"Delhi|Kashmir|Uttar Pradesh|Madhya Pradesh|Mizoram|Meghalaya|Manipur|Nagaland|"
                   r"Tripura|Kolkata|Mumbai|Chennai|Bengaluru|Bangalore|Hyderabad|Pune|Chandigarh|"
                   r"Lucknow|Vellore|Puducherry|Pondicherry|Goa|Jharkhand|Chhattisgarh|"
                   r"Uttarakhand|Himachal)\b")


def candidates():
    pool = list(csv.DictReader(open(os.path.join(SEARCH, "pool_dedup.csv"), encoding="utf-8")))
    by_title = {}
    for r in pool:
        by_title.setdefault(r["title"], r)
    out = []
    for e in csv.DictReader(open(os.path.join(SEARCH, "excluded_records.csv"), encoding="utf-8")):
        g = e["exclusion_reason"]
        if not (g.startswith("G1") or (g.startswith("G3_") and not g.startswith("G3b"))):
            continue
        p = by_title.get(e["title"])
        if not p:
            continue
        ti = clean(p["title"])
        t = ti + ". " + clean(p["abstract"])
        a, z, n = bool(AMR.search(ti)), bool(ZOO.search(ti) or ZOO_PROD.search(ti)), bool(NUT_STRONG.search(ti))
        if ((a and z) or (a and n) or (n and z)) and (p["india"] == "Y" or INDIA.search(t)):
            out.append((g, p))
    return out


def main():
    cand = candidates()
    os.makedirs(os.path.join(ROOT, "build", "validation_sheets"), exist_ok=True)
    lines = ["%d|%s|%s|%s" % (i, g, clean(p["title"])[:180], clean(p["abstract"])[:220])
             for i, (g, p) in enumerate(cand)]
    open(os.path.join(ROOT, "build", "validation_sheets", "rescue_sheet.txt"), "w",
         encoding="utf-8").write("\n".join(lines))
    with open(os.path.join(ROOT, "build", "validation_sheets", "rescue_index.csv"), "w",
              newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["idx", "dedup_key", "gate"])
        for i, (g, p) in enumerate(cand):
            w.writerow([i, p["dedup_key"], g])
    print("rescue candidates:", len(cand))


if __name__ == "__main__":
    main()

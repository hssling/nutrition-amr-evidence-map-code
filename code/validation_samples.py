"""
Draw the two validation samples, reproducibly (fixed seed), and write compact reading sheets.

  1. Exclusion audit: a simple random sample of 300 of the records excluded by the automated
     gates, each re-assessed against the full eligibility criteria on title and abstract. The
     proportion judged eligible estimates the false-exclusion rate of the gates.
  2. Charting validation: a simple random sample of 120 included Indian records, each coded by
     reading on arm, design and biological compartments, for comparison with the rule-based
     charting in chart.py.

Reference judgments are recorded in search/audit_exclusions.csv and search/audit_charting.csv
(columns ref_*), with verify_A / verify_B columns for the authors.

Usage:  python validation_samples.py      (writes the sheets; never overwrites recorded judgments)
"""
import csv
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
SEARCH = os.path.join(ROOT, "search")
SHEETS = os.path.join(ROOT, "build", "validation_sheets")
SEED = 20261127
N_EXCL, N_CHART = 300, 120


def clean(t):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>|&#x?[0-9a-f]+;", " ", t or "")).strip()


def main():
    os.makedirs(SHEETS, exist_ok=True)
    pool = {}
    for r in csv.DictReader(open(os.path.join(SEARCH, "pool_dedup.csv"), encoding="utf-8")):
        pool[("pmid:" + r["pmid"]) if r["pmid"] else ("doi:" + r["doi"]) if r["doi"] else
             ("ti:" + r["title"][:80])] = r
        pool[r["dedup_key"]] = r
    excl = list(csv.DictReader(open(os.path.join(SEARCH, "excluded_records.csv"), encoding="utf-8")))
    by_title = {}
    for r in pool.values():
        by_title.setdefault(r["title"], r)

    rng = random.Random(SEED)
    sample = rng.sample(range(len(excl)), N_EXCL)
    lines, rows = [], []
    for j, i in enumerate(sorted(sample)):
        e = excl[i]
        p = by_title.get(e["title"], {})
        abstract = clean(p.get("abstract", ""))
        rows.append({"audit_id": j, "exclusion_reason": e["exclusion_reason"], "pmid": e["pmid"],
                     "doi": e["doi"], "title": e["title"]})
        lines.append("%d|%s|%s|%s" % (j, e["exclusion_reason"], clean(e["title"])[:180],
                                      abstract[:260]))
    open(os.path.join(SHEETS, "exclusion_audit.txt"), "w", encoding="utf-8").write("\n".join(lines))
    path = os.path.join(SEARCH, "audit_exclusions.csv")
    if not os.path.exists(path):
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) + ["ref_eligible", "ref_note",
                                                                     "verify_A", "verify_B"])
            w.writeheader()
            for r in rows:
                w.writerow(dict(r, ref_eligible="", ref_note="", verify_A="", verify_B=""))

    em = [r for r in csv.DictReader(open(os.path.join(ROOT, "build", "evidence_map.csv"),
                                         encoding="utf-8-sig")) if r["setting"] == "India"]
    inc = {r["dedup_key"]: r for r in csv.DictReader(
        open(os.path.join(SEARCH, "included_records.csv"), encoding="utf-8-sig"))}
    rng = random.Random(SEED + 1)
    ch = rng.sample(em, N_CHART)
    lines, rows = [], []
    for j, r in enumerate(ch):
        a = clean(inc[r["dedup_key"]]["abstract"])
        rows.append({"chart_id": j, "dedup_key": r["dedup_key"], "title": r["title"]})
        lines.append("%d|%s|%s" % (j, clean(r["title"])[:180], a[:700]))
    open(os.path.join(SHEETS, "charting_sample.txt"), "w", encoding="utf-8").write("\n".join(lines))
    path = os.path.join(SEARCH, "audit_charting.csv")
    if not os.path.exists(path):
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) + [
                "ref_arms", "ref_design", "ref_compartments", "ref_multi_sampled", "ref_note",
                "verify_A", "verify_B"])
            w.writeheader()
            for r in rows:
                w.writerow(dict(r, ref_arms="", ref_design="", ref_compartments="",
                                ref_multi_sampled="", ref_note="", verify_A="", verify_B=""))
    print("exclusion audit sample:", N_EXCL, "| charting sample:", N_CHART)


if __name__ == "__main__":
    main()

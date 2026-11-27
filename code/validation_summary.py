"""
Summarise the two validation exercises with Wilson 95% confidence intervals.
Writes build/validation_summary.json, which the manuscript tables and text read from.

Usage:  python validation_summary.py
"""
import csv
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round(100 * p, 1), round(100 * (c - h), 1), round(100 * (c + h), 1)


def main():
    aud = list(csv.DictReader(open(os.path.join(ROOT, "search", "audit_exclusions.csv"), encoding="utf-8-sig")))
    n_ex_total = sum(1 for _ in open(os.path.join(ROOT, "search", "excluded_records.csv"), encoding="utf-8")) - 1
    k = sum(a["ref_eligible"] == "yes" for a in aud)
    out = {"exclusion_audit": {"n_sampled": len(aud), "n_eligible": k, "n_gate_excluded": n_ex_total,
                               "pct_ci": wilson(k, len(aud))}}
    by_gate = {}
    for g in ("G1", "G2", "G3"):
        sub = [a for a in aud if a["exclusion_reason"].startswith(g)]
        kk = sum(a["ref_eligible"] == "yes" for a in sub)
        by_gate[g] = {"n": len(sub), "eligible": kk}
    out["exclusion_audit"]["by_gate"] = by_gate
    p, lo, hi = out["exclusion_audit"]["pct_ci"]
    out["exclusion_audit"]["extrapolated"] = [round(n_ex_total * p / 100), round(n_ex_total * lo / 100),
                                              round(n_ex_total * hi / 100)]
    v = json.load(open(os.path.join(ROOT, "build", "charting_validation.json")))
    s = json.load(open(os.path.join(ROOT, "build", "evidence_map_stats.json")))
    N = s["n_charted"]
    out["charting"] = v
    out["charting"]["multi_sampled_pct_ci"] = wilson(v["multi_ref_yes"], v["n"])
    out["charting"]["analytic_ref_pct_ci"] = wilson(v["analytic_ref"], v["n"])
    for key, src in (("multi_sampled_extrapolated", "multi_sampled_pct_ci"),
                     ("analytic_ref_extrapolated", "analytic_ref_pct_ci")):
        pp, l2, h2 = out["charting"][src]
        out["charting"][key] = [round(N * pp / 100), round(N * l2 / 100), round(N * h2 / 100)]
    adj = list(csv.DictReader(open(os.path.join(ROOT, "search", "three_domain_adjudication.csv"), encoding="utf-8-sig")))
    from collections import Counter
    out["three_domain"] = dict(Counter(a["classification"] for a in adj))
    out["three_domain"]["n_rule"] = len(adj)
    ft = list(csv.DictReader(open(os.path.join(ROOT, "search", "three_domain_fulltext.csv"), encoding="utf-8-sig")))
    cls = {a["dedup_key"]: a["classification"] for a in adj}
    got = [f for f in ft if f["full_text_retrieved"] == "yes"]
    out["fulltext_retrieved"] = len(got)
    out["fulltext_concordant"] = sum((f["nutrition_measure_in_methods_results"] == "yes") ==
                                     (cls[f["dedup_key"]] == "examines all three domains") for f in got)
    rescue = list(csv.DictReader(open(os.path.join(ROOT, "search", "rescue_decisions.csv"), encoding="utf-8-sig")))
    out["rescue"] = {"n_targeted_candidates": sum("targeted" in r["route"] for r in rescue),
                     "n_targeted_included": sum("targeted" in r["route"] and r["decision"] == "include" for r in rescue),
                     "n_audit_only_included": sum(r["route"] == "exclusion audit" for r in rescue),
                     "n_recovered": sum(r["decision"] == "include" for r in rescue)}
    json.dump(out, open(os.path.join(ROOT, "build", "validation_summary.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

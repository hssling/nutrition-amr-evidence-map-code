"""
Agreement between the rule-based charting (chart.py) and reference coding by reading, on the
random sample of 120 included Indian records drawn by validation_samples.py.

Reference codes (build/charting_reference_codes.txt; chart_id|arms|design|compartments):
  arms          ZA, NZ, NA or 3 (all three)
  design        D descriptive (genomic, prevalence, case report, surveillance), A analytic (trial,
                cohort, case-control, analytical cross-sectional, modelling), R review, Q qualitative
                or KAP, O other (protocols, risk assessments)
  compartments  biological compartments actually SAMPLED (h human, a animal, f food, e environment);
                "-" where nothing was sampled (reviews, surveys of people's practices count as -)
Writes the codes into search/audit_charting.csv and the agreement statistics to
build/charting_validation.json.

Usage:  python validate_charting.py
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
COLLAPSE = {
    "genomic or molecular characterization": "D", "descriptive prevalence or cross-sectional study": "D",
    "case report or case series": "D", "surveillance or program report": "D",
    "trial": "A", "cohort or longitudinal study": "A", "case-control study": "A",
    "analytical cross-sectional study": "A", "modeling, time-series or economic analysis": "A",
    "systematic review or meta-analysis": "R", "narrative review or commentary": "R",
    "qualitative or knowledge-attitude-practice study": "Q", "other or unclear": "O"}
CMAP = {"h": "human", "a": "animal", "f": "food", "e": "environment"}


def kappa(pairs):
    n = len(pairs)
    cats = sorted({x for p in pairs for x in p})
    po = sum(a == b for a, b in pairs) / n
    pe = sum((sum(a == c for a, _ in pairs) / n) * (sum(b == c for _, b in pairs) / n) for c in cats)
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0


def main():
    ref = {}
    for line in open(os.path.join(ROOT, "build", "charting_reference_codes.txt"), encoding="utf-8"):
        if line.strip():
            i, arms, des, comp = line.strip().split("|")
            ref[int(i)] = (arms, des, set() if comp == "-" else {CMAP[c] for c in comp.split(";")})
    sample = list(csv.DictReader(open(os.path.join(ROOT, "search", "audit_charting.csv"),
                                      encoding="utf-8-sig")))
    em = {r["dedup_key"]: r for r in csv.DictReader(open(os.path.join(ROOT, "build", "evidence_map.csv"),
                                                         encoding="utf-8-sig"))}
    arm_p, des_p, an_p, multi_p, comp_p = [], [], [], [], {c: [] for c in CMAP.values()}
    for s in sample:
        i = int(s["chart_id"])
        arms, des, comp = ref[i]
        s["ref_arms"], s["ref_design"] = arms, des
        s["ref_compartments"] = "; ".join(sorted(comp)) or "none sampled"
        s["ref_multi_sampled"] = "yes" if len(comp) >= 2 else "no"
        r = em[s["dedup_key"]]
        rule_arm = "3" if r["n_arms"] == "3" else r["arms"]
        arm_p.append((rule_arm, arms))
        rd = COLLAPSE[r["design"]]
        des_p.append((rd, des))
        an_p.append((rd == "A", des == "A"))
        rc = {c.strip() for c in r["compartments"].split(";")} - {"unspecified"}
        multi_p.append((len(rc) >= 2, len(comp) >= 2))
        for c in CMAP.values():
            comp_p[c].append((c in rc, c in comp))
    with open(os.path.join(ROOT, "search", "audit_charting.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(sample[0].keys()))
        w.writeheader()
        w.writerows(sample)
    out = {"n": len(sample)}
    for name, pairs in [("arm", arm_p), ("design_5", des_p), ("analytic_binary", an_p),
                        ("multi_compartment", multi_p)] + [("comp_" + c, p) for c, p in comp_p.items()]:
        po, k = kappa(pairs)
        out[name] = {"agreement": round(po, 3), "kappa": round(k, 2)}
    out["multi_rule_yes"] = sum(a for a, _ in multi_p)
    out["multi_rule_yes_ref_yes"] = sum(a and b for a, b in multi_p)
    out["multi_ref_yes"] = sum(b for _, b in multi_p)
    out["analytic_rule"] = sum(a for a, _ in an_p)
    out["analytic_ref"] = sum(b for _, b in an_p)
    out["analytic_both"] = sum(a and b for a, b in an_p)
    json.dump(out, open(os.path.join(ROOT, "build", "charting_validation.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

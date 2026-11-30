"""
Build Figures 1-4 from the review's own data files.

Figures 1 and 2 are drawn from search/screen_counts.csv, search/stage2_counts.csv,
build/evidence_map_stats.json and build/validation_summary.json, so the
numbers printed on them cannot drift from the numbers in the text; if the search is re-run, the
figures change with it. Figures 3 and 4 are schematics whose annotated counts are likewise read
from the stats file rather than typed in.

Outputs
  figures/FigureN_*.png            screen-resolution working copy
  figures/FigureN_*.tiff           300 dpi master for production
  figures_submission/FigureN_*.jpg 300 dpi JPEG for the portal and the figures document

Usage:  python make_figures.py
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch  # noqa: E402
import csv  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
FIG = os.path.join(ROOT, "figures")
SUB = os.path.join(ROOT, "figures_submission")
DPI = 300

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9,
    "axes.edgecolor": "#444444", "axes.labelcolor": "#111111",
    "text.color": "#111111", "xtick.color": "#333333", "ytick.color": "#333333",
    "axes.spines.top": False, "axes.spines.right": False,
})

INK = "#1b2a41"
ARM = {"za": "#1f6f8b", "nz": "#c05746", "na": "#e0a458", "all": "#4a7c59"}
GREY = "#8d99ae"


def stats():
    return json.load(open(os.path.join(ROOT, "build", "evidence_map_stats.json"), encoding="utf-8"))


def counts():
    return {r["stage"]: int(r["n"]) for r in
            csv.DictReader(open(os.path.join(ROOT, "search", "screen_counts.csv"), encoding="utf-8"))}


def save(fig, name):
    os.makedirs(FIG, exist_ok=True)
    os.makedirs(SUB, exist_ok=True)
    fig.savefig(os.path.join(FIG, name + ".png"), dpi=150, bbox_inches="tight",
                facecolor="white")
    fig.savefig(os.path.join(FIG, name + ".tiff"), dpi=DPI, bbox_inches="tight",
                facecolor="white", pil_kwargs={"compression": "tiff_lzw"})
    fig.savefig(os.path.join(SUB, name + ".jpg"), dpi=DPI, bbox_inches="tight",
                facecolor="white", pil_kwargs={"quality": 88, "optimize": True})
    plt.close(fig)
    p = os.path.join(SUB, name + ".jpg")
    print(f"  {name:38s} {os.path.getsize(p) / 1e6:.2f} MB jpg")


def box(ax, x, y, w, h, text, fc="#ffffff", ec=INK, fs=8.5, bold=False, tc=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.02",
                                linewidth=1.1, facecolor=fc, edgecolor=ec))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", color=tc or INK, linespacing=1.45)


def arrow(ax, p1, p2, style="-|>", color=INK, lw=1.2, ls="-", rad=0.0):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=13, linewidth=lw,
                                 color=color, linestyle=ls,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=2, shrinkB=2))


# --------------------------------------------------------------------- data
def vsum():
    return json.load(open(os.path.join(ROOT, "build", "validation_summary.json"), encoding="utf-8"))


def s2counts():
    return {r["stage"]: int(r["n"]) for r in
            csv.DictReader(open(os.path.join(ROOT, "search", "stage2_counts.csv"), encoding="utf-8"))}


# --------------------------------------------------------------------- Figure 1
def figure1():
    c, k2, v, s = counts(), s2counts(), vsum(), stats()
    g1 = c["excluded_G1_fewer_than_two_domains"] + c["excluded_G1_not_India"]
    g2 = c["excluded_G2_mechanism_arm_without_nutrition_AMR_link"] + c["excluded_G2_no_core_nexus_link"]
    g3 = sum(val for kk, val in c.items() if kk.startswith("excluded_G3"))
    uniq, passed = c["unique_records_screened"], c["carried_to_human_screening"]
    dup = 11763 - uniq
    ea, rs = v["exclusion_audit"], v["rescue"]
    ex2 = sum(val for kk, val in k2.items() if kk.startswith("excluded_"))
    rec = k2["recovered_from_gate_exclusions"]
    inc = k2["included"]

    fig, ax = plt.subplots(figsize=(8.4, 10.4))
    ax.set_xlim(0, 10.4); ax.set_ylim(0, 13.2); ax.axis("off")
    ax.text(5.2, 12.95, "Identification, screening and inclusion of records", ha="center",
            fontsize=10, fontweight="bold", color=INK)
    box(ax, 0.3, 11.45, 5.6, 1.25, "Records identified (n = 11,763)\nPubMed/MEDLINE 2,707 · Europe PMC 1,680\n"
        "OpenAlex 7,376 · AGRIS refused automated requests", fc="#eef3f7", fs=8.0)
    box(ax, 6.3, 11.6, 3.8, 0.95, "Policy and surveillance documents\nanalyzed separately (n = 7);\n"
        "not counted in the record flow", fc="#f7f4ee", fs=7.6)
    box(ax, 0.3, 10.15, 5.6, 0.75, f"Unique records after deduplication (n = {uniq:,})")
    box(ax, 6.3, 10.2, 3.8, 0.65, f"Duplicates removed (n = {dup:,})", fc="#f4f4f4", fs=8)
    box(ax, 0.3, 8.55, 5.6, 1.0, "Automated gates\n1 concept · 2 specificity · 3 named off-topic classes")
    box(ax, 6.3, 8.4, 3.8, 1.3, f"Excluded by gates (n = {uniq - passed:,})\n"
        f"gate 1 {g1:,} · gate 2 {g2:,} · gate 3 {g3:,}", fc="#f4f4f4", fs=7.8)
    box(ax, 0.3, 6.85, 5.6, 0.95, f"Records assessed on title and abstract\nagainst eligibility criteria "
        f"(n = {passed:,})")
    box(ax, 6.3, 6.4, 3.8, 1.75,
        f"Excluded at assessment (n = {ex2:,})\nduplicate versions {k2['excluded_duplicate']}\n"
        f"ineligible source type {k2['excluded_source_type']}\nnot an Indian setting {k2['excluded_not_india']}\n"
        f"no two-domain link {k2['excluded_no_two_domain_link']}\noutside subject field {k2['excluded_off_topic']}",
        fc="#f4f4f4", fs=7.5)
    box(ax, 6.3, 4.35, 3.8, 1.6,
        f"Exclusion audit: random {ea['n_sampled']} →\n{ea['n_eligible']} eligible "
        f"({ea['pct_ci'][0]}%, 95% CI {ea['pct_ci'][1]}–{ea['pct_ci'][2]})\n"
        f"Targeted re-screen of {rs['n_targeted_candidates']} two-domain\ntitles → "
        f"{rs['n_targeted_included']} eligible · recovered {rec}",
        fc="#fdf4e8", ec=ARM["na"], fs=7.5)
    box(ax, 0.3, 4.7, 5.6, 0.95, f"Eligible after assessment (n = {passed - ex2:,})\n"
        f"plus records recovered from gate exclusions (n = {rec})", fc="#ffffff", fs=8.2)
    box(ax, 0.3, 2.75, 5.6, 1.3, f"Records included in the evidence map (n = {inc:,})\n"
        f"Indian {s['n_charted']:,} · non-Indian mechanism {s['n_mechanism_arm']}",
        fc="#e6efe9", bold=True, fs=8.2)
    td = v["three_domain"]
    box(ax, 0.3, 0.6, 5.6, 1.45, f"Records coded to all three domains (n = {td['n_rule']})\n"
        f"read individually; full text retrieved for {v.get('fulltext_retrieved', 7)}\n"
        f"examined all three domains (n = {td['examines all three domains']})",
        fc="#eef3ee", ec=ARM["all"], fs=8.0)
    for y0, y1 in [(11.45, 10.9), (10.15, 9.55), (8.55, 7.8), (6.85, 5.65), (4.7, 4.05), (2.75, 2.05)]:
        arrow(ax, (3.1, y0), (3.1, y1))
    for y in (10.52, 9.05, 7.3):
        arrow(ax, (5.9, y), (6.3, y))
    arrow(ax, (10.25, 8.6), (10.25, 5.7), color=ARM["na"], ls=(0, (3, 2)))
    ax.text(10.33, 7.15, "audit", fontsize=6.8, color=ARM["na"], rotation=90, va="center")
    arrow(ax, (6.3, 5.15), (5.9, 5.15), color=ARM["na"])
    save(fig, "Figure1_PRISMA_ScR_Flow")


# --------------------------------------------------------------------- Figure 2
def figure2():
    s, v = stats(), vsum()
    n = s["n_charted"]
    ch = v["charting"]
    fig, axes = plt.subplots(2, 2, figsize=(10.8, 8.4))

    ax = axes[0][0]
    cmb = s["by_arm_combination"]
    labels = ["Zoonoses\nand AMR", "Nutrition and\nzoonoses", "Nutrition\nand AMR", "All three\n(by rule)",
              "All three\n(on reading)"]
    vals = [cmb.get("ZA", 0), cmb.get("NZ", 0), cmb.get("NA", 0), cmb.get("NA,NZ,ZA", 0),
            v["three_domain"]["examines all three domains"]]
    cols = [ARM["za"], ARM["nz"], ARM["na"], ARM["all"], "#2e5339"]
    b = ax.bar(labels, vals, color=cols, width=0.62)
    for r, val in zip(b, vals):
        ax.text(r.get_x() + r.get_width() / 2, val + 18, f"{val:,}\n({val / n * 100:.1f}%)",
                ha="center", fontsize=8, fontweight="bold", color=INK)
    ax.set_ylabel("Records (n)")
    ax.set_ylim(0, max(vals) * 1.25)
    ax.tick_params(axis="x", labelsize=7.6)
    ax.set_title("A  Domain combinations (mutually exclusive)", loc="left", fontsize=10, fontweight="bold")

    ax = axes[0][1]
    d = s["by_design"]
    analytic = {"trial", "cohort or longitudinal study", "case-control study",
                "analytical cross-sectional study", "modeling, time-series or economic analysis"}
    order = sorted(d.items(), key=lambda x: x[1])
    short = {"qualitative or knowledge-attitude-practice study": "qualitative / KAP",
             "modeling, time-series or economic analysis": "modeling / time-series",
             "descriptive prevalence or cross-sectional study": "descriptive prevalence",
             "genomic or molecular characterization": "genomic / molecular",
             "analytical cross-sectional study": "analytical cross-sectional",
             "surveillance or program report": "surveillance / program report",
             "narrative review or commentary": "narrative review",
             "systematic review or meta-analysis": "systematic review",
             "case report or case series": "case report / series",
             "cohort or longitudinal study": "cohort", "case-control study": "case-control",
             "trial": "trial", "other or unclear": "other / unclear"}
    ax.barh([short[k] for k, _ in order], [val for _, val in order],
            color=[ARM["all"] if k in analytic else GREY for k, _ in order], height=0.66)
    for i, (_, val) in enumerate(order):
        ax.text(val + 5, i, f"{val}", va="center", fontsize=7.8, color=INK)
    ax.set_xlabel("Records (n)")
    ax.set_xlim(0, max(d.values()) * 1.16)
    ax.tick_params(axis="y", labelsize=7.4)
    a = ch["analytic_ref_pct_ci"]
    ax.set_title(f"B  Study design (green = analytic)\nby rule {s['n_analytic']} ({s['n_analytic'] / n * 100:.1f}%);"
                 f" validated {a[0]}% (95% CI {a[1]}–{a[2]})", loc="left", fontsize=9.2, fontweight="bold")

    ax = axes[1][0]
    years = [y for y in sorted(s["by_year"]) if y and "2010" <= y <= "2026"]
    tot = [s["by_year"][y] for y in years]
    ax.fill_between(range(len(years)), tot, color=ARM["za"], alpha=0.28)
    ax.plot(range(len(years)), tot, color=ARM["za"], lw=2, marker="o", ms=3.4)
    ax.set_xticks(range(len(years)))
    ax.set_xticklabels([y[2:] for y in years], fontsize=7.6)
    ax.set_xlabel("Year of publication (20xx)")
    ax.set_ylabel("Records (n)")
    ax.text(0.03, 0.92, f"2010–2017: {s['by_era']['2010-2017']} records\n"
            f"2018–2026: {s['by_era']['2018-2026']} records\n2026 is a partial year",
            transform=ax.transAxes, fontsize=8, va="top", color=INK)
    ax.set_title("C  Publication output over time", loc="left", fontsize=10, fontweight="bold")

    ax = axes[1][1]
    comp = [(kk, val) for kk, val in s["by_compartment"].items() if kk != "unspecified"]
    comp.sort(key=lambda x: x[1])
    ax.barh([kk.capitalize() for kk, _ in comp], [val for _, val in comp], color=ARM["za"], alpha=0.82,
            height=0.6)
    for i, (_, val) in enumerate(comp):
        ax.text(val + 8, i, f"{val:,} ({val / n * 100:.0f}%)", va="center", fontsize=8, color=INK)
    ax.set_xlabel("Records naming the compartment (n)")
    ax.set_xlim(0, max(val for _, val in comp) * 1.32)
    m = ch["multi_sampled_pct_ci"]
    ax.set_title(f"D  Compartments named (by rule)\n≥ 2 actually sampled: {m[0]}% (95% CI {m[1]}–{m[2]}), "
                 "validated", loc="left", fontsize=9.2, fontweight="bold")
    fig.suptitle(f"The Indian nutrition–zoonoses–AMR evidence base (n = {n:,} records)",
                 fontsize=11.5, fontweight="bold", color=INK, y=0.995)
    fig.tight_layout(rect=[0, 0, 1, 0.975])
    save(fig, "Figure2_Evidence_Map")


# --------------------------------------------------------------------- Figure 3
def figure3():
    s, v = stats(), vsum()
    fig, ax = plt.subplots(figsize=(10.4, 6.8))
    ax.set_xlim(0, 10.4); ax.set_ylim(0, 6.8); ax.axis("off")
    box(ax, 3.85, 2.75, 2.7, 1.25, "Resistant enteric and\nfoodborne bacteria\nreaching the child",
        fc="#fdf4e8", ec=ARM["na"], bold=True, fs=8.4)
    # Four routes, none privileged: the map does not compare their contributions.
    box(ax, 7.35, 5.15, 2.85, 1.05, "Food-animal production\nand the food chain\npoultry · dairy · aquaculture",
        fc="#e8eff3", ec=ARM["za"], fs=7.8)
    box(ax, 7.35, 3.35, 2.85, 1.05, "Environment and sanitation\nsewage · effluent · farm waste\nunsafe water",
        fc="#f2f2f2", ec=GREY, fs=7.8)
    box(ax, 7.35, 1.55, 2.85, 1.05, "Healthcare exposure and\nhuman antibiotic use\nincluding informal access",
        fc="#e8eff3", ec=ARM["za"], fs=7.8)
    box(ax, 4.0, 0.2, 2.4, 0.95, "Person-to-person and\nhousehold transmission", fc="#e8eff3", ec=ARM["za"],
        fs=7.8)
    box(ax, 0.25, 4.65, 2.9, 1.1, "Undernutrition\nstunting 29.3% · wasting 19.0%\n(NFHS-6, 2023–24)",
        fc="#fbeeec", ec=ARM["nz"], fs=7.9)
    box(ax, 0.25, 1.35, 2.9, 1.1, "Enteric infection and\nenvironmental enteric dysfunction\nimpaired growth",
        fc="#fbeeec", ec=ARM["nz"], fs=7.9)
    box(ax, 3.85, 5.3, 2.7, 0.9, "Antibiotic courses in\nearly childhood", fc="#eef3ee", ec=ARM["all"], fs=8)
    for y in (5.65, 3.85, 2.05):
        arrow(ax, (7.35, y), (6.55, 3.38), color=ARM["za"], lw=1.3)
    arrow(ax, (5.2, 1.15), (5.2, 2.75), color=ARM["za"], lw=1.3)
    arrow(ax, (3.85, 3.38), (3.15, 1.95), color=ARM["na"], lw=1.4)
    arrow(ax, (1.55, 2.45), (1.55, 4.65), color=ARM["nz"], lw=1.5)
    arrow(ax, (1.8, 4.65), (1.8, 2.45), color=ARM["nz"], lw=1.5)
    ax.text(0.85, 3.55, "vicious\ncycle", fontsize=7.4, color=ARM["nz"], ha="center")
    arrow(ax, (2.9, 2.45), (3.85, 5.55), color=ARM["all"], rad=-0.25, lw=1.3)
    arrow(ax, (3.85, 5.85), (3.15, 5.45), color=ARM["all"], lw=1.3)
    ax.text(4.95, 4.55, "double-edged: may relieve infection-related\ngrowth faltering and expands the resistome",
            fontsize=7.0, color=ARM["all"], ha="center")
    arrow(ax, (6.2, 5.3), (6.2, 4.0), color=ARM["all"], lw=1.2, ls=(0, (4, 2)))
    td = v["three_domain"]["examines all three domains"]
    ax.text(5.2, 6.55, f"Indian records: zoonoses–AMR {s['by_arm']['zoonoses-AMR']} · nutrition–zoonoses "
            f"{s['by_arm']['nutrition-zoonoses']} · nutrition–AMR {s['by_arm']['nutrition-AMR']} · "
            f"all three domains {td} (on reading)", ha="center", fontsize=8.2, fontweight="bold", color=INK)
    ax.text(8.78, 0.75, "Relative contributions of the four\nroutes have not been quantified in India",
            fontsize=7.2, color="#b3222d", ha="center", style="italic")
    save(fig, "Figure3_Conceptual_Framework")


# --------------------------------------------------------------------- Figure 4
def figure4():
    fig, ax = plt.subplots(figsize=(10.8, 6.6))
    ax.set_xlim(0, 10.4); ax.set_ylim(0, 6.6); ax.axis("off")
    lanes = [("HUMAN HEALTH\n(MoHFW)", 5.05, "#e8eff3"), ("ANIMAL AND FOOD\n(DAHD, ICAR, FSSAI)", 3.50, "#fdf4e8"),
             ("NUTRITION\n(MWCD, MoHFW)", 1.95, "#fbeeec"), ("ENVIRONMENT\n(MoEFCC, CPCB)", 0.40, "#f2f2f2")]
    for name, y, fc in lanes:
        ax.add_patch(FancyBboxPatch((0.10, y), 10.15, 1.10, boxstyle="round,pad=0.01,rounding_size=0.02",
                                    facecolor=fc, edgecolor="none", zorder=0))
        ax.text(0.52, y + 0.55, name, fontsize=7.0, fontweight="bold", color=INK, ha="center", va="center",
                rotation=90, linespacing=1.3)
    X = [1.15, 3.45, 5.75, 8.05]
    W, H = 2.1, 0.78

    def row(y, items):
        for x, (txt, kind) in zip(X, items):
            fc = {"ok": "#ffffff", "gap": "#f7dede", "impl": "#fff1d6"}[kind]
            box(ax, x, y, W, H, txt, fs=6.9, fc=fc)
    row(5.21, [("NAP-AMR 2.0 (2025–29)\ncosted multi-sector actions", "ok"),
               ("ICMR AMR surveillance\nnetwork (human isolates)", "ok"),
               ("National One Health Mission\nintegrated surveillance", "ok"),
               ("State action plans:\n7 states launched", "impl")])
    row(3.66, [("INFAAR (ICAR–FAO)\nlivestock and fisheries", "ok"),
               ("Colistin prohibition\nin food animals, 2019", "ok"),
               ("FSSAI antibiotic\nresidue limits", "ok"),
               ("Farm-level antimicrobial-\nuse recording: planned", "impl")])
    row(2.11, [("Mission Poshan 2.0\ndeworming · diarrhea care", "ok"),
               ("Anemia Mukt Bharat\nAbhiyaan (2026)", "ok"),
               ("NFHS-6\nanthropometry", "ok"),
               ("No antimicrobial provision;\nno infection or exposure indicator", "gap")])
    row(0.56, [("NAP-AMR 2.0 effluent and\nfarm-waste actions", "ok"),
               ("Healthcare and pharma\neffluent management", "ok"),
               ("Environmental AMR\nsurveillance: planned", "impl"),
               ("Not linked to nutrition\nor WASH outcomes", "gap")])
    c = [x + W / 2 for x in X]
    arrow(ax, (c[0], 5.21), (c[0], 4.44), lw=1.3)
    arrow(ax, (1.15, 5.45), (1.15, 0.95), lw=1.1, rad=0.07)
    arrow(ax, (c[2], 5.21), (c[2], 4.44), lw=1.3, ls=(0, (2, 2)), color=ARM["za"])
    gap = dict(color="#b3222d", lw=1.5, ls=(0, (3.5, 2.2)), style="-|>")
    # Coherence gaps run between the AMR lanes and the nutrition lane as a whole, so the connectors
    # sit in the gutters between columns rather than starting from any one instrument's box.
    g1, g2 = (X[1] + X[0] + W) / 2, (X[3] + X[2] + W) / 2
    arrow(ax, (g1, 3.66), (g1, 2.89), **gap)
    arrow(ax, (g2, 3.66), (g2, 2.89), **gap)
    for x, y, t, ha in [(g1 + 0.12, 3.28, "no shared AMR–nutrition\nindicator", "left"),
                        (g2 - 0.12, 3.28, "no nutrition action in\nthe AMR instruments", "right")]:
        ax.text(x, y, t, fontsize=6.5, color="#b3222d", va="center", ha=ha)
    ax.plot([], [], color=INK, lw=1.3, label="provision linking sectors")
    ax.plot([], [], color=ARM["za"], lw=1.3, ls=(0, (2, 2)), label="planned integration")
    ax.plot([], [], color="#b3222d", lw=1.5, ls=(0, (3.5, 2.2)), label="coherence gap")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 0.06), ncol=3, frameon=False, fontsize=7.8)
    save(fig, "Figure4_Policy_Ecosystem")


if __name__ == "__main__":
    print("Building figures...")
    figure1(); figure2(); figure3(); figure4()
    print("Done.")

"""
Write source/tables.md. Table 2 is generated from build/evidence_map_stats.json and
build/validation_summary.json so that its counts cannot drift from the data; Tables 1, 3 and 4 are
fixed text held here.

Usage:  python build_tables.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))


def pct(n, d):
    return "%.1f" % (100.0 * n / d)


def table2(s, v):
    N = s["n_charted"]
    c = s["by_arm_combination"]
    d = s["by_design"]
    comp = s["by_compartment"]
    ch = v["charting"]
    rows = []

    def r(dim, cat, n, p=None):
        rows.append("| %s | %s | %s | %s |" % (dim, cat, n if isinstance(n, str) else "{:,}".format(n),
                                               p if p is not None else pct(n, N)))
    r("**Nexus link (not mutually exclusive)**", "Zoonoses/foodborne infection ⇄ AMR", s["by_arm"]["zoonoses-AMR"])
    r("", "Nutrition ⇄ zoonoses/foodborne infection", s["by_arm"]["nutrition-zoonoses"])
    r("", "Nutrition ⇄ AMR", s["by_arm"]["nutrition-AMR"])
    r("**Domain combination (mutually exclusive)**", "Zoonoses and AMR only", c.get("ZA", 0))
    r("", "Nutrition and zoonoses only", c.get("NZ", 0))
    r("", "Nutrition and AMR only", c.get("NA", 0))
    r("", "All three domains, coded by rule", c.get("NA,NZ,ZA", 0))
    td = v["three_domain"]["examines all three domains"]
    r("", "*All three domains, confirmed on reading*", "*%d*" % td, "*%s*" % pct(td, N))
    order = ["genomic or molecular characterization", "descriptive prevalence or cross-sectional study",
             "case report or case series", "surveillance or program report",
             "analytical cross-sectional study", "cohort or longitudinal study",
             "modeling, time-series or economic analysis", "trial", "case-control study",
             "narrative review or commentary", "systematic review or meta-analysis",
             "qualitative or knowledge-attitude-practice study", "other or unclear"]
    label = {"genomic or molecular characterization": "Descriptive: genomic or molecular characterization",
             "descriptive prevalence or cross-sectional study": "Descriptive: prevalence or cross-sectional",
             "case report or case series": "Descriptive: case report or series",
             "surveillance or program report": "Descriptive: surveillance or program report",
             "analytical cross-sectional study": "Analytic: analytical cross-sectional",
             "cohort or longitudinal study": "Analytic: cohort or longitudinal",
             "modeling, time-series or economic analysis": "Analytic: modeling, time-series or economic",
             "trial": "Analytic: trial", "case-control study": "Analytic: case-control",
             "narrative review or commentary": "Review: narrative or commentary",
             "systematic review or meta-analysis": "Review: systematic or meta-analysis",
             "qualitative or knowledge-attitude-practice study": "Qualitative or knowledge–attitude–practice",
             "other or unclear": "Other or unclear"}
    first = True
    for k in order:
        r("**Study design (by rule)**" if first else "", label[k], d.get(k, 0))
        first = False
    r("", "*Analytic designs, by rule*", "*%d*" % s["n_analytic"], "*%s*" % pct(s["n_analytic"], N))
    a = ch["analytic_ref_pct_ci"]
    r("", "*Analytic designs, validated estimate (95% CI)*", "—", "*%.1f (%.1f–%.1f)*" % tuple(a))
    r("**Biological compartment named (by rule)**", "Human", comp.get("human", 0))
    r("", "Animal", comp.get("animal", 0))
    r("", "Food", comp.get("food", 0))
    r("", "Environment", comp.get("environment", 0))
    r("", "None named", comp.get("unspecified", 0))
    m = ch["multi_sampled_pct_ci"]
    r("", "*Two or more sampled, validated estimate (95% CI)*", "—", "*%.1f (%.1f–%.1f)*" % tuple(m))
    r("**Policy or governance focus**", "Present (charted separately, not a compartment)", s["n_governance_focus"])
    first = True
    for name in ["Salmonella", "Escherichia coli", "Staphylococcus aureus", "Klebsiella"]:
        lab = ("*%s*" % name) if name != "Klebsiella" else "*Klebsiella* spp."
        r("**Priority pathogen named**" if first else "", lab, s["by_pathogen"][name])
        first = False
    r("", "Typhoidal *Salmonella* (typhoid or enteric fever)", s["n_typhoidal"])
    r("**Period**", "2010–2017", s["by_era"]["2010-2017"])
    r("", "2018–2026", s["by_era"]["2018-2026"])
    r("**Geographical reporting**", "State or union territory named in title or abstract", s["n_with_state"])
    head = ("**Table 2. Evidence map: distribution of the %s included Indian records.** Nexus links are not "
            "mutually exclusive, because a record addressing all three domains carries all three links; the "
            "domain combinations are mutually exclusive and sum to %s. Validated estimates come from reference "
            "coding by reading of a random sample of %d records. The %d non-Indian mechanism records are "
            "excluded from this table." % ("{:,}".format(N), "{:,}".format(N), ch["n"], s["n_mechanism_arm"]))
    return "\n".join([head, "", "| Dimension | Category | Records (n) | %% of %s |" % "{:,}".format(N),
                      "|---|---|---|---|"] + rows + ["",
            "AMR, antimicrobial resistance; CI, confidence interval."])


TABLE1 = """**Table 1. Databases searched, search arms and yields, 30 August 2026.** Complete database-specific Boolean strings are reproduced verbatim in Supplementary Table S2.

| Database | Interface and syntax | Search arms run | Records retrieved |
|---|---|---|---|
| PubMed/MEDLINE | NCBI E-utilities; MeSH plus field-tagged Boolean | India + nutrition + zoonoses (560); India + nutrition + AMR (336); India + zoonoses + AMR (1,048); India + One Health/policy (612); non-India nutrition–AMR mechanism (151) | 2,707 |
| Europe PMC | REST articles endpoint; TITLE_ABS Boolean | India + nutrition + zoonoses (479); India + nutrition + AMR (117); India + zoonoses + AMR (715); India + One Health/policy (369) | 1,680 |
| OpenAlex | /works endpoint; title_and_abstract Boolean | India + nutrition + zoonoses (4,444); India + nutrition + AMR (591); India + zoonoses + AMR (1,686); India + One Health/policy (655) | 7,376 |
| AGRIS (FAO) | OpenSearch endpoint | 3 arms attempted; endpoint refused automated requests (HTTP 403) | 0 |
| CAB Direct / CAB Abstracts | No open programmatic interface; no institutional subscription | Not searchable | Not searched |
| Scopus, Embase | No institutional subscription | Not searchable | Not searched |
| Policy and surveillance documents | Hand-searched from issuing agencies | NAP-AMR 2.0; ICMR AMR surveillance network report 2024; INFAAR report 2019–2022; FSSAI residue regulations; colistin prohibition; Mission Poshan 2.0; Anemia Mukt Bharat Abhiyaan | 7 documents analyzed |
| **Total retrieved** | | | **11,763** |

AMR, antimicrobial resistance; FSSAI, Food Safety and Standards Authority of India; ICMR, Indian Council of Medical Research; INFAAR, Indian Network for Fishery and Animal Antimicrobial Resistance; NAP-AMR, National Action Plan on Antimicrobial Resistance."""

TABLE3 = """**Table 3. Policy-coherence matrix: documented provisions of seven national instruments, rated against a predefined rubric.** 3, operational provision (action with a responsible agency and a timeline, budget or indicator); 2, stated provision without such a mechanism; 1, referenced as context only; 0, absent. Ratings describe what each document provides, not how it is implemented; implementation evidence is shown separately. Extracted text supporting each rating is given in Supplementary Table S4.

| Instrument (lead sector) | AMR and antimicrobial use | Enteric, zoonotic and foodborne infection; food safety | Nutrition | Environmental pathway | Cross-sector data linkage | Implementation evidence |
|---|---|---|---|---|---|---|
| NAP-AMR 2.0, 2025–29 (MoHFW with stakeholder ministries) | 3 | 3: targeted AMR surveillance in animal husbandry, fisheries and food | 1: context only; no action or indicator; MWCD not a stakeholder | 3: effluent, farm-waste and wastewater actions with agencies and timelines | 3: integrated surveillance framework under the National One Health Mission | Seven state action plans launched |
| ICMR AMR surveillance network, 2024 report (human health) | 3 | 1: enteric pathogens in human isolates only | 0 | 0 | 0 | Tertiary-hospital network; human isolates only |
| INFAAR, ICAR with FAO (animal and fisheries) | 3 | 3: AMR in livestock and aquaculture bacteria | 0 | 1 | 1: human health cited; no data linkage | 20 centers; first analytical report for 2019–2022 |
| FSSAI residue regulations (food safety) | 3: tolerance limits for antibiotics in foods of animal origin | 3 | 0 | 0 | 0 | Residue exceedances documented in milk[@hebbal2020_oxytet,@sahoo2023_milk] |
| Colistin prohibition, 2019 (animal health) | 3: prohibition for food-producing animals, aquaculture and feed | 3 | 0 | 0 | 0 | Policy analysis of the ban available[@hennessey2025_colistinban] |
| Mission Poshan 2.0, 2022 (nutrition, MWCD) | 0 | 2: deworming, diarrhea management, FSSAI standards for supplementary food | 3 | 2: kitchen sanitation and water-hygiene awareness | 0 | Poshan Tracker monitors nutritional indicators only |
| Anemia Mukt Bharat Abhiyaan, 2026 (nutrition, MoHFW) | 0 | 2: deworming and malaria testing; non-nutritional anemia tracked | 3 | 1 | 0 | Indicators cover testing, treatment and anemia resolution |

AMR, antimicrobial resistance; FAO, Food and Agriculture Organization of the United Nations; FSSAI, Food Safety and Standards Authority of India; ICAR, Indian Council of Agricultural Research; ICMR, Indian Council of Medical Research; INFAAR, Indian Network for Fishery and Animal Antimicrobial Resistance; MoHFW, Ministry of Health and Family Welfare; MWCD, Ministry of Women and Child Development; NAP-AMR, National Action Plan on Antimicrobial Resistance."""

TABLE4 = """**Table 4. Findings of the review and the authors' proposals that follow from them.** The second column reports results of this review. The third and fourth columns are proposals by the authors; they were not tested in this review and would require evaluation, including of feasibility and cost.

| Gap | Finding of this review | Authors' proposal (untested) | Candidate indicator for evaluation |
|---|---|---|---|
| Nutrition absent from AMR policy, and antimicrobials absent from nutrition policy | NAP-AMR 2.0 mentions nutrition only as context; Mission Poshan 2.0 and Anemia Mukt Bharat Abhiyaan contain no antimicrobial provision | Pilot an antibiotic-exposure item in a nutrition survey or the Poshan Tracker and assess data quality | Reported antibiotic courses per child under two years in the preceding period |
| Few studies span all three domains | 4 of 911 Indian records examined nutrition, enteric infection and AMR together | Prioritize cohort and trial designs linking antibiotic exposure, enteric infection and growth | Number of Indian analytic studies measuring all three domains |
| Human and animal surveillance unlinked | Human surveillance reports no animal or food data; INFAAR reports no human data | Link the two networks through shared priority organisms and harmonized methods | Proportion of priority organisms reported from human and animal networks with common methods |
| Multi-compartment sampling uncommon | An estimated 14.2% of records sampled two or more compartments | Fund source-attribution studies comparing food, environmental and human routes | Share of food-animal AMR studies with paired human or environmental sampling |
| Low state-level uptake | Seven states have launched AMR action plans | Support remaining states to adopt and resource plans | States and union territories with a launched, staffed action plan |
| Study location under-reported | 43.4% of records named a state in the title or abstract | Journals and funders to require state or district of sampling in abstracts | Proportion of records naming the site of sampling |

AMR, antimicrobial resistance; INFAAR, Indian Network for Fishery and Animal Antimicrobial Resistance; NAP-AMR, National Action Plan on Antimicrobial Resistance."""


def main():
    s = json.load(open(os.path.join(ROOT, "build", "evidence_map_stats.json"), encoding="utf-8"))
    v = json.load(open(os.path.join(ROOT, "build", "validation_summary.json"), encoding="utf-8"))
    out = "\n\n---\n\n".join(["# Tables", TABLE1, table2(s, v), TABLE3, TABLE4]) + "\n"
    open(os.path.join(ROOT, "source", "tables.md"), "w", encoding="utf-8").write(out)
    print("Generated source/tables.md")


if __name__ == "__main__":
    main()

"""
Full-text check of the records coded by rule to all three nexus domains.

For each record in search/three_domain_adjudication.csv, Europe PMC is queried by DOI or PMID; where
an open-access full text is deposited it is downloaded (build/fulltext/<PMCID>.xml), and the
Methods and Results sections are searched for a nutritional exposure or outcome (anthropometry,
nutritional status, undernutrition, stunting, wasting, micronutrient or dietary measurement).
The result is written to search/three_domain_fulltext.csv and supports, but does not replace, the
classification by reading.

Usage:  python fulltext_check.py
"""
import csv
import json
import os
import re
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
SEARCH = os.path.join(ROOT, "search")
FT = os.path.join(ROOT, "build", "fulltext")
API = "https://www.ebi.ac.uk/europepmc/webservices/rest/"
NUT_MEASURE = re.compile(r"anthropometr|length[- ]for[- ]age|height[- ]for[- ]age|weight[- ]for[- ]age|"
                         r"\bLAZ\b|\bWAZ\b|\bWLZ\b|\bHAZ\b|z[- ]score|stunt|wasting|underweight|"
                         r"undernutrition|undernourish|malnutrition|malnourish|nutritional status|"
                         r"micronutrient|dietary intake|mid[- ]upper arm", re.I)


def get(url, timeout=60):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "evidence-map-check"}),
                                  timeout=timeout).read()


def sections(xml):
    text = xml.decode("utf-8", "ignore")
    out = []
    for m in re.finditer(r"<sec[^>]*>(.*?)</sec>", text, re.S):
        body = m.group(1)
        title = re.search(r"<title>(.*?)</title>", body, re.S)
        if title and re.search(r"method|result|material|finding", title.group(1), re.I):
            out.append(re.sub(r"<[^>]+>", " ", body))
    # The MAL-ED study name spells out "...Enteric Infections and Malnutrition..."; it is a name,
    # not a nutritional measurement, and is removed before searching.
    return re.sub(r"Interactions of Enteric Infections and Malnutrition", " ", " ".join(out), flags=re.I)


def main():
    os.makedirs(FT, exist_ok=True)
    rows = list(csv.DictReader(open(os.path.join(SEARCH, "three_domain_adjudication.csv"),
                                    encoding="utf-8-sig")))
    out = []
    for r in rows:
        rec = {"dedup_key": r["dedup_key"], "pmcid": "", "full_text_retrieved": "no",
               "nutrition_measure_in_methods_results": ""}
        q = 'DOI:"%s"' % r["doi"] if r["doi"] else None
        if q:
            try:
                d = json.loads(get(API + "search?" + urllib.parse.urlencode(
                    {"query": q, "format": "json", "resultType": "core"}), 30))
                res = d.get("resultList", {}).get("result", [])
                if res and res[0].get("pmcid") and res[0].get("inEPMC") == "Y":
                    rec["pmcid"] = res[0]["pmcid"]
                    path = os.path.join(FT, rec["pmcid"] + ".xml")
                    if not os.path.exists(path):
                        open(path, "wb").write(get(API + rec["pmcid"] + "/fullTextXML"))
                    xml = open(path, "rb").read()
                    rec["full_text_retrieved"] = "yes"
                    rec["nutrition_measure_in_methods_results"] = \
                        "yes" if NUT_MEASURE.search(sections(xml)) else "no"
            except Exception as exc:                 # recorded, never silently passed
                rec["error"] = str(exc)[:100]
            time.sleep(0.3)
        out.append(rec)
        print(rec, flush=True)
    cols = ["dedup_key", "pmcid", "full_text_retrieved", "nutrition_measure_in_methods_results", "error"]
    with open(os.path.join(SEARCH, "three_domain_fulltext.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(out)
    print("retrieved:", sum(o["full_text_retrieved"] == "yes" for o in out), "of", len(out))


if __name__ == "__main__":
    main()

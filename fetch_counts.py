"""
Retrieve yearly PubMed record counts (2000 to 2025) for every query in queries.py
through NCBI E-utilities (esearch, rettype=count) and write data/pubmed_counts_2000_2025.csv.

Usage:
    python fetch_counts.py                      # 15 queries x 26 years = 390 requests
    NCBI_API_KEY=... NCBI_EMAIL=... python fetch_counts.py --out data/pubmed_counts_refetched.csv

Counts change over time as PubMed indexing progresses; the stored data file is the
snapshot used for the published figure (see README).
"""

# =============================================================================
# 1. Imports and settings
# =============================================================================
import argparse
import csv
import datetime as dt
import os
import time

import requests

from queries import ALL_QUERIES, YEARS, query_table

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
API_KEY = os.environ.get("NCBI_API_KEY")   # optional: 10 instead of 3 requests per second
EMAIL = os.environ.get("NCBI_EMAIL")       # recommended by NCBI for automated requests
TOOL = "ERM2026"


# =============================================================================
# 2. Count function (rate-limited, with retry)
# =============================================================================
def pubmed_count(query: str, year: int, retries: int = 5) -> int:
    """Return the PubMed record count for `(query) AND year[dp]`."""
    params = {"db": "pubmed", "term": f"({query}) AND {year}[dp]",
              "rettype": "count", "retmode": "json", "tool": TOOL}
    if API_KEY:
        params["api_key"] = API_KEY
    if EMAIL:
        params["email"] = EMAIL
    for attempt in range(retries):
        r = requests.get(EUTILS, params=params, timeout=30)
        if r.status_code == 200:
            time.sleep(0.12 if API_KEY else 0.4)
            return int(r.json()["esearchresult"]["count"])
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Failed after {retries} attempts: {params['term']}")


def fetch_all(queries=ALL_QUERIES, years=YEARS):
    """Nested dict {series: {year: count}}."""
    out = {}
    for name, q in queries.items():
        out[name] = {y: pubmed_count(q, y) for y in years}
        print(f"{name:<18} done ({sum(out[name].values())} records)")
    return out


# =============================================================================
# 3. Writers
# =============================================================================
def write_counts(counts, path):
    series = list(counts)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["year", *series])
        for y in YEARS:
            w.writerow([y, *[counts[s][y] for s in series]])


def write_query_table(path="data/pubmed_queries.csv"):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["panel", "series", "boolean_operators", "pubmed_query (combined with AND YYYY[dp])"])
        w.writerows(query_table())


# =============================================================================
# 4. Command line entry point
# =============================================================================
if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="data/pubmed_counts_refetched.csv")
    args = ap.parse_args()
    write_query_table()
    write_counts(fetch_all(), args.out)
    print(f"Saved {args.out} (retrieved {dt.date.today().isoformat()})")

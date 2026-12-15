#!/usr/bin/env python3
"""Fetch the records of the presentation and content layers for Section 6.2.

    python3 analysis/fetch_layers.py [--host https://query.knowledgepixels.com] [--out analysis/data/<today>]

Each query runs against the public "full" repository of one Nanopub Query
instance and is written as layers/<name>.csv. The response headers before and
after are stored in layers/instance.json, so that a load counter that moved
during the fetch is visible.
"""
import argparse
import datetime
import json
import pathlib
import urllib.parse
import urllib.request

PREFIXES = """
PREFIX gen: <https://w3id.org/kpxl/gen/terms/>
PREFIX np: <http://www.nanopub.org/nschema#>
PREFIX npa: <http://purl.org/nanopub/admin/>
PREFIX npx: <http://purl.org/nanopub/x/>
PREFIX dct: <http://purl.org/dc/terms/>
PREFIX nt: <https://w3id.org/np/o/ntemplate/>
PREFIX grlc: <https://w3id.org/kpxl/grlc/>
"""
# The nanopublication with its key and creation time, and its assertion graph ?a.
HEAD = """GRAPH npa:graph { ?np npx:hasNanopubType %s ; np:hasAssertion ?a ;
            npa:hasValidSignatureForPublicKeyHash ?key ; dct:created ?created . }"""

QUERIES = {
    "views": "SELECT ?np ?key ?created ?view ?query ?version_of ?governed_by WHERE { " + HEAD % "gen:ResourceView" + """
        GRAPH ?a { ?view a gen:ResourceView .
          OPTIONAL { ?view gen:hasViewQuery ?query } OPTIONAL { ?view dct:isVersionOf ?version_of }
          OPTIONAL { ?view gen:governedBy ?governed_by } } }""",
    "view_types": "SELECT ?np ?view ?type WHERE { " + HEAD % "gen:ResourceView" + """
        GRAPH ?a { ?view a gen:ResourceView , ?type . FILTER(?type != gen:ResourceView) } }""",
    "view_scopes": "SELECT ?np ?view ?applies_to WHERE { " + HEAD % "gen:ResourceView" + """
        GRAPH ?a { ?view a gen:ResourceView ; gen:appliesToInstancesOf ?applies_to } }""",
    "view_actions": "SELECT ?np ?view ?action ?action_type ?template WHERE { " + HEAD % "gen:ResourceView" + """
        GRAPH ?a { ?view gen:hasViewAction ?action .
          OPTIONAL { ?action a ?action_type } OPTIONAL { ?action gen:hasActionTemplate ?template } } }""",
    "displays": "SELECT ?np ?key ?created ?display ?type ?view ?resource WHERE { " + HEAD % "gen:ViewDisplay" + """
        GRAPH ?a { ?display gen:isDisplayOfView ?view ; gen:isDisplayFor ?resource .
          OPTIONAL { ?display a ?type FILTER(?type IN (gen:ActivatedViewDisplay, gen:DeactivatedViewDisplay)) } } }""",
    "templates": "SELECT ?np ?key ?created ?template ?version_of ?governed_by WHERE { " + HEAD % "nt:AssertionTemplate" + """
        GRAPH ?a { ?template a nt:AssertionTemplate .
          OPTIONAL { ?template dct:isVersionOf ?version_of } OPTIONAL { ?template gen:governedBy ?governed_by } } }""",
    "queries": "SELECT ?np ?key ?created ?query ?version_of ?governed_by WHERE { " + HEAD % "grlc:grlc-query" + """
        GRAPH ?a { ?query a grlc:grlc-query .
          OPTIONAL { ?query dct:isVersionOf ?version_of } OPTIONAL { ?query gen:governedBy ?governed_by } } }""",
    # How many nanopublications name each template as the one they were created from.
    "template_use": """SELECT ?template (COUNT(DISTINCT ?np) AS ?nanopubs) (COUNT(DISTINCT ?key) AS ?keys) WHERE {
        GRAPH npa:graph { ?np np:hasPublicationInfo ?pi ; npa:hasValidSignatureForPublicKeyHash ?key . }
        GRAPH ?pi { ?np nt:wasCreatedFromTemplate ?template } } GROUP BY ?template""",
    # Retractions and supersessions, with the keys of both nanopublications.
    "invalidations": """SELECT ?np ?key ?target ?target_key WHERE { GRAPH npa:graph {
        ?np npx:invalidates ?target ; npa:hasValidSignatureForPublicKeyHash ?key .
        OPTIONAL { ?target npa:hasValidSignatureForPublicKeyHash ?target_key } } }""",
    "totals": """SELECT (COUNT(DISTINCT ?np) AS ?nanopubs) (COUNT(DISTINCT ?key) AS ?keys) WHERE {
        GRAPH npa:graph { ?np npa:hasValidSignatureForPublicKeyHash ?key } }""",
}


def get(url, accept=None, method="GET"):
    req = urllib.request.Request(url, method=method)
    req.add_header("User-Agent", "nanopub-spaces-snapshot")
    if accept:
        req.add_header("Accept", accept)
    return urllib.request.urlopen(req, timeout=600)


def headers(host):
    with get(host + "/", method="HEAD") as r:
        return {k: v for k, v in r.headers.items() if k.lower().startswith("nanopub-query")}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--host", default="https://query.knowledgepixels.com")
    ap.add_argument("--out", help="snapshot directory (default: analysis/data/<today>)")
    ap.add_argument("--only", nargs="*", help="names of the queries to run (default: all)")
    args = ap.parse_args()
    host = args.host.rstrip("/")
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    out = (pathlib.Path(args.out) if args.out else pathlib.Path(__file__).parent / "data" / today) / "layers"
    out.mkdir(parents=True, exist_ok=True)
    info = {"host": host, "fetched": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "before": headers(host), "rows": {}}
    for name, query in QUERIES.items():
        if args.only and name not in args.only:
            continue
        url = host + "/repo/full?" + urllib.parse.urlencode({"query": PREFIXES + query})
        with get(url, accept="text/csv") as r:
            text = r.read().decode("utf-8").replace("\r\n", "\n")
        (out / f"{name}.csv").write_text(text, encoding="utf-8")
        info["rows"][name] = text.count("\n") - 1
        print(f"{name}: {info['rows'][name]} rows", flush=True)
    info["after"] = headers(host)
    if not args.only:
        (out / "instance.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    print("load counter", info["before"].get("Nanopub-Query-Load-Counter"), "->", info["after"].get("Nanopub-Query-Load-Counter"))


if __name__ == "__main__":
    main()

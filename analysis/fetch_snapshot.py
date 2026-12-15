#!/usr/bin/env python3
"""Fetch a snapshot of the live Spaces state from one Nanopub Query instance.

    python3 analysis/fetch_snapshot.py                  # writes analysis/data/<today>/
    python3 analysis/fetch_snapshot.py --host https://query.petapico.org

One instance is addressed directly, not through the router, so that all
queries of a snapshot read the same state (the instance's load counter and
nanopublication count are recorded in instance.json).
"""
import argparse
import datetime
import json
import pathlib
import urllib.parse
import urllib.request

PREFIXES = """
PREFIX npa: <http://purl.org/nanopub/admin/>
PREFIX gen: <https://w3id.org/kpxl/gen/terms/>
"""

# Resolves the pointer to the current validated state graph inside each query,
# as the state graph IRI changes with every rebuild.
STATE = "GRAPH npa:graph { <http://purl.org/nanopub/admin/thisRepo> npa:hasCurrentSpaceState ?g . }"

QUERIES = {
    # Validated role instantiations: totals, and per role tier. One record
    # (a role instantiation in one nanopublication) can name several agents,
    # so records and grants (record, space, agent) are counted separately.
    "validated_totals": f"""
        SELECT (COUNT(DISTINCT ?ri) AS ?records) (COUNT(*) AS ?grants)
               (COUNT(DISTINCT ?agent) AS ?agents) (COUNT(DISTINCT ?space) AS ?spaces)
        WHERE {{ {STATE} GRAPH ?g {{
            ?ri a gen:RoleInstantiation ; npa:forSpace ?space ; npa:forAgent ?agent . }} }}""",
    "custom_roles": f"""
        SELECT (COUNT(DISTINCT ?role) AS ?custom_roles)
        WHERE {{ {STATE} GRAPH ?g {{ ?ri a gen:RoleInstantiation ; gen:hasRole ?role . }} }}""",
    "validated_by_tier": f"""
        SELECT ?tier (COUNT(DISTINCT ?ri) AS ?records) (COUNT(*) AS ?grants)
               (COUNT(DISTINCT ?agent) AS ?agents)
               (COUNT(DISTINCT ?space) AS ?spaces)
        WHERE {{ {STATE} GRAPH ?g {{
            ?ri a gen:RoleInstantiation ; npa:forSpace ?space ; npa:forAgent ?agent ;
                npa:hasRoleType ?tier . }} }}
        GROUP BY ?tier ORDER BY ?tier""",
    # Relations between spaces and to their maintained resources.
    "relations": f"""
        SELECT ?relation (COUNT(*) AS ?n)
        WHERE {{ {STATE} GRAPH ?g {{ ?s ?relation ?o .
            FILTER(?relation IN (npa:isSubSpaceOf, npa:isMaintainedBy, npa:sameAsSpace)) }} }}
        GROUP BY ?relation ORDER BY ?relation""",
    # Everything extracted from the network, whether or not it validates.
    "extracted_totals": """
        SELECT (COUNT(DISTINCT ?ri) AS ?records) (COUNT(*) AS ?grants)
               (COUNT(DISTINCT ?agent) AS ?agents) (COUNT(DISTINCT ?space) AS ?spaces)
        WHERE { GRAPH npa:spacesGraph {
            ?ri a gen:RoleInstantiation ; npa:forSpace ?space ; npa:forAgent ?agent . } }""",
}

# Label and type of each Space, from the assertions of the nanopublications that
# define Spaces. Runs against the full repo, not the spaces repo.
SPACE_DEFINITIONS = """
PREFIX gen: <https://w3id.org/kpxl/gen/terms/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX np: <http://www.nanopub.org/nschema#>
PREFIX npa: <http://purl.org/nanopub/admin/>
PREFIX npx: <http://purl.org/nanopub/x/>
PREFIX dct: <http://purl.org/dc/terms/>
SELECT ?space ?np ?label ?type ?created WHERE {
  GRAPH npa:graph { ?np npx:hasNanopubType gen:Space ; np:hasAssertion ?a ; dct:created ?created . }
  GRAPH ?a { ?space a gen:Space .
    OPTIONAL { ?space rdfs:label ?label }
    OPTIONAL { ?space a ?type FILTER(?type != gen:Space) } } }"""

HEADERS = (
    "Nanopub-Query-Version",
    "Nanopub-Query-Status",
    "Nanopub-Query-Load-Counter",
    "Nanopub-Query-Loaded-Nanopub-Count",
    "Nanopub-Query-Loaded-Nanopub-Checksum",
)


def get(url, accept=None, method="GET"):
    req = urllib.request.Request(url, method=method)
    req.add_header("User-Agent", "nanopub-spaces-snapshot")
    if accept:
        req.add_header("Accept", accept)
    return urllib.request.urlopen(req, timeout=120)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--host", default="https://query.knowledgepixels.com")
    ap.add_argument("--out", help="output directory (default: analysis/data/<today>)")
    args = ap.parse_args()
    host = args.host.rstrip("/")

    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    out = pathlib.Path(args.out) if args.out else pathlib.Path(__file__).parent / "data" / today
    out.mkdir(parents=True, exist_ok=True)

    with get(host + "/", method="HEAD") as r:
        instance = {h: r.headers.get(h) for h in HEADERS}
    instance["host"] = host
    instance["fetched"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")

    with get(host + "/spaces.json") as r:
        spaces = json.load(r)["spaces"]
    (out / "spaces.json").write_text(json.dumps(spaces, indent=1) + "\n", encoding="utf-8")
    instance["space_refs"] = len(spaces)
    instance["space_iris"] = len({s["spaceIri"] for s in spaces})

    for name, query in QUERIES.items():
        url = host + "/repo/spaces?" + urllib.parse.urlencode({"query": PREFIXES + query})
        with get(url, accept="text/csv") as r:
            csv = r.read().decode("utf-8").replace("\r\n", "\n")
        (out / f"{name}.csv").write_text(csv, encoding="utf-8")
        print(f"== {name}\n{csv}")

    url = host + "/repo/full?" + urllib.parse.urlencode({"query": SPACE_DEFINITIONS})
    with get(url, accept="text/csv") as r:
        csv = r.read().decode("utf-8").replace("\r\n", "\n")
    (out / "space_defs.csv").write_text(csv, encoding="utf-8")
    print(f"== space_defs: {csv.count(chr(10)) - 1} rows")

    (out / "instance.json").write_text(json.dumps(instance, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(instance, indent=1))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()

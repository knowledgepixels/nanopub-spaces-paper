#!/usr/bin/env python3
"""Compare the complete Spaces state graph across Nanopub Query instances.

    python3 analysis/compare_instances.py                 # the default instances
    python3 analysis/compare_instances.py https://query.petapico.org https://query.nanodash.net

Each instance is addressed directly. For each, the script records the response
headers before and after, the IRIs of the current state graph and of the trust
state it was built from, and the state graph itself as N-Triples. The graphs are
then brought into a comparable form:

- bookkeeping triples are left out (npa:processedUpTo, npa:pendingScannedUpTo,
  npa:stateTripleCount), as they describe the build and not the state;
- the name of the state graph, which some row IRIs embed, is replaced;
- an account row, whose IRI is a hash that includes that name, is named by its
  agent and key.

Output goes to analysis/data/<today>/instances-<time>/: the raw graph of each
instance, and comparison.json with a SHA-256 hash of each comparable graph and
the number of triples that differ between each pair.
"""
import datetime
import hashlib
import itertools
import json
import pathlib
import sys
import urllib.parse
import urllib.request

NPA = "http://purl.org/nanopub/admin/"
UA = "nanopub-spaces-snapshot"
DEFAULT = [
    "https://query.knowledgepixels.com",
    "https://query.petapico.org",
    "https://query.nanodash.net",
    "https://query.nanopub.univie.ac.at",
]
BOOKKEEPING = {f"<{NPA}{p}>" for p in ("processedUpTo", "pendingScannedUpTo", "stateTripleCount")}


def headers(host):
    req = urllib.request.Request(host + "/", method="HEAD", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return {k.lower(): v for k, v in r.headers.items() if k.lower().startswith("nanopub-query")}


def query(host, repo, sparql, accept):
    url = f"{host}/repo/{repo}?" + urllib.parse.urlencode({"query": sparql})
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read().decode("utf-8")


def pointer(host, repo, predicate):
    out = query(host, repo,
                f"SELECT ?g WHERE {{ GRAPH <{NPA}graph> {{ <{NPA}thisRepo> <{NPA}{predicate}> ?g }} }}",
                "text/csv")
    lines = [l.strip() for l in out.splitlines() if l.strip()]
    return lines[1] if len(lines) > 1 else None


def comparable(ntriples, state_graph):
    """The triples of a state graph in a form that does not depend on the build."""
    name = state_graph[len(NPA + "spacestate/"):] if state_graph.startswith(NPA + "spacestate/") \
        else state_graph.rsplit("/", 1)[-1]
    triples = []
    for line in ntriples.splitlines():
        line = line.strip()
        if not line:
            continue
        s, p, o = line.rstrip(" .").split(" ", 2)
        triples.append((s, p, o))
    accounts = {}
    for s, p, o in triples:
        if s.startswith(f"<{NPA}accountstate/"):
            if p == f"<{NPA}agent>":
                accounts.setdefault(s, [None, None])[0] = o
            if p == f"<{NPA}pubkey>":
                accounts.setdefault(s, [None, None])[1] = o
    out = set()
    for s, p, o in triples:
        if p in BOOKKEEPING:
            continue
        if s in accounts:
            s = f"ACCOUNT({accounts[s][0]}|{accounts[s][1]})"
        out.add(f"{s} {p} {o}".replace(name, "STATE"))
    return out


def main():
    hosts = sys.argv[1:] or DEFAULT
    now = datetime.datetime.now(datetime.timezone.utc)
    out = pathlib.Path(__file__).parent / "data" / now.strftime("%Y-%m-%d") / ("instances-" + now.strftime("%H%M"))
    out.mkdir(parents=True, exist_ok=True)
    result = {"time": now.isoformat(timespec="seconds"), "instances": {}, "pairs": []}
    graphs = {}
    for host in hosts:
        label = urllib.parse.urlparse(host).netloc
        entry = {}
        try:
            entry["before"] = headers(host)
            entry["state_graph"] = pointer(host, "spaces", "hasCurrentSpaceState")
            entry["trust_state"] = pointer(host, "trust", "hasCurrentTrustState")
            nt = query(host, "spaces",
                       f"CONSTRUCT {{ ?s ?p ?o }} WHERE {{ GRAPH <{entry['state_graph']}> {{ ?s ?p ?o }} }}",
                       "application/n-triples")
            entry["after"] = headers(host)
            (out / f"{label}.nt").write_text(nt, encoding="utf-8")
            graphs[label] = comparable(nt, entry["state_graph"])
            entry["raw_triples"] = sum(1 for l in nt.splitlines() if l.strip())
            entry["triples"] = len(graphs[label])
            entry["sha256"] = hashlib.sha256("\n".join(sorted(graphs[label])).encode("utf-8")).hexdigest()
        except Exception as ex:  # an instance that does not answer is reported, not fatal
            entry["error"] = repr(ex)
        result["instances"][label] = entry
    for a, b in itertools.combinations(graphs, 2):
        only_a, only_b = graphs[a] - graphs[b], graphs[b] - graphs[a]
        result["pairs"].append({"a": a, "b": b, "only_a": len(only_a), "only_b": len(only_b)})
        if only_a or only_b:
            with open(out / f"diff-{a}-{b}.txt", "w", encoding="utf-8") as f:
                for t in sorted(only_a):
                    f.write(f"{a}\t{t}\n")
                for t in sorted(only_b):
                    f.write(f"{b}\t{t}\n")
    (out / "comparison.json").write_text(json.dumps(result, indent=2), encoding="utf-8")

    for label, e in result["instances"].items():
        if "error" in e:
            print(f"{label}: {e['error']}")
            continue
        b, a = e["before"], e["after"]
        print(f"{label}: version {b.get('nanopub-query-version')} load counter {b.get('nanopub-query-load-counter')}"
              f"{'' if b.get('nanopub-query-load-counter') == a.get('nanopub-query-load-counter') else ' (moved during export)'}"
              f" | trust state …{(e['trust_state'] or '')[-12:]} | {e['triples']} triples | sha256 {e['sha256'][:16]}")
    for p in result["pairs"]:
        print(f"{p['a']} vs {p['b']}: {p['only_a']} + {p['only_b']} triples differ")
    print(f"written to {out}")


if __name__ == "__main__":
    main()

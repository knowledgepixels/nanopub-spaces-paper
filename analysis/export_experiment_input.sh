#!/usr/bin/env bash
# Export the input of the replay experiment from one Nanopub Query instance.
#
#     analysis/export_experiment_input.sh                       # writes analysis/data/<today>/experiment/
#     analysis/export_experiment_input.sh https://query.petapico.org
#
# The files are what the authority resolver reads, and the state it had built from them:
#
#   spaces-extraction.nt     the extraction graph of the spaces repo (one group of rows per record)
#   spaces-admin.nt          the admin graph of the spaces repo (load numbers, signing keys, retractions)
#   trust-state.nt           the current trust-state graph of the trust repo
#   trust-state-graph.txt    the IRI of that graph
#   meta-introductions.nt    the introductions in the meta repo (source of the pending accounts)
#   live-state.nt            the state graph the instance pointed to at the time
#   instance-before.txt      the instance's headers before the export
#   instance-after.txt       and after: the load counter has to be the same in both
#
# One instance is addressed directly, not through the router, so that all files come from
# the same state. The replay itself is ResolverReplayExperimentTest in the nanopub-query
# repository, run with -Dspaces.experiment.data=<this directory>.
set -euo pipefail

H="${1:-https://query.knowledgepixels.com}"
D="$(cd "$(dirname "$0")" && pwd)/data/$(date -u +%F)/experiment"
UA=nanopub-spaces-snapshot
NPA=http://purl.org/nanopub/admin/

mkdir -p "$D"
cd "$D"

headers() { curl -s -I -m 20 -A "$UA" "$H/" | grep -i 'nanopub-query' | tr -d '\r'; }

# construct <repo> <query> <file>
construct() {
  curl -s -m 300 -G "$H/repo/$1" -H 'Accept: application/n-triples' -A "$UA" \
    --data-urlencode "query=$2" -o "$3" -w "$3 http=%{http_code} time=%{time_total}s\n"
}

headers > instance-before.txt

construct spaces "CONSTRUCT { ?s ?p ?o } WHERE { GRAPH <${NPA}spacesGraph> { ?s ?p ?o } }" spaces-extraction.nt
construct spaces "CONSTRUCT { ?s ?p ?o } WHERE { GRAPH <${NPA}graph> { ?s ?p ?o } }" spaces-admin.nt
construct trust "CONSTRUCT { ?s ?p ?o } WHERE {
  GRAPH <${NPA}graph> { <${NPA}thisRepo> <${NPA}hasCurrentTrustState> ?g }
  GRAPH ?g { ?s ?p ?o } }" trust-state.nt
curl -s -m 60 -G "$H/repo/trust" -H 'Accept: text/csv' -A "$UA" \
  --data-urlencode "query=SELECT ?g WHERE { GRAPH <${NPA}graph> { <${NPA}thisRepo> <${NPA}hasCurrentTrustState> ?g } }" \
  | tail -1 | tr -d '\r' > trust-state-graph.txt
construct meta "PREFIX npa: <${NPA}> PREFIX npx: <http://purl.org/nanopub/x/>
CONSTRUCT {
  ?np npa:isIntroductionOf ?agent ; npa:declaresPubkey ?pubkey ;
      npa:hasValidSignatureForPublicKeyHash ?pkh ; npa:hasLoadNumber ?ln .
  ?inv npx:invalidates ?np ; npa:hasValidSignatureForPublicKeyHash ?ipkh .
} WHERE { GRAPH npa:graph {
  ?np npa:isIntroductionOf ?agent ; npa:declaresPubkey ?pubkey ;
      npa:hasValidSignatureForPublicKeyHash ?pkh ; npa:hasLoadNumber ?ln .
  OPTIONAL { ?inv npx:invalidates ?np ; npa:hasValidSignatureForPublicKeyHash ?ipkh }
} }" meta-introductions.nt
construct spaces "CONSTRUCT { ?s ?p ?o } WHERE {
  GRAPH <${NPA}graph> { <${NPA}thisRepo> <${NPA}hasCurrentSpaceState> ?g }
  GRAPH ?g { ?s ?p ?o } }" live-state.nt

headers > instance-after.txt

wc -l ./*.nt
if ! diff -q <(grep -i 'load-counter' instance-before.txt) <(grep -i 'load-counter' instance-after.txt) > /dev/null; then
  echo "The load counter changed during the export: the files are not from one state. Run again." >&2
  exit 1
fi

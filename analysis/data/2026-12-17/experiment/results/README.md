# Replay experiment of 17 December 2026

Input: the files one level up, exported from one Nanopub Query instance (version 1.33.1, load
counter 119671) with `analysis/export_experiment_input.sh`, at the same load counter as the
snapshot in `analysis/data/2026-12-17/`.

Harness: `ResolverReplayExperimentTest` in the nanopub-query repository, compiled from the code of
release 1.33.1 and run as a plain Java program, one process pinned to one core per series, at
lowest priority. All results are in `v1.33.1/`. **The numbers in the paper and in `supplement.md`
are from here.**

| Files | Series | Options |
|---|---|---|
| `…-all-incremental-b1-…` | Build from scratch over all records, 100 random load orders | `subset=all batches=1 runs=100 skipHistoric=true` |
| `…-additions-…` | Update cycles, records that take nothing away, historic order and 100 random orders | `subset=additions batches=20 runs=100` |
| `…-all-incremental-b20-…` | Update cycles, all records, historic order and 10 random orders, no rebuild before the end | `subset=all batches=20 runs=10` |
| `inject-*` | 21 kinds of generated records added to the real ones | `part=inject` |

Files per series: `input-*.txt` (what was loaded, and the size of the reference state),
`runs-*.csv` (one line per order), `differences-*.tsv` (every differing row),
`reference-state-*.txt` (the reference state as sorted triples), `live-comparison.txt`
(reference state against the state the instance held), `inject-<kind>.txt` and
`inject-<kind>-details.tsv` (effect of one kind of generated record).

## Results

- Reference state (build from scratch, all 5,065 nanopublications): 42,588 triples, identical to
  the state the instance held (`live-comparison.txt`: 0 and 0). It has 2,579 role entries.
- Build from scratch in 100 random load orders: 100 identical to the reference, triple for
  triple. 41 seconds per build on average (36 to 53).
- Update cycles, records that take nothing away (3,921 nanopublications, reference of 16,307
  triples with 591 role entries), 101 orders: role holders, attached roles, aliases, sub-space
  links, maintained resources, governing refs, preset assignments and pending accounts are the
  same as the reference in all 101. The graphs differ in two kinds of rows: which grant record
  backs an admin (14 to 31 rows missing per order), and the tag that marks a sub-space link as
  derived from the IRI prefix when the link was declared later (1,168 rows over all orders).
- Update cycles, all records, 11 orders, compared before any rebuild: no role entry missing, 83
  to 344 extra. One sub-space link is missing in one order (`seed5`). In all 11 runs the rebuild
  flag is set at the end, and after the rebuild the state is identical to the reference.
- Generated records: see `v1.33.1/inject-*.txt`. No unauthorized kind (`U01` to `U13`) changes a
  role holder, attached role, alias, sub-space link or maintained resource of an existing Space.
  For 19 kinds one update cycle gives the same graph as a build from scratch; the two kinds that
  remove roles (`A02`, `A05`) flag a rebuild and are identical after it.
- Authorized kinds: `A01` gives a new admin in the 327 of 329 Spaces in which a root admin whom
  the definition names has an approved key. `A03` is recognized for 811 of 813 attached roles and
  `A04` for 611 of 612 attached observer roles (one role has no declaration among the records, the
  other is declared with the predicate of admins). `A02` removes 123 of 128 admins and `A05`
  1,215 of 1,233 role entries. The harness dates its revocations at 2026-12-15T12:00:00Z, so a
  grant that is dated later stays in effect (2 admins in `A02`, 13 entries in `A05`), and the
  admins who are root admins as signers of a root definition cannot be revoked (3 in `A02`, 5 in
  `A05`).

Earlier runs: `analysis/data/2026-12-14/experiment/results/` (versions 1.31.1 and 1.31.2) and
`analysis/data/2026-12-15/experiment/results/v1.33.1/` (first runs with 1.33.1).

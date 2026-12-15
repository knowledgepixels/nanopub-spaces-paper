# Replay experiment, runs of 14 and 15 December 2026

Input: the files one level up, exported from query.knowledgepixels.com (Nanopub Query 1.31.1,
load counter 119244) with `analysis/export_experiment_input.sh`.

Harness: `ResolverReplayExperimentTest` in the nanopub-query repository (there since release
1.31.2, with `scripts/export-spaces-replay-input.sh`), run as a plain Java program, one
process pinned to one core per series.

**The numbers in the paper are those of `merged-a13c28f/`**: all series on nanopub-query at
a13c28f, whose resolver code is that of release 1.31.2, run on 15 December. Every line of
these runs equals the corresponding run of the day before on the patched code, apart from
the running times.

Two versions of the resolver appear below:

- **current**: nanopub-query `main` at 4e654c6 (the code of release 1.31.1), run on
  14 December.
- **1.31.2**: the same with the change in `late-arrival-fix.patch` (a late pass for the admin
  tier in the incremental cycle, and new maintainers and members trigger the late sweep).

| Folder | Resolver | Series | Options |
|---|---|---|---|
| `merged-a13c28f/…-all-incremental-b1-…` | 1.31.2 | Build from scratch over all records, 100 random load orders | `subset=all batches=1 runs=100 skipHistoric=true` |
| `merged-a13c28f/…-additions-…` | 1.31.2 | Update cycles, records that take nothing away, historic order and 100 random orders | `subset=additions batches=20 runs=100` |
| `base/` | current | The same | the same |
| `merged-a13c28f/…-all-incremental-b20-…` | 1.31.2 | Update cycles, all records, historic order and 10 random orders, no rebuild before the end | `subset=all batches=20 runs=10` |
| `base2/` | current | The same | the same |
| `merged-a13c28f/inject-*` | 1.31.2 | 19 kinds of generated records added to the real ones | `part=inject` |

Four more folders exist on the machine where the runs were made and are not in the
repository (they are listed in `.gitignore`): `fix/`, `fix2/` and `fix3/` hold the runs of
14 December on the patched code, which `merged-a13c28f/` reproduces line for line, and
`first-pass/` holds earlier runs with an older harness, which are not used in the paper.

The build from scratch does not go through the code that the fix changes.

Files per series: `input-*.txt` (what was loaded, and the size of the reference state),
`runs-*.csv` (one line per order), `differences-*.tsv` (every differing row),
`reference-state-*.txt` (the reference state as sorted triples), `live-comparison.txt`
(reference state against the state the instance held), `inject-<kind>.txt` and
`inject-<kind>-details.tsv` (effect of one kind of generated record).

## Results

- Reference state (build from scratch, all records): 44,247 triples, identical to the state
  the instance held (`live-comparison.txt`: 0 and 0).
- Build from scratch in 100 random load orders: 100 identical to the reference, triple for triple.
- Update cycles, records that take nothing away (3,893 nanopublications, reference of 16,150
  triples with 584 role entries), 101 orders:
  - current: every order lacks role entries (4 to 53, mean 39.6), none has extra ones, no
    rebuild is flagged.
  - 1.31.2: role holders, attached roles, aliases, sub-space links, maintained resources,
    governing refs, preset assignments and pending accounts are the same as the reference in
    all 101. The graphs still differ in two kinds of rows: which grant record backs an admin
    (12 to 30 rows missing per order, and 32 extra over all orders), and the tag that marks a
    sub-space link as derived from the IRI prefix when the link was declared later (1,073
    over all orders).
- Update cycles, all records (5,037 nanopublications), 11 orders, compared before any rebuild:
  - current: 26 to 490 role entries missing, 81 to 265 extra.
  - 1.31.2: none missing, 82 to 269 extra.
  - In all 22 runs the rebuild flag is set at the end, and after the rebuild the state is
    identical to the reference.
- Generated records: see `merged-a13c28f/inject-*.txt`. No unauthorized kind changes a role holder,
  attached role, alias or maintained resource of an existing Space. For 17 kinds one update
  cycle gives the same graph as a build from scratch; the two kinds that remove roles flag a
  rebuild and are identical after it.

## Note on running times

In the rerun of 15 December, the kind of generated record with 4,288 revocations in one cycle
first failed: the resolver's check for revocations ran into its 60-second query limit, on a
slow core at lowest priority while the machine was busy. It passed on a faster core, with
the same result as the day before. The check takes tens of seconds in the in-memory store
when thousands of revocations arrive in one cycle.

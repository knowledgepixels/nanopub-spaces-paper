# Replay experiment against Nanopub Query 1.33.1 (2026-12-17)

Results of `ResolverReplayExperimentTest` (nanopub-query, merge commit `dfef821`, released as 1.33.1)
on the export in the parent folder (records of 2026-12-15). These runs check the three rule changes
of 1.33.1 on real records. The numbers in the paper and in `supplement.md` are not from here: they are
from the export of 2026-12-14 under version 1.31.2.

- `runs-all-incremental-b20-s0-n1.csv`: all records in 20 update cycles, once in the historic order and
  once shuffled (seed 0). Both runs flag a rebuild, and after it the state equals the build from scratch
  (41,595 triples, 0 missing, 0 extra).
- `inject-<class>.txt` and `-details.tsv`: generated records of 21 kinds (13 unauthorized `U`, 5 authorized
  `A`, 3 for the limit on creation times `L`), each kind added to the real records. `U12` (a later
  definition by an agent without a role for every Space, also retracted ones) and `U13` (a newer version
  of every preset by such an agent) are new in 1.33.1. No unauthorized kind loses or gains a role entry,
  attached role, alias, sub-space link, or maintained resource among those that existed before.

Against 1.33.0, `U12` brings back 749 role entries and 147 attached roles, and `U13` removes 770 role
entries and 332 attached roles (not stored here).

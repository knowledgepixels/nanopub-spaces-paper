# Snapshot analysis

## units

- nanopublications with space records: 4882
- nanopublications in spaces repo: 5040
- invalidations: 614
- space refs: 440
- space iris: 354
- space refs in effect: 329
- space iris in effect: 314
- space iris withdrawn: 40
- definition records: 554
- grant records found: 3725
- grants found: 4635
- agents in found grants: 1317
- approved accounts: 941
- approved agents: 835
- pending accounts: 399
- state triples: 44265

## state

- grant records recognized: 2175
- role rows: 2317
- grants recognized: 2558
- grants recognized per space: 2558
- role entries: 2265
- agents with a role: 831
- spaces with a role holder: 312
- spaces with an admin: 312
- by tier: {"AdminRole": {"grants": 924, "agents": 104, "spaces": 312}, "MaintainerRole": {"grants": 20, "agents": 18, "spaces": 16}, "MemberRole": {"grants": 798, "agents": 622, "spaces": 84}, "ObserverRole": {"grants": 1003, "agents": 220, "spaces": 147}}

## funnel

- recognized: 2558
- retracted or superseded by its signer: 545
- names an IRI for which no Space is defined: 1021
- Space has no recognized admin: 17
- role is not attached to the Space: 37
- key of the signer is not approved: 87
- agent already holds the role through another record: 22
- signer holds no role in the Space: 1
- signer holds a role that is too low: 346
- revoked: 1
- total: 4635

## signers of recognized grants

- AdminRole: {"a root admin": 801, "another admin": 15}
- MaintainerRole: {"a root admin": 18}
- MemberRole: {"a root admin": 793, "another admin": 5}
- ObserverRole: {"the agent named": 881, "a root admin": 45}
- all: {"a root admin": 1657, "another admin": 20, "the agent named": 881}

## definitions

- definition records: 554
- root definitions: 439
- later definitions for an existing ref: 115
- of these signed with the key of the root definition: 89
- refs: 440
- iris: 354
- refs in effect: 329
- iris in effect: 314
- iris with more than one ref in effect: 11
- withdrawn iris with a role holder: 0
- iris with more than one ref: 50
- of these all refs signed with one key: 38
- of these signed with different keys: 12
- refs whose root definition is retracted: 173
- iris with more than one ref not retracted: 12
- iris with more than one ref holding roles: 11
- max refs for one iri: 5

## revocations

- role revocations: 1
- role detachments: 6
- retractions and supersessions: 614
- space record nanopublications retracted or superseded: 574

## pending accounts

- accounts: 399
- agents: 269
- agents who also have an approved account: 0
- agents holding a role: 4
- role rows resting on a pending account: 3

## spaces by type

- Event: 198
- Group: 29
- Community: 29
- Project: 28
- Outlet: 7
- Program: 7
- Organization: 6
- Alliance: 5
- (several): 2
- Initiative: 2
- Campaign: 1

## all types seen

- Event: 198
- conference-ontology.owl#Workshop: 31
- Group: 30
- Community: 30
- Project: 29
- conference-ontology.owl#Tutorial: 22
- conference-ontology.owl#Session: 7
- Organization: 7
- Outlet: 7
- Program: 7
- 3PFF-Training: 6
- Virtual-Event: 6
- 3PFF-event: 6
- Alliance: 5
- FAIR-Awareness: 4
- Initiative: 2
- FIP-Event: 2
- Campaign: 1

## sub spaces

- links: 188
- links declared: 45
- links derived from iris only: 143
- links with a withdrawn space: 16
- spaces in a tree: 213
- spaces outside any tree: 101
- withdrawn spaces in a tree: 0
- trees: 25
- largest trees: [46, 41, 19, 16, 14]
- tree sizes: {"n": 25, "sum": 213, "min": 2, "median": 4, "mean": 8.52, "max": 46}
- spaces by depth: {"0": 126, "1": 113, "2": 44, "3": 31}
- max direct sub spaces: 40
- spaces with more than one parent: 0

## maintained resources

- resources: 320
- spaces with one: 50
- per space: {"n": 50, "sum": 322, "min": 1, "median": 1.0, "mean": 6.44, "max": 45}

## concentration

- admins: 104
- spaces with an admin: 312
- admins per space: {"n": 312, "sum": 742, "min": 1, "median": 2.0, "mean": 2.38, "max": 12}
- spaces with one admin: 87
- spaces per admin: {"n": 104, "sum": 742, "min": 1, "median": 1.0, "mean": 7.13, "max": 242}
- admins of one space: 65
- spaces of the five most active admins: [242, 119, 56, 53, 41]
- spaces with one of the five as admin: 298
- spaces with only the five as admins: 176
- spaces with the most active admin: 242
- spaces with only the most active admin: 24
- given group: {"agents": 3, "rank_among_admins_by_spaces": [1, 2, 3], "spaces_with_one_of_them_as_admin": 292, "spaces_with_only_them_as_admins": 119, "spaces_with_an_admin_outside_the_group": 193, "spaces_with_no_admin_from_the_group": 20, "admins_outside_the_group": 101, "spaces_where_they_hold_any_role": 297, "spaces_with_a_role_holder_outside_the_group": 240, "root_definitions_not_retracted_signed_by_them": 191, "agents_with_a_role_outside_the_group": 828}
- keys that signed a root definition not retracted: 28
- root definitions of the five most active keys: [75, 48, 27, 25, 20]
- root definitions not retracted: 267

## agents per space

- all tiers: {"n": 312, "sum": 1958, "min": 1, "median": 4.0, "mean": 6.28, "max": 106}
- AdminRole: {"n": 312, "sum": 742, "min": 1, "median": 2.0, "mean": 2.38, "max": 12}
- MaintainerRole: {"n": 16, "sum": 18, "min": 1, "median": 1.0, "mean": 1.12, "max": 3}
- MemberRole: {"n": 84, "sum": 783, "min": 1, "median": 3.0, "mean": 9.32, "max": 96}
- ObserverRole: {"n": 147, "sum": 722, "min": 1, "median": 3, "mean": 4.91, "max": 30}

## spaces per agent

- agents: 831
- dist: {"n": 831, "sum": 1958, "min": 1, "median": 1, "mean": 2.36, "max": 251}
- agents in more than one space: 202

## largest spaces

- values: [{"agents": 106, "space": "https://w3id.org/spaces/semantics/2026-eu", "label": "SEMANTiCS 2026"}, {"agents": 76, "space": "https://w3id.org/spaces/iswc/2026", "label": "25th International Semantic Web Conference (ISWC) 2026"}, {"agents": 54, "space": "https://w3id.org/spaces/FAIR-Implementation-Space", "label": "FAIR Implementation Space"}, {"agents": 47, "space": "https://w3id.org/spaces/iswc/2026/sci-k", "label": "6th International Workshop on Scientific Knowledge Representation, Discovery, and Assessment (Sci-K 2026)"}, {"agents": 33, "space": "https://w3id.org/spaces/iswc/2026/om", "label": "21st International Workshop on Ontology Matching (OM-2026)"}, {"agents": 31, "space": "https://w3id.org/spaces/fdo-conference-2026", "label": "3rd FAIR Digital Objects Conference"}, {"agents": 28, "space": "https://w3id.org/spaces/iswc/2026/swodch", "label": "6th International Workshop on Semantic Web and Ontology Design for Cultural Heritage, SWODCH 2026"}, {"agents": 28, "space": "https://w3id.org/spaces/iswc/2026/semats", "label": "SeMatS 2026 Third International Workshop on Semantic Materials Science: Harnessing the Power of Semantic Web Technologies in Materials Science"}, {"agents": 28, "space": "https://w3id.org/spaces/iswc/2026/dmkg", "label": "2nd International Workshop on Data Management for Knowledge Graphs (DMKG 2026)"}, {"agents": 27, "space": "https://w3id.org/spaces/iswc/2026/glow", "label": "Graph-Enhanced LLMs for Trustworthy Web Data Management"}]

## test spaces

- test spaces: 14
- other spaces: 300
- with a role holder: {"test": 13, "other": 299}
- role entries: {"test": 34, "other": 2231}
- agents with a role: {"test": 10, "other": 826, "only_in_test_spaces": 5}
- grants found: {"test": 407, "other": 3012}
- unrecognized grants in test spaces: {"retracted or superseded by its signer": 21, "Space has no recognized admin": 1, "signer holds no role in the Space": 1, "agent already holds the role through another record": 1, "signer holds a role that is too low": 346, "key of the signer is not approved": 1}
- admins per space without test: {"n": 299, "sum": 721, "min": 1, "median": 2, "mean": 2.41, "max": 12}
- agents per space without test: {"n": 299, "sum": 1929, "min": 1, "median": 4, "mean": 6.45, "max": 106}
- spaces with the most active admin without test: 230
- spaces with an admin without test: 299
- spaces with only the five as admins without test: 168

## growth

- first month: 2025-05
- last month: 2026-12
- by year: {"2025": {"spaces": 38, "grants": 165, "agents": 50}, "2026": {"spaces": 276, "grants": 2100, "agents": 781}}


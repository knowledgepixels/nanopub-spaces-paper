# Snapshot analysis

## units

- nanopublications with space records: 4907
- nanopublications in spaces repo: 5065
- invalidations: 614
- space refs: 441
- space iris: 355
- space refs in effect: 329
- space iris in effect: 315
- space iris withdrawn: 40
- definition records: 555
- grant records found: 3739
- grants found: 4650
- agents in found grants: 1318
- approved accounts: 944
- approved agents: 838
- pending accounts: 402
- state triples: 42591

## state

- grant records recognized: 2195
- role rows: 2332
- grants recognized: 2583
- grants recognized per space: 2583
- admin entries of root definition signers without a grant: 5
- role entries: 2280
- agents with a role: 834
- spaces with a role holder: 315
- spaces with an admin: 315
- by tier: {"AdminRole": {"grants": 939, "agents": 107, "spaces": 315}, "MaintainerRole": {"grants": 20, "agents": 18, "spaces": 16}, "MemberRole": {"grants": 800, "agents": 623, "spaces": 85}, "ObserverRole": {"grants": 1004, "agents": 220, "spaces": 147}}

## attached roles

- attached roles in spaces in effect: 787
- distinct roles: 39
- spaces with one: 255

## funnel

- recognized: 2583
- retracted or superseded by its signer: 545
- names an IRI for which no Space is defined: 1021
- Space has no recognized admin: 15
- role is not attached to the Space: 37
- key of the signer is not approved: 87
- agent already holds the role through another record: 14
- signer holds no role in the Space: 1
- signer holds a role that is too low: 346
- revoked: 1
- total: 4650

## signers of recognized grants

- AdminRole: {"a root admin": 815, "another admin": 15}
- MaintainerRole: {"a root admin": 18}
- MemberRole: {"a root admin": 795, "another admin": 5}
- ObserverRole: {"the agent named": 890, "a root admin": 45}
- all: {"a root admin": 1673, "another admin": 20, "the agent named": 890}

## definitions

- definition records: 555
- root definitions: 440
- later definitions for an existing ref: 115
- of these signed with the key of the root definition: 89
- refs: 441
- iris: 355
- refs in effect: 329
- iris in effect: 315
- iris with more than one ref in effect: 10
- withdrawn iris with a role holder: 0
- iris with more than one ref: 50
- of these all refs signed with one key: 38
- of these signed with different keys: 12
- refs whose root definition is retracted: 173
- iris with more than one ref not retracted: 12
- iris with more than one ref holding roles: 10
- max refs for one iri: 5

## revocations

- role revocations: 1
- role detachments: 6
- retractions and supersessions: 614
- space record nanopublications retracted or superseded: 574

## pending accounts

- accounts: 402
- agents: 270
- agents who also have an approved account: 0
- agents holding a role: 5
- role rows resting on a pending account: 3

## spaces by type

- Event: 198
- Group: 30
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
- Group: 31
- Community: 30
- Project: 29
- conference-ontology.owl#Tutorial: 22
- conference-ontology.owl#Session: 7
- Outlet: 7
- Program: 7
- Organization: 7
- 3PFF-event: 6
- Virtual-Event: 6
- 3PFF-Training: 6
- Alliance: 5
- FAIR-Awareness: 4
- FIP-Event: 2
- Initiative: 2
- Campaign: 1

## sub spaces

- links: 183
- links declared: 100
- links derived from iris only: 83
- links with a withdrawn space: 12
- spaces in a tree: 208
- spaces outside any tree: 107
- withdrawn spaces in a tree: 0
- trees: 25
- largest trees: [46, 41, 19, 16, 14]
- tree sizes: {"n": 25, "sum": 208, "min": 2, "median": 4, "mean": 8.32, "max": 46}
- spaces by depth: {"0": 132, "1": 113, "2": 39, "3": 31}
- max direct sub spaces: 40
- spaces with more than one parent: 0

## maintained resources

- resources: 326
- spaces with one: 52
- per space: {"n": 52, "sum": 328, "min": 1, "median": 1.5, "mean": 6.31, "max": 45}

## concentration

- admins: 107
- spaces with an admin: 315
- admins per space: {"n": 315, "sum": 752, "min": 1, "median": 2, "mean": 2.39, "max": 12}
- spaces with one admin: 86
- spaces per admin: {"n": 107, "sum": 752, "min": 1, "median": 1, "mean": 7.03, "max": 244}
- admins of one space: 68
- spaces of the five most active admins: [244, 119, 56, 55, 43]
- spaces with one of the five as admin: 300
- spaces with only the five as admins: 176
- spaces with the most active admin: 244
- spaces with only the most active admin: 23
- given group: {"agents": 3, "rank_among_admins_by_spaces": [1, 2, 3], "spaces_with_one_of_them_as_admin": 294, "spaces_with_only_them_as_admins": 116, "spaces_with_an_admin_outside_the_group": 199, "spaces_with_no_admin_from_the_group": 21, "admins_outside_the_group": 104, "spaces_where_they_hold_any_role": 299, "spaces_with_a_role_holder_outside_the_group": 244, "root_definitions_not_retracted_signed_by_them": 192, "agents_with_a_role_outside_the_group": 831}
- keys that signed a root definition not retracted: 28
- root definitions of the five most active keys: [75, 49, 27, 25, 20]
- root definitions not retracted: 268

## agents per space

- all tiers: {"n": 315, "sum": 1967, "min": 1, "median": 4, "mean": 6.24, "max": 106}
- AdminRole: {"n": 315, "sum": 752, "min": 1, "median": 2, "mean": 2.39, "max": 12}
- MaintainerRole: {"n": 16, "sum": 18, "min": 1, "median": 1.0, "mean": 1.12, "max": 3}
- MemberRole: {"n": 85, "sum": 785, "min": 1, "median": 3, "mean": 9.24, "max": 96}
- ObserverRole: {"n": 147, "sum": 725, "min": 1, "median": 3, "mean": 4.93, "max": 30}

## spaces per agent

- agents: 834
- dist: {"n": 834, "sum": 1967, "min": 1, "median": 1.0, "mean": 2.36, "max": 253}
- agents in more than one space: 202

## largest spaces

- values: [{"agents": 106, "space": "https://w3id.org/spaces/semantics/2026-eu", "label": "SEMANTiCS 2026"}, {"agents": 76, "space": "https://w3id.org/spaces/iswc/2026", "label": "25th International Semantic Web Conference (ISWC) 2026"}, {"agents": 54, "space": "https://w3id.org/spaces/FAIR-Implementation-Space", "label": "FAIR Implementation Space"}, {"agents": 47, "space": "https://w3id.org/spaces/iswc/2026/sci-k", "label": "6th International Workshop on Scientific Knowledge Representation, Discovery, and Assessment (Sci-K 2026)"}, {"agents": 33, "space": "https://w3id.org/spaces/iswc/2026/om", "label": "21st International Workshop on Ontology Matching (OM-2026)"}, {"agents": 31, "space": "https://w3id.org/spaces/fdo-conference-2026", "label": "3rd FAIR Digital Objects Conference"}, {"agents": 28, "space": "https://w3id.org/spaces/iswc/2026/swodch", "label": "6th International Workshop on Semantic Web and Ontology Design for Cultural Heritage, SWODCH 2026"}, {"agents": 28, "space": "https://w3id.org/spaces/iswc/2026/semats", "label": "SeMatS 2026 Third International Workshop on Semantic Materials Science: Harnessing the Power of Semantic Web Technologies in Materials Science"}, {"agents": 28, "space": "https://w3id.org/spaces/iswc/2026/dmkg", "label": "2nd International Workshop on Data Management for Knowledge Graphs (DMKG 2026)"}, {"agents": 27, "space": "https://w3id.org/spaces/iswc/2026/glow", "label": "Graph-Enhanced LLMs for Trustworthy Web Data Management"}]

## test spaces

- test spaces: 14
- other spaces: 301
- with a role holder: {"test": 14, "other": 301}
- role entries: {"test": 36, "other": 2244}
- agents with a role: {"test": 11, "other": 828, "only_in_test_spaces": 6}
- grants found: {"test": 407, "other": 3027}
- unrecognized grants in test spaces: {"retracted or superseded by its signer": 21, "signer holds no role in the Space": 1, "agent already holds the role through another record": 1, "signer holds a role that is too low": 346, "key of the signer is not approved": 1}
- admins per space without test: {"n": 301, "sum": 729, "min": 1, "median": 2, "mean": 2.42, "max": 12}
- agents per space without test: {"n": 301, "sum": 1936, "min": 1, "median": 4, "mean": 6.43, "max": 106}
- spaces with the most active admin without test: 231
- spaces with an admin without test: 301
- spaces with only the five as admins without test: 168

## growth

- first month: 2025-05
- last month: 2026-12
- by year: {"2025": {"spaces": 38, "grants": 169, "agents": 52}, "2026": {"spaces": 277, "grants": 2111, "agents": 782}}


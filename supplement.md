# Supplementary details of the evaluation and proofs

This document contains the parts of the evaluation that the paper gives only in summary (Section 6),
and longer versions of the proofs of Section 4.2, with all rules as definitions (Section S5).
Table and section numbers without the prefix S refer to the paper. All numbers are from the snapshot of
15 December 2026 (`analysis/data/2026-12-15/`) and from the replay experiment on the export of
14 December 2026 (`analysis/data/2026-12-14/experiment/`, whose `results/README.md` describes all runs).

## S1 Views, governed definitions, and reuse (Section 6.2)

Table 3 of the paper shows the records of each layer that the snapshot contains (R1), all of which are nanopublications in the same network. We count a record if no nanopublication with the same key retracts or supersedes it. Queries, views, and templates do not belong to a Space by themselves. A view is connected to a Space by a view display or a preset, and 288 of the 314 Spaces have at least one of these.

The snapshot contains 581 view versions in effect. Most of them are tables (428), followed by lists (58) and figures that the query computes (22), and the rest belong to eight other types. About 43% of these views (250) offer at least one action. The views offer 425 actions in total, and 419 of these actions open a template. These actions lead to 199 template versions. In the whole network, 9,747 nanopublications name one of these versions as the template they were created from, and 21,138 name some version of the same templates. Both numbers are upper bounds for the content that was created through views, because users can also open a template directly.

Some views and templates name a Space that governs them (R4). The snapshot contains 157 such views and 98 such templates, and 23 Spaces govern at least one of them. Any member of the governing Space can sign a new version of such a definition, and the signer of the first version has no special right. We found more than one version for 95 of the governed views and 65 of the governed templates, with a maximum of 15 versions for a view and 47 for a template. For 21 views and 20 templates, the versions were signed with more than one key. Some definitions are therefore maintained by several members together, although most of them have had a single maintainer so far.

Several results concern reuse across Spaces (R5). View displays show 383 different views. Of these, 114 appear in more than one Space, one of them in 84 Spaces, and 42 appear in a Space where the signer of the view holds no role. Presets and queries are shared as well, as 11 of the 16 presets in use are assigned in more than one Space and 17 queries serve more than one view. Nanopublications were created from 1,417 templates, and 625 of these templates were used with more than one key. Finally, 202 of the 831 agents with a role hold roles in more than one Space.

## S2 Definitions, revocations, and accounts (Section 6.3)

*Definitions, revocations, and accounts.* The snapshot contains 554 definition records, 115 of which are later definitions for an existing Space. For 50 of the 354 IRIs, more than one root definition has been published. In 38 of these cases, all root definitions were signed with the same key, which indicates that the founder started again, and in the other 12 cases the keys differ. At the time of the snapshot, 11 IRIs have more than one root definition in effect, and all the resulting Spaces have role holders. Agents rarely remove a role from somebody else. The snapshot contains only one role revocation and six records that detach a role from a Space, whereas signers retracted or superseded 574 of the 4,882 nanopublications themselves. The state also lists 399 keys of 269 agents who have published an introduction but are not approved by the trust state. Such an agent can name itself as an observer and has no other effect, and four of these agents hold an observer role in this way.

*Grants by outcome.* Table S1 lists the 4,635 grants of the snapshot by outcome, of which Section 6.3 names the largest groups. We list an unrecognized grant under the first reason that applies.

**Table S1.** The grants in the snapshot by outcome.

| Outcome | Grants |
|---|---|
| Recognized | 2,558 |
| Retracted or superseded by the signer | 545 |
| Names an IRI for which no Space is defined | 1,021 |
| Names a Space that was withdrawn or has no recognized admin | 17 |
| Names a role that is not attached to the Space | 37 |
| Signed with a key that is not approved | 87 |
| Repeats a role that the agent already holds | 22 |
| Signed by an agent without the required role in the Space | 347 |
| Revoked | 1 |

## S3 Replay experiment (Section 6.3)

We also tested the implementation against the two theorems of Section 4.2 and the control of the root admins (Section S5.4) by replaying the real records under controlled conditions. One day before the snapshot, we exported everything that the resolver reads from one instance, namely 5,037 nanopublications with the extracted records, the trust state, and the introductions of agents. We then ran the resolver of Nanopub Query 1.31.2 on this export in a test harness with an in-memory triple store. A build from scratch in the harness gave a state of 44,247 triples, which is identical to the state of the instance at the time of the export and serves as the reference below. The reference contains 2,568 role entries in 327 Spaces with at least one admin, where each root definition counts as a separate Space.

*Arrival order.* Theorem 1 says that the order of the records makes no difference. We loaded the records in 100 random orders and built the state from scratch each time, and all 100 states were identical to the reference, triple for triple. An instance in operation does not build from scratch, however. The resolver updates the state in cycles as records arrive, and it rebuilds the state only after a cycle has removed an entry that other entries may depend on. We therefore also loaded the records in 20 batches, with one update cycle per batch and no rebuild. We first did this for the 3,893 nanopublications that take nothing away, which excludes every retraction, revocation, and detachment. We used 101 orders, namely the original load order of the instance and 100 random ones. In all of them, the update cycles gave the same role holders, attached roles, aliases, sub-space links, and maintained resources as the build from scratch. The graphs were not fully identical in these runs, as they differed in the grant record that is listed for an admin with several grant records and in a tag on some sub-space links. We then repeated the procedure for all records, in 11 orders. In these runs, the state after the last cycle still contained between 82 and 269 role entries that the rules no longer recognize, because a retraction had removed their basis, but no role entry was missing. The resolver had flagged a rebuild in each run, and the state after the rebuild was identical to the reference. An instance checks every ten minutes whether a rebuild is flagged. Between a retraction and the next rebuild, an instance can therefore list a role holder whom the rules no longer recognize.

The experiment revealed one defect in version 1.31.1, which the instances ran at the time of the export. An admin grant takes effect through a definition that names the signer as a root admin, or through a grant that makes the signer an admin. If the instance had loaded the admin grant before that definition or that grant, the update cycles never recognized it, and the resolver flagged no rebuild. On the records that take nothing away, each of the 101 orders lost role entries in this way, 40 of 584 on average, and no order gained an entry. The defect thus removed authority but never added any, and each rebuild repaired the loss. The defect is fixed in version 1.31.2.

*Unauthorized and authorized records.* Theorem 2 and the control of the root admins say which records can change a Space. To test this, we generated records of 19 kinds, aimed each kind at all Spaces of the reference state at once, added the generated records to the real ones, and compared the resulting state with the reference (Table S2). The generated records were signed either by an agent with an approved key and no role in any Space, or by agents with a role that is too low for the record. None of the 11 kinds of unauthorized records changed a role holder, an attached role, an alias, or a maintained resource of any Space. The authorized records took effect wherever the rules give them effect. The only exceptions are two attached roles for which the resolver did not recognize a grant, because the declaration of one role is not among the records and the declaration of the other uses the predicate that is reserved for admins. We applied each kind in one update cycle and also in a build from scratch. The two states were identical for 17 kinds. The other two kinds, which remove roles, flagged a rebuild, and the two states were identical after the rebuild.

**Table S2.** Generated records that we added to the real records, and the effect on the Spaces of the reference state.

| Records | Signed by | Number | Effect |
|---|---|---|---|
| Grants of the admin role or of an attached role, revocations of every role entry, attachments and detachments of roles, aliases, maintained resources, retractions of every record (7 kinds) | An agent without a role | 354 to 4,879 per kind | None |
| Grants and revocations of roles at or above the tier of the signer (2 kinds) | Holders of a lower role | 777 and 4,288 | None |
| A root definition for the IRI of every Space, and one for a new IRI below it (2 kinds) | An agent without a role | 354 each | No role changes. Each is a further Space |
| Admin grant | A root admin | 327 | A new admin in all 327 Spaces that have an admin |
| Grant of every attached role | A root admin | 1,175 | Recognized for 814 of 816 attached roles |
| Grant of every attached observer role | The agent named | 934 | Recognized for 615 of 616 attached roles |
| Revocation of every admin who is not a root admin | A root admin | 124 | All of them removed, together with the grants and attachments that only these admins had signed |
| Revocation of every role entry | The agent named | 1,223 | All removed |

Two of the results illustrate limits that the paper states in its Discussion. The first limit concerns root definitions. A root definition by an outsider changes no role in an existing Space, but it creates a further Space for the same IRI, and the rules do not decide between the two. Such a Space also takes part in sub-space links, because the resolver derives a sub-space link from the IRIs when no record declares a parent. The rival Spaces therefore appeared as parents of 205 existing sub-spaces, and a Space that an outsider defined at an IRI below an existing Space likewise appeared as a sub-space of that Space. The second limit concerns creation times, which are stated by the signer. We let an admin sign an admin grant with a date in the year 2099 and let a root admin revoke the grant with the current date. The grant stayed in effect in all 327 Spaces, because the newer one of a grant and a revocation counts. A revocation with a later date than the grant removed the grant in all Spaces, and so did the removal of the admin who had signed the grant.

## S4 Distribution (Section 6.4)

This section describes who uses Spaces and asks whether a single party is in charge in practice (R2). The 314 Spaces comprise 198 events, 29 groups, 29 communities, 28 projects, and 30 Spaces of other types. Sub-space links connect 213 of them into 25 trees, the largest of which has 46 Spaces, and no Space lies more than three levels below the root of its tree. The other 101 Spaces stand alone.

All but 2 of the 314 Spaces have at least one admin, and 104 agents are an admin of at least one Space. The median Space has two admins and the maximum is twelve, while 87 Spaces have a single admin. Most admins (65 of 104) are an admin of a single Space, but the five most active admins have 242, 119, 56, 53, and 41 Spaces. The three most active admins are the authors of this paper, and the fourth is a software agent. At least one author is an admin in 292 of the 312 Spaces, and in 119 of these Spaces no other agent is an admin. On the other hand, 193 Spaces have an admin who is not an author, and 240 Spaces have a role holder who is not an author. The rules therefore need no central party, but the use of Spaces is not decentralized so far, because the developers set up most Spaces or helped to set them up.

The 831 agents with a role are spread unevenly over the Spaces. The median Space has four role holders, and the largest has 106. Members exist in 84 Spaces, with a median of 3 and a maximum of 96, and observers exist in 147 Spaces, with a median of 3 and a maximum of 30. Only 18 agents are maintainers, in 16 Spaces. Fig. 2 of the paper shows the growth since the first records in 2025. Of the 314 Spaces, 38 were defined by the end of 2025, and 76 were defined in October 2026 alone, 40 of which belong to the events of one conference.

## S5 Proofs of the theorems (Section 4.2)

This section states the rules of Section 4.1 as definitions and gives the proofs of Section 4.2 with all steps. The definitions follow the resolver of Nanopub Query 1.33.1.

### S5.1 Definitions

*Records.* Let *N* be a finite set of records and let τ be the trust state, which maps each approved key to one agent. Each record *x* has a key, a creation time that its signer states, and an identifier. We say that an agent *a* signs *x* if τ maps the key of *x* to *a*. A record under a key that is not approved is signed by nobody. We say that a record *y* is later than a record *x* if *y* states a later creation time than *x*, or if the two times are equal and *y* is a revocation or detachment and *x* a grant or attachment.

*Retraction.* A grant, an attachment, a definition, or a declaration *x* is retracted in *N* if *N* contains a retraction of *x* under the key of *x*. Revocations, detachments, and retractions cannot be retracted. Two facts follow that the proofs use. A record that is retracted in *N* is also retracted in every larger set. A record that is not retracted in *N* is not retracted in *N* ∪ *M* if no record of *M* has its key.

*Space.* We fix a root definition *d* that names an IRI *s* and a set of agents as admins. A root definition defines a Space only if an agent signs it, so we assume that τ maps the key of *d* to an agent. The set *R* of root admins consists of the agents that *d* names and of the agent who signs *d*. A later definition is a definition that refers to *d*. The Space is live in *N* if *N* contains *d* or a later definition that a root admin signs, and this definition is not retracted. Any agent can publish a later definition, and one that no root admin signs has no effect on whether the Space is live. The state of a Space that is not live is empty, and we assume below that the Space is live.

*Admins.* An admin grant names *s* and an agent *b*, and an admin revocation names the same. An admin revocation counts if a root admin or the agent *b* named signs it. An admin grant *g* is live if no admin revocation for *b* that counts is later than *g*. For a set *X* of agents, let *F*(*X*) be the union of *R* and the set of all agents *b* for whom *N* contains an admin grant that is not retracted, that is live, and that an agent in *X* signs. The set *A* of admins is the smallest set *X* with *F*(*X*) ⊆ *X*.

*Attached roles.* A role ρ is attached if *N* contains an attachment of ρ to the Space that is not retracted and that an admin signs, and no detachment of ρ that an admin signs is later than it.

*Maintainers, members, observers.* A grant names the Space, an agent *b*, and a role ρ, and a revocation names the same. An agent *b* is a maintainer if *N* contains a grant of an attached role ρ of the maintainer tier to *b* that is not retracted and that an admin signs, and no revocation for *b* and ρ that an admin or *b* signs is later than this grant. The members are defined in the same way with roles of the member tier, where an admin or a maintainer signs the grant, and an admin, a maintainer, or *b* signs the revocation. The observers are defined in the same way with roles of the observer tier, where an admin, a maintainer, a member, or *b* signs the grant or the revocation.

*Aliases and presets.* The resolver has two further rules, which Section 4.1 leaves out. An IRI α is an alias of the Space if *N* contains a declaration of α that is not retracted and that an admin of the Space signs, and if no Space with the IRI α has an admin who is not an admin of this Space. A grant, revocation, attachment, or detachment of a role below the admin tier can name the Space by an alias. A preset is assigned to the Space if the latest assignment of this preset to the Space among those that admins sign is an activation and is not retracted. The roles that the latest version of an assigned preset lists are then attached, unless a later detachment by an admin applies. The latest version is taken over the versions that are not retracted and that have the key of the version that the assignment names. We call the rules without these two the core rules.

### S5.2 Theorem 1 (Well-defined state)

*A set of records and a trust state give exactly one state for each Space. The order in which the records arrive or are processed makes no difference.*

*Proof.* Whether a record is retracted depends only on *N*. Whether the Space is live therefore depends only on *N*, and *R* is read from *d* and τ.

We first show that the set *A* exists and is unique. Whether an admin revocation counts depends on *R*, on τ, and on the agent that the revocation names. Whether an admin grant is live therefore depends only on *N*, τ, and *R*, and not on *X*. The set *X* enters the definition of *F* only through the condition that an agent in *X* signs the grant, so *X* ⊆ *Y* implies *F*(*X*) ⊆ *F*(*Y*). Let *U* be the finite set of the agents in *R* and the agents that the admin grants in *N* name. *F* maps subsets of *U* to subsets of *U*. The sets *X*₀ = ∅ and *X*ₖ₊₁ = *F*(*X*ₖ) form an increasing chain by induction on *k*, because ∅ ⊆ *F*(∅) and *F* is monotone. The chain is constant from some *k* ≤ |*U*| on, and its limit *X*ₖ satisfies *F*(*X*ₖ) = *X*ₖ. If *F*(*X*) ⊆ *X* for some set *X*, then *X*ₖ ⊆ *X* for all *k* by induction, since *X*ₖ₊₁ = *F*(*X*ₖ) ⊆ *F*(*X*) ⊆ *X*. The limit is therefore the smallest set *X* with *F*(*X*) ⊆ *X*, and this set is unique.

The definition of *A* for one root definition does not refer to any other Space, so the admins of all Spaces are determined at this point. The aliases of a Space are defined from *N*, τ, and the admins of this Space and of the Spaces with the IRI of the alias. The assigned presets and the attached roles are defined from *N*, τ, the admins, and the aliases. The maintainers are defined from these and from *N* and τ, the members from these and the maintainers, and the observers from these and the members. No definition refers to a set that is defined after it, so each of these sets is determined once the earlier ones are.

The state is thus a function of the set *N* and of τ. A set has no order, so the order in which the records arrive or are processed makes no difference. □

### S5.3 Theorem 2 (Bounded authority)

*Agents cannot change, alone or together, who holds a role of a tier above their own. An agent without a role counts as an observer here.*

We prove the following slightly more general form. Let *t* be the admin, maintainer, or member tier. Let *N* be a set of records in which the Space is live. Let *M* be a finite set of further records, none of which is signed by an agent who holds a role of the tier *t* or above in the state of *N*. Then, under the core rules, every tier from *t* upwards has the same agents in the state of *N* ∪ *M* as in the state of *N*. An agent without a role counts as below the member tier here. The observer tier is left out because every agent can declare itself an observer.

*Proof.* We call a key high if τ maps it to an agent who holds a role of the tier *t* or above in the state of *N*. No record of *M* has a high key. Every definition that keeps the Space live in *N* has a high key, because an agent in *R* signs it, and the agents in *R* are admins in the state of *N*. Hence *M* contains no retraction of such a definition, and the Space is live in *N* ∪ *M*. We write *A* and *F* for the admins and the function of Section S5.1 with the records *N*, and *A′* and *F′* for the same with the records *N* ∪ *M*.

*Admins.* We show *A′* ⊆ *A* first. For this it suffices to show *F′*(*A*) ⊆ *A*, because *A′* is the smallest set that is closed under *F′*. Let *b* be in *F′*(*A*) and not in *R*. Then *N* ∪ *M* contains an admin grant *g* for *b* that is not retracted in *N* ∪ *M*, that is live in *N* ∪ *M*, and that an agent in *A* signs. The key of *g* is high, so *g* is in *N*. The grant is not retracted in *N*, because a record that is retracted in *N* is retracted in every larger set. The grant is also live in *N*, because an admin revocation in *N* that counts and is later than *g* would also be in *N* ∪ *M* and would count there. Hence *b* is in *F*(*A*) = *A*.

We now show *A* ⊆ *A′*, for which it suffices to show *F*(*A′*) ⊆ *A′*. Let *b* be in *F*(*A′*) and not in *R*. Since *A′* ⊆ *A* and *F* is monotone, *b* is in *F*(*A*) = *A*, so *b* is an admin in the state of *N*. The set *N* contains an admin grant *g* for *b* that is not retracted in *N*, that is live in *N*, and that an agent in *A′* signs. This agent is in *A*, so the key of *g* is high, no record of *M* has this key, and *g* is not retracted in *N* ∪ *M*. Suppose that *g* is not live in *N* ∪ *M*. Then an admin revocation *v* for *b* counts and is later than *g*. It is not in *N*, because *g* is live in *N*, so it is in *M*. A root admin or *b* signs *v*, and both are admins in the state of *N*, so the key of *v* is high, which contradicts that *v* is in *M*. Hence *g* is live in *N* ∪ *M*, and *b* is in *F′*(*A′*) = *A′*.

*Attached roles.* An attachment or a detachment has an effect only if an admin signs it. The admins are the same for both sets of records, their keys are high, and *M* contains no record with a high key. The attachments and detachments with an effect are therefore the same, no retraction in *M* applies to them, and the attached roles are the same.

*Maintainers.* This part is needed if *t* is the maintainer or the member tier. An agent in the maintainer tier then has a high key. Let *b* be a maintainer in the state of *N* by a grant *g* of an attached role ρ. An admin signs *g*, so *g* is not retracted in *N* ∪ *M*. A revocation for *b* and ρ in *M* that is later than *g* would have to be signed by an admin or by *b*, and the keys of all of these are high. Hence *b* is a maintainer in the state of *N* ∪ *M*. For the other direction, let *b* be a maintainer in the state of *N* ∪ *M* by a grant *g*. An admin signs *g*, so *g* is in *N* and is not retracted there. A revocation in *N* that is later than *g* and that an admin or *b* signs would have the same effect in *N* ∪ *M*, because the admins are the same and a revocation cannot be retracted. Hence *b* is a maintainer in the state of *N*.

*Members.* This part is needed if *t* is the member tier. The argument is the same as for the maintainers, with grants that an admin or a maintainer signs and revocations that an admin, a maintainer, or the agent named signs. The admins and maintainers are the same for both sets of records, and the keys of the agents in the three tiers are high. □

The proof uses the rule that a revocation cannot be retracted. If it could, an agent who has given up a role could take it back by retracting the revocation, without a new grant.

*Limits.* The result relies on the rules for the definitions of a Space. A definition that keeps the Space live can be retracted only under its own key, and the agent of this key is a root admin. If a root definition under a key without approval defined a Space, or if a later definition by any agent kept it live, an agent without a role could remove a Space or bring it back. The result does not extend to aliases and presets as they are defined in Section S5.1. An alias is not accepted if a Space with the IRI of the alias has an admin who is not an admin of the Space, and any agent can publish a root definition for that IRI. The grants that name the Space by the alias then stop counting. The roles of an assigned preset follow the latest version under the key of the assigned version, so the signer of the preset, who need not hold a role in the Space, can change the roles that are attached through it. The result holds with aliases and presets if the aliases of the Space and the latest versions of its assigned presets are the same for *N* and for *N* ∪ *M*, by the argument given for the attached roles. We have derived the limit for aliases from the rules and have not tested it on the implementation.

### S5.4 Control of the root admins

The rules also give the root admins lasting control over their Space, which the paper does not state as a separate result. *As long as a Space is live, (a) every root admin remains an admin, and (b) every root admin can remove any agent who is not a root admin from all roles above the observer tier.*

*Proof.* Let *N* be a set of records in which the Space is live.

(a) The set *A* contains *F*(*A*), and *F*(*A*) contains *R* by definition. No rule removes an agent in *R*, because the revocations apply to grants only.

(b) Let *r* be a root admin and *b* an agent who is not a root admin. Let *G* be the set of the grants in *N* that name *b* and the Space, by its IRI or an alias, with the admin role or a role of the maintainer or member tier. *G* is finite. Let *M* contain one revocation for each role that occurs in *G*. Each of them is signed by *r*, names *b*, this role, and the IRI *s*, and states a creation time that is not earlier than that of any grant in *G*. The root definition is not retracted in *N* ∪ *M*, so *r* is an admin in the state of *N* ∪ *M* by part (a).

Every admin grant for *b* in *N* ∪ *M* is in *G*, because *M* contains no grant. The revocation of the admin role in *M* counts, because a root admin signs it, and it is later than each of these grants. No admin grant for *b* is live, so *b* is not in *F′*(*X*) for any set *X*, and *b* is not in *R*. Hence *b* is not an admin. Every grant of a role of the maintainer or member tier to *b* in *N* ∪ *M* is likewise in *G*. The revocation of this role in *M* is signed by an admin and is later than the grant, and a revocation that names the Space by its IRI also applies to grants that name it by an alias. Hence *b* is neither a maintainer nor a member. □

The removal of *b* from the admins can remove further agents, namely those whose admin grants only *b* had signed. The Discussion of the paper names two limits of this result, which concern the stated creation times and root admins who disagree. Two more apply. The observer tier is excluded, because every agent can declare itself an observer. The result also concerns the Space of one root definition, and which Space an IRI stands for is a separate question (Section 4.1).

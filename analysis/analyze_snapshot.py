#!/usr/bin/env python3
"""Analyses of Sections 6.1, 6.3 and 6.4 on one snapshot.

    python3 analysis/analyze_snapshot.py analysis/data/2026-12-15 [agent IRI ...]

Agent IRIs given after the folder are treated as one group, and the results state in how
many Spaces this group holds the admin role (used for the authors of the paper).

Reads only files of the snapshot folder, so it can be rerun offline:

    experiment/spaces-extraction.nt   records found in the network (export_experiment_input.sh)
    experiment/spaces-admin.nt        load numbers, keys and retractions of their nanopublications
    experiment/live-state.nt          the state the instance derived from them
    space_defs.csv                    label and type of each Space (fetch_snapshot.py)

Writes analysis-results.json (every number), analysis-report.md (the same, readable),
and the CSV files behind the tables and the figure.
"""
import collections
import csv
import json
import pathlib
import re
import statistics
import sys

NPA = "http://purl.org/nanopub/admin/"
GEN = "https://w3id.org/kpxl/gen/terms/"
RDF_TYPE = "http://www.w3.org/1999/02/22-rdf-syntax-ns#type"
SIGNED_BY = "http://purl.org/nanopub/x/signedBy"
INVALIDATES = "http://purl.org/nanopub/x/invalidates"
CREATED = "http://purl.org/dc/terms/created"
TIERS = ["AdminRole", "MaintainerRole", "MemberRole", "ObserverRole"]
RANK = {t: i for i, t in enumerate(TIERS)}  # 0 is the highest tier


def term(t):
    """An N-Triples term as a plain string: the IRI, or the lexical form of a literal."""
    if t.startswith("<"):
        return t[1:-1]
    if t.startswith('"'):
        return t[1:t.rindex('"')]
    return t


def load(path):
    """Subject -> predicate -> list of objects."""
    d = collections.defaultdict(lambda: collections.defaultdict(list))
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            s, p, o = line.rstrip(" .").rstrip().split(" ", 2)
            d[term(s)][term(p)].append(term(o))
    return d


def of_type(d, iri):
    return {s: po for s, po in d.items() if iri in po.get(RDF_TYPE, ())}


def one(po, p):
    v = po.get(p)
    return v[0] if v else None


def local(iri):
    return iri.rsplit("/", 1)[-1] if iri else iri


# A Space counts as a test Space when its IRI or its label contains one of these words.
TEST_WORDS = re.compile(r"(^|[^a-z])(test|tests|testing|demo|example|sandbox|dummy|tmp|temp|foo|bar|asdf|playground"
                        r"|try|trial|xyz|abc|delete|deleteme)([^a-z]|$)", re.I)


def pred_of(po):
    return one(po, NPA + "regularProperty") or one(po, NPA + "inverseProperty")


def dist(values):
    """Summary of a list of counts."""
    v = sorted(values)
    if not v:
        return {"n": 0}
    return {"n": len(v), "sum": sum(v), "min": v[0], "median": statistics.median(v),
            "mean": round(statistics.mean(v), 2), "max": v[-1]}


def main():
    folder = pathlib.Path(sys.argv[1])
    ex = load(folder / "experiment" / "spaces-extraction.nt")
    st = load(folder / "experiment" / "live-state.nt")
    adm = load(folder / "experiment" / "spaces-admin.nt")
    R = {}  # all results
    report = []

    def say(line=""):
        report.append(line)

    # ------------------------------------------------------------------ the records
    refs = of_type(ex, NPA + "SpaceRef")
    ref_iri = {r: one(po, NPA + "spaceIri") for r, po in refs.items()}
    ref_root = {r: one(po, NPA + "rootNanopub") for r, po in refs.items()}
    iris = set(ref_iri.values())
    defs = of_type(ex, NPA + "SpaceDefinition")
    key_of_np = {np: one(po, NPA + "hasValidSignatureForPublicKeyHash") for np, po in adm.items()}
    # A nanopublication is retracted or superseded when another one signed with the same key says so.
    invalidated = set()
    for np, po in adm.items():
        for target in po.get(INVALIDATES, ()):
            if key_of_np.get(target) is None or key_of_np.get(target) == key_of_np.get(np):
                invalidated.add(target)

    grants_ex = of_type(ex, GEN + "RoleInstantiation")
    grants_st = of_type(st, GEN + "RoleInstantiation")
    accounts = of_type(st, NPA + "AccountState")
    pending = of_type(st, NPA + "PendingAccountState")
    approved_keys = {one(po, NPA + "pubkey") for po in accounts.values()}
    agent_of_key = {one(po, NPA + "pubkey"): one(po, NPA + "agent") for po in accounts.values()}
    pending_keys = {one(po, NPA + "pubkey") for po in pending.values()}

    # A root definition counts only if its key is approved for an agent, who is then a root admin
    # together with the agents that the definition names. It stays in effect while one definition
    # for it is neither retracted nor superseded and is signed with its key or by a root admin.
    root_key, named_admins = {}, {}
    for po in defs.values():
        ref = one(po, NPA + "forSpaceRef")
        if ref in refs and one(po, NPA + "viaNanopub") == ref_root[ref]:
            root_key[ref] = one(po, NPA + "pubkeyHash")
            named_admins[ref] = set(po.get(NPA + "hasRootAdmin", []))
    refs_in_effect = set()
    for po in defs.values():
        ref, key = one(po, NPA + "forSpaceRef"), one(po, NPA + "pubkeyHash")
        if ref not in refs or one(po, NPA + "viaNanopub") in invalidated or root_key.get(ref) not in agent_of_key:
            continue
        if key == root_key[ref] or agent_of_key.get(key) in named_admins[ref] | {agent_of_key[root_key[ref]]}:
            refs_in_effect.add(ref)
    live = {ref_iri[r] for r in refs_in_effect}   # the Spaces (IRIs) in effect; iris also holds the withdrawn ones

    # Units (Section 6.1)
    R["units"] = {
        "nanopublications_with_space_records": len({one(po, NPA + "viaNanopub") for po in ex.values() if one(po, NPA + "viaNanopub")}),
        "nanopublications_in_spaces_repo": sum(1 for po in adm.values() if NPA + "hasLoadNumber" in po),
        "invalidations": sum(len(po.get(INVALIDATES, ())) for po in adm.values()),
        "space_refs": len(refs), "space_iris": len(iris),
        "space_refs_in_effect": len(refs_in_effect), "space_iris_in_effect": len(live),
        "space_iris_withdrawn": len(iris - live),
        "definition_records": len(defs),
        "grant_records_found": len(grants_ex),
        "grants_found": sum(len(po[NPA + "forAgent"]) for po in grants_ex.values()),
        "agents_in_found_grants": len({a for po in grants_ex.values() for a in po[NPA + "forAgent"]}),
        "approved_accounts": len(accounts), "approved_agents": len(set(agent_of_key.values())),
        "pending_accounts": len(pending),
        "state_triples": sum(len(o) for po in st.values() for o in po.values()),
    }

    # ------------------------------------------------------------------ the state
    holders = collections.defaultdict(lambda: collections.defaultdict(set))  # space -> tier -> agents
    recognized = set()            # (nanopub, agent, role predicate)
    recognized_rows = []          # (nanopub, space, agent, tier)
    for po in grants_st.values():
        tier = local(one(po, NPA + "hasRoleType"))
        np = one(po, NPA + "viaNanopub")
        # The Space is the one of the root definition that the row belongs to. A row can also name
        # an alias IRI of that Space, which is not a Space of its own.
        row_spaces = {ref_iri[r] for r in po.get(NPA + "forSpaceRef", []) if r in ref_iri} or set(po[NPA + "forSpace"])
        for space in sorted(row_spaces):
            for agent in po[NPA + "forAgent"]:
                holders[space][tier].add(agent)
                recognized.add((np, agent, pred_of(po)))
                recognized_rows.append((np, space, agent, tier))
    holders = {s: {t: by_tier.get(t, set()) for t in TIERS} for s, by_tier in holders.items()}
    no_holders = {t: set() for t in TIERS}
    best = {}  # (space, agent) -> highest tier
    for space, by_tier in holders.items():
        for tier, agents in by_tier.items():
            for a in agents:
                if (space, a) not in best or RANK[tier] < RANK[best[(space, a)]]:
                    best[(space, a)] = tier
    # The signer of a root definition is a root admin even if the definition does not name them.
    # Such a row of the state has no grant behind it.
    found = {(one(po, NPA + "viaNanopub"), a, pred_of(po)) for po in grants_ex.values() for a in po[NPA + "forAgent"]}
    found_np_agent = {(np, a) for np, a, _ in found}
    R["state"] = {
        "grant_records_recognized": len({one(po, NPA + "viaNanopub") for po in grants_st.values()}),
        "role_rows": len(grants_st),
        "grants_recognized": len(recognized & found),
        "grants_recognized_per_space": len({r for r in recognized_rows if (r[0], r[2]) in found_np_agent}),
        "admin_entries_of_root_definition_signers_without_a_grant": len(recognized - found),
        "role_entries": len({(s, a, t) for _, s, a, t in recognized_rows}),
        "agents_with_a_role": len({a for _, _, a, _ in recognized_rows}),
        "spaces_with_a_role_holder": len(holders),
        "spaces_with_an_admin": sum(1 for s in holders if holders[s]["AdminRole"]),
        "by_tier": {t: {"grants": sum(1 for r in recognized_rows if r[3] == t),
                        "agents": len({r[2] for r in recognized_rows if r[3] == t}),
                        "spaces": sum(1 for s in holders if holders[s][t])} for t in TIERS},
    }

    # ------------------------------------------------------------------ funnel (Section 6.3)
    alias_of = {}
    for po in of_type(st, NPA + "SpaceAliasLink").values():
        alias_of[one(po, NPA + "aliasSpace")] = one(po, NPA + "canonicalSpace")
    # Roles: which predicate stands for which role, and the tier of each role.
    role_tier, pred_roles = {}, collections.defaultdict(set)
    for po in of_type(ex, NPA + "RoleDeclaration").values():
        role = one(po, NPA + "role")
        role_tier[role] = local(one(po, NPA + "hasRoleType"))
        for p in po.get(GEN + "hasRegularProperty", []) + po.get(GEN + "hasInverseProperty", []):
            pred_roles[p].add(role)
    attached = collections.defaultdict(set)  # space -> roles
    for po in of_type(st, GEN + "RoleAssignment").values():
        attached[one(po, NPA + "forSpace")].add(one(po, GEN + "hasRole"))
    root_admins = collections.defaultdict(set)
    for po in defs.values():
        ref = one(po, NPA + "forSpaceRef")
        if ref in ref_iri and one(po, NPA + "viaNanopub") == ref_root[ref]:
            root_admins[ref_iri[ref]].update(po.get(NPA + "hasRootAdmin", []))
            if one(po, NPA + "pubkeyHash") in agent_of_key:   # the signer is a root admin as well
                root_admins[ref_iri[ref]].add(agent_of_key[one(po, NPA + "pubkeyHash")])
    # Table 3 counts a role that is attached under an alias for the Space itself.
    attached_in_effect = {(ref_iri[r], one(po, GEN + "hasRole")) for po in of_type(st, GEN + "RoleAssignment").values()
                          for r in po.get(NPA + "forSpaceRef", []) if r in refs_in_effect}
    R["attached_roles"] = {
        "attached_roles_in_spaces_in_effect": len(attached_in_effect),
        "distinct_roles": len({r for _, r in attached_in_effect}),
        "spaces_with_one": len({sp for sp, _ in attached_in_effect}),
    }
    revocations = of_type(ex, NPA + "RoleRevocation")
    revoked = {(one(po, NPA + "forSpace"), a) for po in revocations.values() for a in po.get(NPA + "forAgent", [])}

    def reason(po, agent):
        np = one(po, NPA + "viaNanopub")
        space = one(po, NPA + "forSpace")
        space = alias_of.get(space, space)
        key = one(po, NPA + "pubkeyHash")
        signer = one(po, SIGNED_BY) or agent_of_key.get(key)
        pred = pred_of(po)
        if np in invalidated:
            return "1 retracted or superseded by its signer"
        if space not in iris:
            return "2 names an IRI for which no Space is defined"
        if not holders.get(space, no_holders)["AdminRole"]:
            return "3 Space has no recognized admin"
        if pred == GEN + "hasAdmin":
            tier = "AdminRole"
        else:
            tiers = {role_tier[r] for r in pred_roles.get(pred, ()) if r in attached[space]}
            if not tiers:
                return "4 role is not attached to the Space"
            tier = min(tiers, key=RANK.get)
        if key not in approved_keys:
            if tier == "ObserverRole" and signer == agent and key in pending_keys:
                return "9 other"
            return "5 key of the signer is not approved"
        signer = agent_of_key.get(key, signer)
        if agent in holders[space][tier]:
            return "6 agent already holds the role through another record"
        signer_tier = best.get((space, signer))
        if signer in root_admins.get(space, ()) and signer_tier is None:
            signer_tier = "AdminRole"
        needed = {"AdminRole": 0, "MaintainerRole": 0, "MemberRole": 1, "ObserverRole": 2}[tier]
        if tier == "ObserverRole" and signer == agent:
            return "9 other"
        if signer_tier is None:
            return "7 signer holds no role in the Space"
        if RANK[signer_tier] > needed:
            return "8 signer holds a role that is too low"
        if (space, agent) in revoked:
            return "9 revoked"
        return "9 other"

    funnel = collections.Counter()
    funnel_tier = collections.Counter()
    unrecognized_rows = []
    for g, po in grants_ex.items():
        for agent in po[NPA + "forAgent"]:
            np = one(po, NPA + "viaNanopub")
            if (np, agent, pred_of(po)) in recognized:
                funnel["0 recognized"] += 1
            else:
                why = reason(po, agent)
                funnel[why] += 1
                unrecognized_rows.append((why, np, one(po, NPA + "forSpace"), agent, pred_of(po), one(po, SIGNED_BY) or ""))
    R["funnel"] = {k[2:]: v for k, v in sorted(funnel.items())}
    R["funnel"]["total"] = sum(funnel.values())
    with open(folder / "funnel-unrecognized.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["reason", "nanopub", "space", "agent", "predicate", "signer"])
        w.writerows(sorted(unrecognized_rows))

    # ------------------------------------------------------------------ who signs the recognized grants
    signer_of_np = {}
    for po in grants_ex.values():
        key = one(po, NPA + "pubkeyHash")
        signer_of_np[one(po, NPA + "viaNanopub")] = (agent_of_key.get(key) or one(po, SIGNED_BY), key)
    signed = collections.defaultdict(collections.Counter)
    for np, space, agent, tier in sorted(set(recognized_rows)):
        if (np, agent) not in found_np_agent:
            continue                         # a root admin by signing the root definition, not by a grant
        signer, key = signer_of_np.get(np, (None, None))
        s_tier = best.get((space, signer))
        is_root = signer in root_admins.get(space, ()) or any(
            signer in root_admins.get(a, ()) for a, c in alias_of.items() if c == space)
        if signer == agent and tier == "ObserverRole":
            who = "the agent named"          # needs no role of the signer
        elif is_root:
            who = "a root admin"
        elif s_tier == "AdminRole":
            who = "another admin"
        elif s_tier == "MaintainerRole":
            who = "a maintainer"
        elif s_tier == "MemberRole":
            who = "a member"
        else:
            who = "other"
        signed[tier][who] += 1
    R["signers_of_recognized_grants"] = {t: dict(signed[t]) for t in TIERS}
    R["signers_of_recognized_grants"]["all"] = dict(sum((signed[t] for t in TIERS), collections.Counter()))

    # ------------------------------------------------------------------ definitions and rival refs
    refs_of_iri = collections.defaultdict(list)
    for r, iri in ref_iri.items():
        refs_of_iri[iri].append(r)
    signer_of_root = {}
    for po in defs.values():
        signer_of_root[one(po, NPA + "viaNanopub")] = one(po, NPA + "pubkeyHash")
    multi = {iri: rs for iri, rs in refs_of_iri.items() if len(rs) > 1}
    same_key = sum(1 for rs in multi.values() if len({signer_of_root.get(ref_root[r]) for r in rs}) == 1)
    root_nps = set(ref_root.values())
    non_root = [po for po in defs.values() if one(po, NPA + "viaNanopub") not in root_nps]
    governed_refs = collections.defaultdict(set)   # iri -> refs with a recognized role holder
    for po in grants_st.values():
        for ref in po.get(NPA + "forSpaceRef", []):
            if ref in ref_iri:
                governed_refs[ref_iri[ref]].add(ref)
    live_refs = collections.defaultdict(set)
    for r in refs:
        if ref_root[r] not in invalidated:
            live_refs[ref_iri[r]].add(r)
    R["definitions"] = {
        "definition_records": len(defs),
        "root_definitions": len(defs) - len(non_root),
        "later_definitions_for_an_existing_ref": len(non_root),
        "of_these_signed_with_the_key_of_the_root_definition": sum(
            1 for po in non_root if one(po, NPA + "pubkeyHash") == signer_of_root.get(ref_root.get(one(po, NPA + "forSpaceRef")))),
        "refs": len(refs), "iris": len(iris),
        "refs_in_effect": len(refs_in_effect), "iris_in_effect": len(live),
        "iris_with_more_than_one_ref_in_effect": sum(1 for v in collections.Counter(ref_iri[r] for r in refs_in_effect).values() if v > 1),
        "withdrawn_iris_with_a_role_holder": len((iris - live) & set(holders)),
        "iris_with_more_than_one_ref": len(multi),
        "of_these_all_refs_signed_with_one_key": same_key,
        "of_these_signed_with_different_keys": len(multi) - same_key,
        "refs_whose_root_definition_is_retracted": sum(1 for r in refs if ref_root[r] in invalidated),
        "iris_with_more_than_one_ref_not_retracted": sum(1 for rs in live_refs.values() if len(rs) > 1),
        "iris_with_more_than_one_ref_holding_roles": sum(1 for rs in governed_refs.values() if len(rs) > 1),
        "max_refs_for_one_iri": max(len(rs) for rs in refs_of_iri.values()),
    }
    R["revocations"] = {
        "role_revocations": len(revocations),
        "role_detachments": len(of_type(ex, NPA + "RoleDetachment")),
        "retractions_and_supersessions": R["units"]["invalidations"],
        "space_record_nanopublications_retracted_or_superseded": len(
            invalidated & {one(po, NPA + "viaNanopub") for po in ex.values()}),
    }
    pend_agents = {one(po, NPA + "agent") for po in pending.values()}
    R["pending_accounts"] = {
        "accounts": len(pending), "agents": len(pend_agents),
        "agents_who_also_have_an_approved_account": len(pend_agents & set(agent_of_key.values())),
        "agents_holding_a_role": len(pend_agents & {a for _, _, a, _ in recognized_rows}),
        "role_rows_resting_on_a_pending_account": sum(1 for po in grants_st.values() if NPA + "trustStatus" in po),
    }

    # ------------------------------------------------------------------ distribution (Section 6.4)
    types = collections.defaultdict(set)
    labels = {}
    first_created = {}
    with open(folder / "space_defs.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["type"]:
                types[row["space"]].add(local(row["type"]))
            if row["label"]:
                labels.setdefault(row["space"], row["label"])
            if row["created"] and (row["space"] not in first_created or row["created"] < first_created[row["space"]]):
                first_created[row["space"]] = row["created"]
    typology = ["Alliance", "Consortium", "Organization", "Taskforce", "Division", "Taskunit", "Group",
                "Project", "Program", "Initiative", "Outlet", "Campaign", "Community", "Event"]
    by_type = collections.Counter()
    for iri in live:
        ts = [t for t in types.get(iri, ()) if t in typology]
        by_type[ts[0] if len(ts) == 1 else ("(several)" if ts else "(none of the typology)")] += 1
    R["spaces_by_type"] = dict(by_type.most_common())
    R["all_types_seen"] = dict(collections.Counter(t for iri in live for t in types.get(iri, ())).most_common())

    # Sub-space links between Space IRIs. The state also holds them between Space refs, where an
    # IRI with several refs appears several times.
    declared = {(one(po, NPA + "childSpace"), one(po, NPA + "parentSpace")) for po in of_type(st, NPA + "SubSpaceLink").values()}
    derived = {(one(po, NPA + "childSpace"), one(po, NPA + "parentSpace")) for po in of_type(st, NPA + "DerivedSubSpaceLink").values()}
    parent = collections.defaultdict(set)
    children = collections.defaultdict(set)
    for c, p_ in declared | derived:
        if c in live and p_ in live:
            parent[c].add(p_)
            children[p_].add(c)

    def depth(s, seen=()):
        ps = [p for p in parent.get(s, ()) if p not in seen]
        return 0 if not ps else 1 + max(depth(p, seen + (s,)) for p in ps)

    in_tree = set(parent) | set(children)
    roots = [s for s in children if s not in parent]

    def size(s, seen=None):
        seen = seen if seen is not None else set()
        seen.add(s)
        for c in children.get(s, ()):
            if c not in seen:
                size(c, seen)
        return seen

    tree_sizes = sorted((len(size(r)) for r in roots), reverse=True)
    depths = collections.Counter(depth(s) for s in live)
    R["sub_spaces"] = {
        "links": sum(len(v) for v in parent.values()),
        "links_declared": sum(1 for c, p_ in declared if c in live and p_ in live),
        "links_derived_from_iris_only": sum(1 for c, p_ in derived - declared if c in live and p_ in live),
        "links_with_a_withdrawn_space": sum(1 for c, p_ in declared | derived if c not in live or p_ not in live),
        "spaces_in_a_tree": len(in_tree & live), "spaces_outside_any_tree": len(live - in_tree),
        "withdrawn_spaces_in_a_tree": len(in_tree - live),
        "trees": len(roots), "largest_trees": tree_sizes[:5], "tree_sizes": dist(tree_sizes),
        "spaces_by_depth": {str(k): v for k, v in sorted(depths.items())},
        "max_direct_sub_spaces": max((len(v) for v in children.values()), default=0),
        "spaces_with_more_than_one_parent": sum(1 for v in parent.values() if len(v) > 1),
    }
    maintained = collections.defaultdict(set)
    for po in of_type(st, NPA + "MaintainedResourceLink").values():
        maintained[one(po, NPA + "maintainerSpace")].add(one(po, NPA + "resourceIri"))
    R["maintained_resources"] = {"resources": len({r for v in maintained.values() for r in v}),
                                 "spaces_with_one": len(maintained), "per_space": dist([len(v) for v in maintained.values()])}

    admins_of = {s: holders[s]["AdminRole"] for s in holders if holders[s]["AdminRole"]}
    spaces_of_admin = collections.Counter(a for ags in admins_of.values() for a in ags)
    top = spaces_of_admin.most_common(5)
    top5 = {a for a, _ in top}
    R["concentration"] = {
        "admins": len(spaces_of_admin), "spaces_with_an_admin": len(admins_of),
        "admins_per_space": dist([len(v) for v in admins_of.values()]),
        "spaces_with_one_admin": sum(1 for v in admins_of.values() if len(v) == 1),
        "spaces_per_admin": dist(list(spaces_of_admin.values())),
        "admins_of_one_space": sum(1 for v in spaces_of_admin.values() if v == 1),
        "spaces_of_the_five_most_active_admins": [n for _, n in top],
        "spaces_with_one_of_the_five_as_admin": sum(1 for v in admins_of.values() if v & top5),
        "spaces_with_only_the_five_as_admins": sum(1 for v in admins_of.values() if v <= top5),
        "spaces_with_the_most_active_admin": top[0][1] if top else 0,
        "spaces_with_only_the_most_active_admin": sum(1 for v in admins_of.values() if v == {top[0][0]}) if top else 0,
    }
    group = set(sys.argv[2:])
    if group:
        R["concentration"]["given_group"] = {
            "agents": len(group),
            "rank_among_admins_by_spaces": sorted(
                1 + sum(1 for v in spaces_of_admin.values() if v > spaces_of_admin.get(a, 0)) for a in group),
            "spaces_with_one_of_them_as_admin": sum(1 for v in admins_of.values() if v & group),
            "spaces_with_only_them_as_admins": sum(1 for v in admins_of.values() if v <= group),
            "spaces_with_an_admin_outside_the_group": sum(1 for v in admins_of.values() if v - group),
            "spaces_with_no_admin_from_the_group": sum(1 for v in admins_of.values() if not v & group),
            "admins_outside_the_group": len(set(spaces_of_admin) - group),
            "spaces_where_they_hold_any_role": sum(1 for s in holders if set().union(*holders[s].values()) & group),
            "spaces_with_a_role_holder_outside_the_group": sum(1 for s in holders if set().union(*holders[s].values()) - group),
            "root_definitions_not_retracted_signed_by_them": sum(
                1 for r in refs if ref_root[r] not in invalidated and agent_of_key.get(signer_of_root.get(ref_root[r])) in group),
            "agents_with_a_role_outside_the_group": len({a for _, _, a, _ in recognized_rows} - group),
        }
    founders = collections.Counter()
    for r in refs:
        if ref_root[r] not in invalidated:
            founders[signer_of_root.get(ref_root[r])] += 1
    R["concentration"]["keys_that_signed_a_root_definition_not_retracted"] = len(founders)
    R["concentration"]["root_definitions_of_the_five_most_active_keys"] = [n for _, n in founders.most_common(5)]
    R["concentration"]["root_definitions_not_retracted"] = sum(founders.values())
    agents_of = {s: set().union(*holders[s].values()) for s in holders}
    spaces_of_agent = collections.Counter(a for ags in agents_of.values() for a in ags)
    R["agents_per_space"] = {"all_tiers": dist([len(v) for v in agents_of.values()])}
    for t in TIERS:
        R["agents_per_space"][t] = dist([len(holders[s][t]) for s in holders if holders[s][t]])
    R["spaces_per_agent"] = {"agents": len(spaces_of_agent), "dist": dist(list(spaces_of_agent.values())),
                             "agents_in_more_than_one_space": sum(1 for v in spaces_of_agent.values() if v > 1)}
    largest = sorted(((len(v), s) for s, v in agents_of.items()), reverse=True)[:10]
    R["largest_spaces"] = [{"agents": n, "space": s, "label": labels.get(s, "")} for n, s in largest]

    # ------------------------------------------------------------------ test Spaces
    test = {s for s in live if TEST_WORDS.search(s.split("//", 1)[-1]) or TEST_WORDS.search(labels.get(s, ""))}
    # A Space below a test Space is a test Space too.
    grew = True
    while grew:
        more = {c for c in live - test if parent.get(c, set()) & test}
        grew = bool(more)
        test |= more
    real = live - test
    R["test_spaces"] = {
        "test_spaces": len(test), "other_spaces": len(real),
        "with_a_role_holder": {"test": len(test & set(holders)), "other": len(real & set(holders))},
        "role_entries": {"test": len({(s, a, t) for _, s, a, t in recognized_rows if s in test}),
                         "other": len({(s, a, t) for _, s, a, t in recognized_rows if s in real})},
        "agents_with_a_role": {"test": len({a for _, s, a, _ in recognized_rows if s in test}),
                               "other": len({a for _, s, a, _ in recognized_rows if s in real}),
                               "only_in_test_spaces": len({a for _, s, a, _ in recognized_rows if s in test}
                                                          - {a for _, s, a, _ in recognized_rows if s in real})},
        "grants_found": {"test": sum(len(po[NPA + "forAgent"]) for po in grants_ex.values() if one(po, NPA + "forSpace") in test),
                         "other": sum(len(po[NPA + "forAgent"]) for po in grants_ex.values() if one(po, NPA + "forSpace") in real)},
        "unrecognized_grants_in_test_spaces": dict(collections.Counter(r[0][2:] for r in unrecognized_rows if r[2] in test)),
        "admins_per_space_without_test": dist([len(v) for s, v in admins_of.items() if s in real]),
        "agents_per_space_without_test": dist([len(v) for s, v in agents_of.items() if s in real]),
        "spaces_with_the_most_active_admin_without_test": sum(1 for s, v in admins_of.items() if s in real and top[0][0] in v),
        "spaces_with_an_admin_without_test": sum(1 for s in admins_of if s in real),
        "spaces_with_only_the_five_as_admins_without_test": sum(1 for s, v in admins_of.items() if s in real and v <= top5),
    }
    with open(folder / "spaces.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["space", "label", "types", "in_effect", "test", "refs", "first_defined", "admins", "maintainers", "members",
                    "observers", "parent", "sub_spaces", "maintained_resources"])
        for s in sorted(iris):
            h = holders.get(s, no_holders)
            w.writerow([s, labels.get(s, ""), " ".join(sorted(types.get(s, ()))), int(s in live), int(s in test), len(refs_of_iri[s]),
                        (first_created.get(s) or "")[:10]] + [len(h[t]) for t in TIERS]
                       + [" ".join(parent.get(s, ())), len(children.get(s, ())), len(maintained.get(s, ()))])

    # ------------------------------------------------------------------ growth
    months = collections.defaultdict(collections.Counter)
    first_def = {}
    for po in defs.values():
        ref = one(po, NPA + "forSpaceRef")
        iri, c = ref_iri.get(ref), one(po, CREATED)
        if iri and c and (iri not in first_def or c < first_def[iri]):
            first_def[iri] = c
    for iri, c in first_def.items():
        if iri in live:
            months[c[:7]]["spaces"] += 1
    created_of_np = {one(po, NPA + "viaNanopub"): one(po, CREATED) for po in grants_ex.values()}
    first_role, first_entry = {}, {}
    for np, space, agent, tier in recognized_rows:
        c = created_of_np.get(np)
        if c:
            if (space, agent, tier) not in first_entry or c < first_entry[(space, agent, tier)]:
                first_entry[(space, agent, tier)] = c
            if agent not in first_role or c < first_role[agent]:
                first_role[agent] = c
    for c in first_entry.values():
        months[c[:7]]["grants"] += 1
    for a, c in first_role.items():
        months[c[:7]]["agents"] += 1
    with open(folder / "growth.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["month", "new_spaces", "new_role_entries", "new_agents", "spaces", "role_entries", "agents"])
        tot = collections.Counter()
        for m in sorted(months):
            tot.update(months[m])
            w.writerow([m, months[m]["spaces"], months[m]["grants"], months[m]["agents"], tot["spaces"], tot["grants"], tot["agents"]])
    R["growth"] = {"first_month": min(months), "last_month": max(months),
                   "by_year": {y: {k: sum(months[m][k] for m in months if m.startswith(y)) for k in ("spaces", "grants", "agents")}
                               for y in sorted({m[:4] for m in months})}}

    (folder / "analysis-results.json").write_text(json.dumps(R, indent=1) + "\n", encoding="utf-8")

    def block(title, d, indent=0):
        say(("#" * (2 + indent)) + " " + title)
        say()
        for k, v in d.items():
            say(f"- {k.replace('_', ' ')}: {json.dumps(v) if isinstance(v, (dict, list)) else v}")
        say()
    for k in R:
        block(k.replace("_", " "), R[k] if isinstance(R[k], dict) else {"values": R[k]})
    (folder / "analysis-report.md").write_text("# Snapshot analysis\n\n" + "\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))


if __name__ == "__main__":
    main()

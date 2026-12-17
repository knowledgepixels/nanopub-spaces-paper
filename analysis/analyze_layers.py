#!/usr/bin/env python3
"""Analyses of Section 6.2 on one snapshot: the records of each layer, and their reuse.

    python3 analysis/analyze_layers.py analysis/data/2026-12-15

Reads layers/*.csv (fetch_layers.py), experiment/*.nt (export_experiment_input.sh) and
spaces.csv (analyze_snapshot.py). Writes layers-results.json and layers-report.md.
"""
import collections
import csv
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from analyze_snapshot import GEN, NPA, TIERS, dist, load, local, of_type, one  # noqa: E402

CODE = re.compile(r"RA[A-Za-z0-9_-]{43}")


def code(iri):
    """The artifact code of the nanopublication that an IRI belongs to."""
    m = CODE.search(iri or "")
    return m.group(0) if m else iri


def rows(folder, name):
    with open(folder / "layers" / f"{name}.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    folder = pathlib.Path(sys.argv[1])
    st = load(folder / "experiment" / "live-state.nt")
    ex = load(folder / "experiment" / "spaces-extraction.nt")
    spaces = {r["space"]: r for r in csv.DictReader(open(folder / "spaces.csv", encoding="utf-8"))}
    iris = {s for s, r in spaces.items() if r["in_effect"] == "1"}   # Spaces with a definition in effect
    R = {}

    # A nanopublication is retracted or superseded when another one with the same key says so.
    dead = {r["target"] for r in rows(folder, "invalidations") if r["key"] == r["target_key"]}
    superseded_by = collections.defaultdict(set)
    for r in rows(folder, "invalidations"):
        if r["key"] == r["target_key"]:
            superseded_by[r["target"]].add(r["np"])
    live = lambda rs: [r for r in rs if r["np"] not in dead]  # noqa: E731

    # Who may act for a Space: its admins and maintainers, by key.
    agent_of_key = {one(po, NPA + "pubkey"): one(po, NPA + "agent") for po in of_type(st, NPA + "AccountState").values()}
    tier = collections.defaultdict(set)
    for po in of_type(st, GEN + "RoleInstantiation").values():
        for s in po[NPA + "forSpace"]:
            for a in po[NPA + "forAgent"]:
                tier[(s, a)].add(local(one(po, NPA + "hasRoleType")))
    maintainer_space = collections.defaultdict(set)
    for po in of_type(st, NPA + "MaintainedResourceLink").values():
        maintainer_space[one(po, NPA + "resourceIri")].add(one(po, NPA + "maintainerSpace"))

    def may_curate(key, space):
        return bool(tier.get((space, agent_of_key.get(key)), set()) & {"AdminRole", "MaintainerRole"})

    def is_member(key, space):
        return bool(tier.get((space, agent_of_key.get(key))))

    # ------------------------------------------------------------------ views
    views = rows(folder, "views")
    views_live = live(views)
    view_np = {r["view"]: r["np"] for r in views}
    identity = {}  # view node -> the IRI that stays the same across versions
    for r in views:
        identity[r["view"]] = r["version_of"] or r["view"]
    vtypes = collections.defaultdict(set)
    for r in rows(folder, "view_types"):
        vtypes[r["view"]].add(local(r["type"]))
    live_views = {r["view"] for r in views_live}
    type_count = collections.Counter()
    for v in live_views:
        ts = vtypes.get(v) or {"(none stated)"}
        for t in ts:
            type_count[t] += 1
    actions = [r for r in rows(folder, "view_actions") if r["np"] not in dead]
    views_with_action = {r["view"] for r in actions}
    action_ids = {(r["view"], r["action"]) for r in actions}
    action_tpl = {(r["view"], r["action"]): r["template"] for r in actions if r["template"]}
    R["views"] = {
        "view_nanopublications": len({r["np"] for r in views}),
        "not_retracted_or_superseded": len({r["np"] for r in views_live}),
        "distinct_views_counting_versions_once": len({identity[v] for v in live_views}),
        "keys_that_signed_one": len({r["key"] for r in views_live}),
        "by_type": dict(type_count.most_common()),
        "with_a_query": len({r["view"] for r in views_live if r["query"]}),
        "distinct_queries_used": len({code(r["query"]) for r in views_live if r["query"]}),
        "with_at_least_one_action": len(views_with_action & live_views),
        "actions": len(action_ids), "actions_that_open_a_template": len(action_tpl),
        "distinct_templates_opened_by_actions": len({code(t) for t in action_tpl.values()}),
    }

    # ------------------------------------------------------------------ view displays
    displays = rows(folder, "displays")
    d_live = live(displays)

    def target_kind(res):
        if res in iris:
            return "a Space"
        if res in maintainer_space:
            return "a maintained resource"
        if "orcid.org" in res:
            return "an agent"
        return "something else"

    kinds = collections.Counter(target_kind(r["resource"]) for r in d_live)
    recognized = []
    for r in d_live:
        res = r["resource"]
        owners = {res} if res in iris else maintainer_space.get(res, set())
        if any(may_curate(r["key"], s) for s in owners):
            recognized.append(r)
    # The newest recognized display of a view on a page decides whether it is shown.
    newest = {}
    for r in sorted(recognized, key=lambda r: r["created"]):
        newest[(r["resource"], identity.get(r["view"], r["view"]))] = r
    shown = [r for r in newest.values() if not r["type"].endswith("DeactivatedViewDisplay")]
    spaces_with_display = {r["resource"] for r in shown if r["resource"] in iris}
    resources_with_display = {r["resource"] for r in shown if r["resource"] not in iris}
    R["view_displays"] = {
        "display_nanopublications": len({r["np"] for r in displays}),
        "not_retracted_or_superseded": len({r["np"] for r in d_live}),
        "for": dict(kinds),
        "signed_by_an_admin_or_maintainer_of_the_space": len(recognized),
        "for_a_space_or_maintained_resource_but_signed_by_somebody_else": sum(
            1 for r in d_live if target_kind(r["resource"]) in ("a Space", "a maintained resource")) - len(recognized),
        "views_shown_on_pages_after_latest_wins": len(shown),
        "spaces_with_a_view_of_their_own": len(spaces_with_display),
        "maintained_resources_with_a_view_of_their_own": len(resources_with_display),
        "views_per_space": dist(list(collections.Counter(r["resource"] for r in shown if r["resource"] in iris).values())),
    }

    # ------------------------------------------------------------------ presets
    preset_spaces = collections.defaultdict(set)
    for po in of_type(st, NPA + "PresetAssignment").values():
        if one(po, NPA + "isActivated") == "true":
            preset_spaces[one(po, NPA + "forResource")].add(one(po, NPA + "ofPreset"))
    preset_use = collections.Counter(p for ps in preset_spaces.values() for p in ps)
    R["presets"] = {
        "preset_declarations": len(of_type(ex, NPA + "PresetDeclaration")),
        "assignments_found": len(of_type(ex, NPA + "PresetAssignment")),
        "assignments_in_effect": sum(len(v) for v in preset_spaces.values()),
        "spaces_or_resources_with_a_preset": len(preset_spaces),
        "spaces_with_a_preset": len(set(preset_spaces) & iris),
        "presets_in_use": len(preset_use),
        "presets_used_by_more_than_one_space": sum(1 for v in preset_use.values() if v > 1),
        "use_of_the_most_used_presets": [n for _, n in preset_use.most_common(5)],
    }

    # ------------------------------------------------------------------ queries and templates
    queries = rows(folder, "queries")
    templates = rows(folder, "templates")
    use = {code(r["template"]): (int(r["nanopubs"]), int(r["keys"])) for r in rows(folder, "template_use")}
    totals = rows(folder, "totals")[0]
    t_live = live(templates)
    R["queries"] = {"query_nanopublications": len({r["np"] for r in queries}),
                    "not_retracted_or_superseded": len({r["np"] for r in live(queries)}),
                    "keys_that_signed_one": len({r["key"] for r in live(queries)})}
    used_by_views = collections.defaultdict(set)
    for r in views_live:
        if r["query"]:
            used_by_views[code(r["query"])].add(identity[r["view"]])
    R["queries"]["used_by_a_view"] = len(used_by_views)
    R["queries"]["used_by_more_than_one_view"] = sum(1 for v in used_by_views.values() if len(v) > 1)
    R["templates"] = {
        "template_nanopublications": len({r["np"] for r in templates}),
        "not_retracted_or_superseded": len({r["np"] for r in t_live}),
        "keys_that_signed_one": len({r["key"] for r in t_live}),
        "templates_named_by_at_least_one_nanopublication": len(use),
        "nanopublications_created_from_a_template": sum(n for n, _ in use.values()),
        "nanopublications_in_the_network": int(totals["nanopubs"]),
        "keys_in_the_network": int(totals["keys"]),
        "templates_used_by_more_than_one_key": sum(1 for _, k in use.values() if k > 1),
        "templates_used_by_more_than_five_keys": sum(1 for _, k in use.values() if k > 5),
    }
    # The loop: content created from the templates that view actions open.
    opened = {code(t) for t in action_tpl.values()}
    # Later and earlier versions of a template count as the same template.
    chain = collections.defaultdict(set)
    for r in templates:
        chain[r["version_of"] or code(r["np"])].add(code(r["np"]))
    family = {}
    for key, members in chain.items():
        for m in members:
            family[m] = members
    # Also link versions through supersession.
    np_code = {r["np"]: code(r["np"]) for r in templates}
    for target, by in superseded_by.items():
        if target in np_code:
            for b in by:
                if b in np_code:
                    merged = family.get(np_code[target], {np_code[target]}) | family.get(np_code[b], {np_code[b]})
                    for m in merged:
                        family[m] = merged
    opened_families = set().union(*(family.get(t, {t}) for t in opened)) if opened else set()
    R["loop"] = {
        "views_not_retracted": len(live_views), "of_these_with_an_action": len(views_with_action & live_views),
        "actions": len(action_ids), "actions_that_open_a_template": len(action_tpl),
        "templates_opened_by_actions": len(opened),
        "nanopublications_created_from_exactly_these_template_versions": sum(use.get(t, (0, 0))[0] for t in opened),
        "nanopublications_created_from_any_version_of_these_templates": sum(use.get(t, (0, 0))[0] for t in opened_families),
    }

    # ------------------------------------------------------------------ governed definitions (R4)
    def governed(recs, node):
        g = [r for r in live(recs) if r["governed_by"]]
        by_identity = collections.defaultdict(list)
        for r in [r for r in recs if r["governed_by"]]:
            by_identity[r["version_of"] or r[node]].append(r)
        # A version counts when its signer holds a role in the governing Space.
        ok = [r for r in g if is_member(r["key"], r["governed_by"])]
        listed = [r for r in g if r["governed_by"] in maintainer_space.get(r["version_of"], set())]
        return {
            "versions_not_retracted": len(g),
            "definitions": len({r["version_of"] or r[node] for r in g}),
            "governing_spaces": len({r["governed_by"] for r in g}),
            "versions_signed_by_a_role_holder_of_the_governing_space": len(ok),
            "versions_whose_identity_the_governing_space_lists_as_maintained": len(listed),
            "versions_per_definition": dist([len(v) for v in by_identity.values()]),
            "definitions_with_more_than_one_version": sum(1 for v in by_identity.values() if len(v) > 1),
            "keys_per_definition": dist([len({r["key"] for r in v}) for v in by_identity.values()]),
            "definitions_signed_by_more_than_one_key": sum(1 for v in by_identity.values() if len({r["key"] for r in v}) > 1),
        }
    R["governed_definitions"] = {"views": governed(views, "view"), "templates": governed(templates, "template"),
                                 "queries": governed(queries, "query")}
    gov_spaces = {r["governed_by"] for recs in (views, templates, queries) for r in live(recs) if r["governed_by"]}
    R["governed_definitions"]["governing_spaces_in_all"] = len(gov_spaces)
    R["governed_definitions"]["of_these_defined_spaces"] = len(gov_spaces & iris)

    # ------------------------------------------------------------------ reuse (R5)
    # The page of a maintained resource belongs to every Space that maintains the resource.
    pages = collections.defaultdict(set)
    for r in shown:
        owners = {r["resource"]} if r["resource"] in iris else maintainer_space.get(r["resource"], {r["resource"]})
        pages[identity.get(r["view"], r["view"])].add(frozenset(owners))
    shown_in = {v: set().union(*p) for v, p in pages.items()}
    # A view is shown in more than one Space if no single Space has all the pages that show it.
    in_several_spaces = sum(1 for p in pages.values() if len(p) > 1 and not frozenset.intersection(*p))
    view_signer = {identity[r["view"]]: r["key"] for r in views}
    foreign = sum(1 for v, owners in shown_in.items()
                  if any(not is_member(view_signer.get(v, ""), s) for s in owners))
    R["reuse"] = {
        "views_shown_through_displays": len(shown_in),
        "of_these_shown_in_more_than_one_space": in_several_spaces,
        "of_these_shown_in_a_space_where_their_author_holds_no_role": foreign,
        "max_spaces_showing_one_view": max((len(v) for v in shown_in.values()), default=0),
        "queries_used_by_more_than_one_view": R["queries"]["used_by_more_than_one_view"],
        "templates_used_by_more_than_one_key": R["templates"]["templates_used_by_more_than_one_key"],
        "spaces_with_a_preset": R["presets"]["spaces_with_a_preset"],
        "presets_used_by_more_than_one_space": R["presets"]["presets_used_by_more_than_one_space"],
    }

    # ------------------------------------------------------------------ layers per Space (R1)
    has = collections.defaultdict(set)
    for s, r in spaces.items():
        if r["parent"] or int(r["sub_spaces"]) or int(r["maintained_resources"]):
            has[s].add("structure beyond the definition")
        if sum(int(r[k]) for k in ("admins", "maintainers", "members", "observers")):
            has[s].add("membership")
    attached = {one(po, NPA + "forSpace") for po in of_type(st, GEN + "RoleAssignment").values()}
    for s in iris:
        if s in spaces_with_display or s in preset_spaces or any(
                s in maintainer_space.get(r, ()) for r in resources_with_display):
            has[s].add("presentation")
    governs = collections.defaultdict(set)
    for name, recs in (("view", views), ("template", templates), ("query", queries)):
        for r in live(recs):
            if r["governed_by"] in iris:
                governs[r["governed_by"]].add(name)
    for s in governs:
        has[s].add("definitions it governs")
    three = ("structure beyond the definition", "membership", "presentation")
    R["three_layers"] = {str(k): v for k, v in sorted(collections.Counter(
        sum(1 for x in three if x in has[s]) for s in iris).items())}
    combos = collections.Counter(len(has[s]) for s in iris)
    R["layers_per_space"] = {
        "spaces": len(iris),
        "by_number_of_structure_membership_presentation": R.pop("three_layers"),
        "with_structure_beyond_the_definition": sum(1 for s in iris if "structure beyond the definition" in has[s]),
        "with_membership": sum(1 for s in iris if "membership" in has[s]),
        "with_attached_roles": len(attached & iris),
        "with_presentation": sum(1 for s in iris if "presentation" in has[s]),
        "with_views_of_their_own": len(spaces_with_display),
        "with_a_preset": len(set(preset_spaces) & iris),
        "governing_a_view_template_or_query": len(governs),
        "by_number_of_these_four": {str(k): v for k, v in sorted(combos.items())},
        "without_test_spaces": {
            "spaces": sum(1 for s in iris if spaces[s]["test"] == "0"),
            "with_membership": sum(1 for s in iris if spaces[s]["test"] == "0" and "membership" in has[s]),
            "with_presentation": sum(1 for s in iris if spaces[s]["test"] == "0" and "presentation" in has[s]),
            "by_number_of_these_four": {str(k): v for k, v in sorted(collections.Counter(
                len(has[s]) for s in iris if spaces[s]["test"] == "0").items())},
        },
    }

    (folder / "layers-results.json").write_text(json.dumps(R, indent=1) + "\n", encoding="utf-8")
    out = ["# Layer analysis", ""]
    for k, d in R.items():
        out += [f"## {k.replace('_', ' ')}", ""]
        out += [f"- {a.replace('_', ' ')}: {json.dumps(b) if isinstance(b, (dict, list)) else b}" for a, b in d.items()]
        out.append("")
    (folder / "layers-report.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()

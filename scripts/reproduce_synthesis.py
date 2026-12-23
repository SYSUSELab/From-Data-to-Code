#!/usr/bin/env python3
"""Recompute the review tables and check the links across the supplied records.

Run with Python 3.9 or later. No third-party package or network access is needed.
The default writes to a temporary directory and compares it with the released results.
"""
import argparse
import csv
import math
import tempfile
import unicodedata
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "data"
BASES = ("focal", "joint", "indirect", "proposed", "synthesis")


def check(test, message):
    if not test:
        raise ValueError(message)


def read(name):
    with (ROOT / (name + ".csv")).open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    check(rows and all(None not in r and None not in r.values() for r in rows), name)
    return rows


def keyed(rows, field):
    result = {r[field]: r for r in rows}
    check(len(rows) == len(result) and "" not in result, "Duplicate or missing " + field)
    return result


def write(out, name, rows):
    with (out / (name + ".csv")).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def normalize(text):
    return "".join(c for c in unicodedata.normalize("NFKD", text).casefold() if c.isalnum())


def check_screening(out, studies):
    rows = keyed(read("screening/records"), "source_id")
    groups = keyed(read("screening/groups"), "record_id")
    matches = read("screening/matches")
    stream = read("search_summary")
    counts = Counter(r["source"] for r in rows.values())
    check(counts == {r["source"]: int(r["records"]) for r in stream
                     if r["stage"] == "database_search"}, "Database totals")
    totals = {r["stage"]: int(r["records"]) for r in stream if r["stage"] != "database_search"}
    check(len(rows) == totals["retrieved_total"] and len(groups) == totals["unique_records"]
          and len(rows) - len(groups) == totals["duplicates_removed"], "Selection totals")
    components, adjacency = defaultdict(set), defaultdict(set)
    for sid, r in rows.items():
        check(int(r["cutoff_year"]) <= 2025 and r["record_id"] in groups, sid)
        components[r["record_id"]].add(sid)
    check(set(groups) == set(components), "Missing source rows")
    for edge in matches:
        left, right = edge["left"], edge["right"]
        check(left != right and rows[left]["record_id"] == rows[right]["record_id"]
              == edge["record_id"], "Invalid edge " + str(edge))
        adjacency[left].add(right)
        adjacency[right].add(left)
    for gid, group in groups.items():
        # Count connected components, not match links. One pair can have several reasons.
        members = components[gid]
        reached, stack = set(), [min(members)]
        while stack:
            node = stack.pop()
            if node not in reached:
                reached.add(node)
                stack.extend(adjacency[node] - reached)
        check(reached == members and len(members) == int(group["source_record_count"]), gid)
    for row in read("screening/separate_pairs"):
        a, b = row["left_record_id"], row["right_record_id"]
        check(a in groups and b in groups and a != b, "Separate pair " + str((a, b)))
    sizes = Counter(map(len, components.values()))
    write(out, "deduplication", [
        dict(group_size=k, groups=v, source_records=k*v, excess_records=(k-1)*v)
        for k, v in sorted(sizes.items())])
    candidates = read("rater_scores")
    scores = read("quality_scores_for_included_papers")
    final = {normalize(r["Paper"]): int(r["Quality Score (Consensus After Discussion)"]) for r in scores}
    by_title = {normalize(s["title"]): sid for sid, s in studies.items()}
    check(len(by_title) == len(final) == len(scores) == len(studies) == totals["included_papers"]
          and set(final) == set(by_title), "Included score register")
    check(len(candidates) == totals["quality_assessment_candidates"]
          == totals["eligible_after_screening"] + totals["snowballing_added"]
          == len(studies) + totals["excluded_by_quality_threshold"], "Quality flow")
    check(len({normalize(r["Title"]) for r in candidates}) == len(candidates)
          and set(final) <= {normalize(r["Title"]) for r in candidates}, "Candidate titles")
    crosswalk, ratings = [], []
    for n, candidate in enumerate(candidates, 1):
        key = normalize(candidate["Title"])
        sid = by_title.get(key, "")
        if sid:
            check(10 <= final[key] == int(studies[sid]["consensus_quality_score"]) <= 16, sid)
        row = [int(candidate["Rater" + str(i)]) for i in (1, 2, 3)]
        check(all(0 <= x <= 16 for x in row), candidate["Title"])
        ratings.append(row)
        crosswalk.append(dict(rating_row=n, candidate_title=candidate["Title"],
                              included_id=sid, included_consensus_total=final.get(key, "")))
    write(out, "candidate_links", crosswalk)
    # Equal numbers of independent ratings. The interval distance is squared difference.
    def disagreement(values):
        return sum((x - y)**2 for x, y in combinations(values, 2)) / math.comb(len(values), 2)
    observed = sum(map(disagreement, ratings)) / len(ratings)
    expected = disagreement([x for row in ratings for x in row])
    alpha = 1 - observed / expected
    write(out, "screening_checks", [dict(inputs=len(rows), groups=len(groups), links=len(matches),
          candidates=len(candidates), included=len(studies), interval_alpha=f"{alpha:.6f}")])
    print(f"Check exports {len(rows)} -> {len(groups)}. Rating totals {len(candidates)} x 3. "
          f"Interval alpha {alpha:.6f}.")


def read_evidence(out, studies):
    paths = keyed(read("rq3/study_mapping_assignments"), "path_assignment_id")
    evidence = keyed(read("rq3/relationship_evidence"), "evidence_id")
    links = read("rq3/path_evidence_links")
    families = keyed(read("rq3/mapping_definitions"), "mapping_id")
    coding = keyed(read("rq3/evidence_basis"), "path_assignment_id")
    check(set(paths) == set(coding), "Coverage of assignment coding")
    linked, subtypes = defaultdict(set), defaultdict(set)
    seen, trace = set(), []
    for r in links:
        pid, eid = r["path_assignment_id"], r["evidence_id"]
        check(evidence[eid]["study_id"] == r["study_id"] and
              all(paths[pid][k] == r[k] for k in ("study_id", "mapping_id", "rq2_source_id",
                                                  "rq1_target_id")), "Evidence link " + pid)
        linked[pid].add(eid)
        subtypes[pid].add(r["relation_subtype_id"])
    check(set(evidence) == set().union(*linked.values()), "Orphan evidence")
    for pid, r in paths.items():
        key = tuple(r[k] for k in ("study_id", "mapping_id", "rq2_source_id", "rq1_target_id"))
        check(key not in seen and r["mapping_id"] in families, pid)
        seen.add(key)
        check(studies[r["study_id"]]["bib_key"] == r["bib_key"], pid)
        check(linked[pid] == set(r["supporting_evidence_ids"].split("; ")) and
              subtypes[pid] == set(r["relation_subtype_ids"].split("; ")), pid)
        check(coding[pid]["basis"] in BASES and coding[pid]["rationale"].strip(), pid)
        r["basis"] = coding[pid]["basis"]
        result = coding[pid]["intervention_outcome"]
        check(result in ({"quantitative", "qualitative"} if r["basis"] in {"focal", "joint"}
                         else {""}), "Readout " + pid)
        r["intervention_outcome"] = result
        sources = [evidence[k] for k in sorted(linked[pid])]
        trace.append(dict(path_assignment_id=pid, family=r["mapping_id"],
                          study=r["study_id"], title=studies[r["study_id"]]["title"],
                          basis=r["basis"], intervention_outcome=result,
                          rationale=coding[pid]["rationale"], evidence_ids="|".join(sorted(linked[pid])),
                          locators=" | ".join(x["evidence_page"] + ", " + x["evidence_section"] for x in sources),
                          source_url=studies[r["study_id"]]["url"]))
    write(out, "assignment_trace", sorted(trace, key=lambda r: r["path_assignment_id"]))
    print(f"RQ3 {len(paths)} assignments, {len(links)} links, {len(evidence)} evidence records.")
    return list(paths.values()), families


def heading(r):
    return (r["layer"], r["group"], r["issue"])


def check_examples(studies, examples, backups):
    check(len(examples) == len(set(map(heading, examples))), "Duplicate heading")
    check(set(map(heading, backups)) <= set(map(heading, examples)), "Replacement headings")
    for r in examples + backups:
        for role in ("detection", "mitigation"):
            paper = studies[r[role + "_study_id"]]
            check(paper["bib_key"] == r[role + "_study_key"] and
                  paper["url"] == r[role + "_source_url"], str(heading(r)) + role)
            check(r[role + "_evidence_location"] and r[role + "_method"] and
                  r["scope_limit"], "Missing evidence or limit")


def sensitivity(out, studies, paths, families):
    status = keyed(read("sensitivity/publication_status"), "study_id")
    check(set(studies) == set(status) and all(r["status_as_of"] == "2026-08-29" and
          r["bib_key"] == studies[k]["bib_key"] for k, r in status.items()), "Snapshot")
    archived = {s for s, r in status.items() if r["peer_review_current"] == "peer_reviewed"}
    reviewed = archived | {s for s, r in status.items() if r["peer_review_current"] == "workshop_reviewed"}
    overlap = {s for s, r in status.items() if r["author_overlap"] == "yes"}
    preprints = {s for s in overlap if status[s]["status_current"] == "preprint_only"}
    check(preprints == {s for s, r in status.items() if r["overlap_current_preprint_only"] == "yes"},
          "Overlapping preprints")
    venue_counts = Counter(("arXiv" if p["included_copy_venue"] == "arXiv" else "Other",
                            status[s]["peer_review_current"]) for s, p in studies.items())
    write(out, "venue_by_status", [dict(recorded_venue=v, status=a, papers=c)
          for (v, a), c in sorted(venue_counts.items())])
    overlap_counts = Counter((r["author_overlap"], r["status_current"]) for r in status.values())
    write(out, "overlap_by_status", [dict(overlap=v, status=a, papers=c)
          for (v, a), c in sorted(overlap_counts.items())])
    scores = Counter(int(r["consensus_quality_score"]) for r in studies.values())
    write(out, "quality_distribution", [dict(score=k, papers=v) for k, v in sorted(scores.items())])
    scenarios = {"all": set(studies), "reviewed": reviewed, "exclude_overlap_preprints": set(studies)-preprints,
                 "score_11": {s for s, r in studies.items() if int(r["consensus_quality_score"]) >= 11},
                 "archival": archived, "exclude_all_overlap": set(studies)-overlap}
    rq1, rq2 = read("rq1_code_quality"), read("rq2_data_quality")
    methods = read("method_assignments")
    leaves = keyed(read("method_taxonomy"), "method_id")
    for data, label in ((rq1, "category"), (rq2, "category"), (methods, "method_id")):
        check(len({(r["study_id"], r[label]) for r in data}) == len(data) and
              all(studies[r["study_id"]]["bib_key"] == r["bib_key"] for r in data), label)
    for m in methods:
        check(m["taxonomy_scope"] == leaves[m["method_id"]]["taxonomy_scope"], m["method_id"])
    check(Counter(r["method_id"] for r in methods) ==
          {k: int(v["n_studies"]) for k, v in leaves.items()}, "Method membership totals")
    examples = read("automation_examples")
    backups = read("sensitivity/peer_reviewed_automation_replacements")
    check_examples(studies, examples, backups)
    summary, members, counts, composition, support, automation = [], [], [], [], [], []
    for s, r in studies.items():
        members.append(dict(study_id=s, score=r["consensus_quality_score"],
                            **{name: int(s in ids) for name, ids in scenarios.items()}))
    for scenario, ids in scenarios.items():
        def keep(data):
            return [r for r in data if r["study_id"] in ids]

        def detail(rq, data, label, names=None, separator=None):
            all_keys = set()
            retained = defaultdict(set)
            for r in data:
                keys = r[label].split(separator) if separator else [r[label]]
                all_keys.update(keys)
                if r["study_id"] in ids:
                    for k in keys:
                        retained[k].add(r["study_id"])
            for k in sorted(all_keys):
                contributing = sorted(retained.get(k, set()))
                support.append(dict(sample=scenario, level=rq, key=k,
                                    label=names[k] if names else k, n_studies=len(contributing),
                                    study_ids="|".join(contributing)))
            return len(retained)

        selected = keep(paths)
        assignments = Counter(r["mapping_id"] for r in selected)
        outcomes = Counter(r["rq1_target_id"] for r in selected)
        for fid, family in sorted(families.items()):
            group = [r for r in selected if r["mapping_id"] == fid]
            counter = Counter(p["basis"] for p in group)
            composition.append(dict(sample=scenario, family=fid, label=family["mapping_label"],
                               papers=len({p["study_id"] for p in group}), assignments=len(group),
                               **{basis: counter[basis] for basis in BASES},
                               **{term: sum(p["intervention_outcome"] == term for p in group)
                                  for term in ("quantitative", "qualitative")}))
        for label, counter in (("family", assignments), ("outcome", outcomes)):
            for key in sorted({r["mapping_id" if label == "family" else "rq1_target_id"] for r in paths}):
                counts.append(dict(sample=scenario, level=label, key=key, assignments=counter[key]))
        methods_by_rq = {}
        for rq, name in (("rq4", "detection"), ("rq5", "mitigation")):
            data = [r for r in methods if r["taxonomy_scope"].endswith(name)]
            methods_by_rq[rq] = detail(rq, data, "method_id", {k: v["method_leaf"] for k, v in leaves.items()})
            methods_by_rq[rq + "_memberships"] = len(keep(data))
        subnames = {}
        for p in paths:
            keys, labels = p["relation_subtype_ids"].split("; "), p["relation_subtype_labels"].split(" | ")
            check(len(keys) == len(labels), p["path_assignment_id"])
            for key, label in zip(keys, labels):
                check(subnames.setdefault(key, label) == label, key)
        summary.append(dict(sample=scenario, papers=len(ids), rq1=detail("rq1", rq1, "category"),
            rq2=detail("rq2", rq2, "category"), rq3_families=len(assignments),
            rq3_subtypes=detail("rq3_subtype", paths, "relation_subtype_ids", subnames, "; "),
            rq3_studies=len({r["study_id"] for r in selected}), rq3_assignments=len(selected),
            correctness=outcomes["RQ1_COR"], leading_outcome=outcomes.most_common(1)[0][0],
            **methods_by_rq))
        for example in examples:
            choices = [example] + [x for x in backups if heading(x) == heading(example)]
            def available(options):
                return any(all(x[role + "_study_id"] in ids for role in ("detection", "mitigation"))
                           for x in options)
            automation.append(dict(sample=scenario, layer=example["layer"], group=example["group"],
                                   heading=example["issue"], original_pair_retained=int(available([example])),
                                   pair_with_listed_alternatives=int(available(choices))))
    write(out, "samples", members)
    write(out, "sensitivity", summary)
    write(out, "assignment_counts", counts)
    write(out, "evidence_by_family", composition)
    write(out, "support", support)
    write(out, "lost_support", [r for r in support if r["n_studies"] == 0])
    write(out, "automation_pairs", automation)
    totals = []
    for sample in scenarios:
        for layer in ("Generated code", "Training data"):
            filtered = [x for x in automation if x["sample"] == sample and x["layer"] == layer]
            totals.append(dict(sample=sample, layer=layer, headings=len(filtered),
                               fixed_pairs=sum(x["original_pair_retained"] for x in filtered),
                               with_alternatives=sum(x["pair_with_listed_alternatives"] for x in filtered)))
    write(out, "automation_summary", totals)
    for r in summary:
        print("{sample}  n={papers}, RQ3={rq3_assignments} ({rq3_families} families, "
              "{rq3_subtypes} subtypes), RQ4={rq4}, RQ5={rq5}".format(**r))


def generate(out):
    studies = keyed(read("included_studies"), "study_id")
    check_screening(out, studies)
    paths, families = read_evidence(out, studies)
    sensitivity(out, studies, paths, families)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Write recomputed tables into a new directory.")
    args = parser.parse_args()
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
        generate(args.out)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            generate(out)
            expected = ROOT / "results"
            check({p.name for p in out.glob("*.csv")} == {p.name for p in expected.glob("*.csv")},
                  "Released file list differs")
            for path in out.glob("*.csv"):
                check(path.read_bytes() == (expected/path.name).read_bytes(), path.name)
            print("All recomputed tables match the distributed results.")


if __name__ == "__main__":
    main()

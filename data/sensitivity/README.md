---
layout: default
title: Sensitivity Analyses
parent: Data and Reproducibility
nav_order: 2
permalink: /data/sensitivity/
---

# Sensitivity analyses

The [study register](../included_studies.csv) provides the included-copy venue and the consensus score. The [publication audit](publication_status.csv) records public evidence links, the adjudicated publication status as of August 29, 2026, and the author-overlap check. A study overlaps if at least one of its authors was identified as an author of this review. Eighteen studies overlap, of which 11 were formally published and seven were available only as preprints.

Publication status refers to the audit date. In the [venue cross-tabulation](../results/venue_by_status.csv), 46 included copies are recorded under arXiv. Eight of those papers also had a verified archival publication and one had a reviewed non-archival workshop version. The audit found no verified review for 36 and left one possible successor unresolved. The analyses retain the coding of the included versions.

## Samples

Apply each filter independently to the full set of 114 papers. The [membership table](../results/samples.csv) uses 1 for retained and 0 for excluded.

| Sample | Papers | Rule |
|:--|--:|:--|
| `all` | 114 | All included papers |
| `reviewed` | 76 | `peer_review_current` is `peer_reviewed` or `workshop_reviewed`, comprising 74 archival publications and two reviewed workshops |
| `exclude_overlap_preprints` | 107 | Exclude the seven overlapping studies classified as `preprint_only` |
| `score_11` | 91 | Retain consensus scores of 11–16. The [score distribution](../results/quality_distribution.csv) shows 23 papers at 10. |
| `archival` | 74 | Restrict to the 74 verified archival publications |
| `exclude_all_overlap` | 96 | Exclude all 18 studies with author overlap regardless of publication status |

## Reading the results

- [Table 3 data](../results/sensitivity.csv) report the number of supported RQ1 dimensions and RQ2 headings, RQ3 families, subtypes, contributing papers and assignments, and RQ4 and RQ5 techniques. The denominator for Correctness is the number of assignments in the same subset.
- [Support](../results/support.csv) gives the study IDs for each dimension, heading, subtype and method. [Lost support](../results/lost_support.csv) selects the rows with zero remaining studies. Each method is a distinct leaf in the [taxonomy](../method_taxonomy.csv). The `memberships` columns count study–method pairs.
- [Assignment counts](../results/assignment_counts.csv) report totals by family and output for each subset. [Evidence by family](../results/evidence_by_family.csv) shows how the evidence changes even when a family remains represented. F05 retains only S086 in the reviewed and seven-preprint exclusion subsets. F06 retains only S103 at 11 points.
- [Automation pairs](../results/automation_pairs.csv) and the [summary](../results/automation_summary.csv) check the named examples separately. A broad heading retains a pair when both studies remain in the subset. The first count uses the 21 [selected pairs](../automation_examples.csv). The second also allows the ten [published alternatives](peer_reviewed_automation_replacements.csv) for affected headings.

Both the reviewed and seven-preprint exclusion subsets have pairs for all eight generated-code and all 13 training-data headings when those alternatives are allowed. At 11 points, the original pairs for generated-code Robustness and Efficiency lose support. A listed alternative covers Robustness. The selected Efficiency mitigation study (S026) scored 10. The resulting 7/8 is coverage of the supplied examples. Finding additional examples would require a separate search within the retained papers.

## Detailed checks

See [individual claims](claim_dependency.csv), the [method analysis](method_leaf_sensitivity.csv) and the [publication snapshot](summary.json).

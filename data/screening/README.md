---
layout: default
title: Search and Selection
parent: Data and Reproducibility
nav_order: 3
permalink: /data/screening/
---

# Search and selection records

We searched IEEE Xplore, ACM Digital Library, SpringerLink, ScienceDirect and arXiv in early January 2026. The database cutoff was December 31, 2025. We repeated the queries to verify or export the results within that scope. The [selection table](../search_summary.csv) lists the search fields and source totals. Section 3.2 gives the common Boolean query.

The title and abstract screening and the subsequent full-text review have a combined count of 122 retained papers. Backward and forward snowballing ended in February 2026 and added 12 papers, including four preprints first posted in January or February. The resulting 134 papers entered quality assessment.

## De-duplication

These files describe the later exports used for verification. They provide bibliographic fields and record links. The raw vendor files and full texts are excluded.

| File | Unit | Contents |
|:--|:--|:--|
| [records.csv](records.csv) | 2,298 source rows | Database, row number, cutoff field and year, title, exported identifiers, and merged record ID |
| [groups.csv](groups.csv) | 2,114 merged records | Representative title, DOI or arXiv identifier where available, and number of source rows |
| [matches.csv](matches.csv) | 236 match reasons | A pair of source IDs, the method and its recorded evidence. Several reasons can refer to the same pair. |
| [separate_pairs.csv](separate_pairs.csv) | 8 candidate pairs | Pairs flagged for inspection and retained as separate records in the merge |
| [merge_rules.json](merge_rules.json) | Matching rules | Year fields, source-specific preparation, identifier conflicts and title matching |

Join `records.csv` to `groups.csv` on `record_id`. The `left` and `right` columns in `matches.csv` refer to `source_id`. For instance, the two rows for `P00002` can be located by the group ID and the reasons for their match inspected in the link table.

The [group-size table](../results/deduplication.csv) contains 1,945 singletons, 154 pairs and 15 triples. Counting one retained record per group gives 2,114 records. The number removed is 154 + 2 × 15 = 184. The script also checks that every group is connected by its recorded matches. ScienceDirect contributes 26 rows after source-level consolidation and application of the cutoff.

## Quality assessment

[Independent ratings](../rater_scores.csv) give three total scores per candidate. The [consensus file](../quality_scores_for_included_papers.csv) gives the final total for each of the 114 included papers. The [candidate index](../results/candidate_links.csv) joins the two by normalized title. Its row numbers count data rows from one. Blank study IDs and consensus totals indicate candidates outside the included set. Individual criterion scores are unavailable.

The script normalizes titles by Unicode decomposition, case folding and retaining letters and numbers. It checks uniqueness before joining the tables. For the three ratings per candidate it calculates mean pairwise squared disagreement within candidates and mean pairwise squared disagreement across all 402 ratings. One minus the ratio gives interval Krippendorff's alpha, 0.717134. Inclusion uses the consensus score of at least 10 out of 16.

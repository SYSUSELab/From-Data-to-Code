---
layout: default
title: Data and Reproducibility
nav_order: 6
has_children: true
permalink: /data/
description: "Compact final results, evidence links, quality scores, and reproducible figures for the review."
---

# Data and reproducibility

This directory contains the results of the 114-paper review. Stable `S001`–`S114` identifiers connect tables; `bib_key` identifies the manuscript's bibliography key, not its typeset reference number. Publication-status analyses are frozen at **2026-08-29**.

## Checking the synthesis

Use the [study index](STUDY_INDEX.md) to look up the paper behind each reference number. The study register records the venue of the included copy. Of the 46 entries under arXiv, nine had a verified peer-reviewed version at the audit date.

| Manuscript | Records and results |
|:---|:---|
| Sections 3.2–3.3 and Figure 4 | [Selection counts](search_summary.csv) and [de-duplication of the later exports](screening/) |
| Section 3.4 and Figure 7 | [Candidate ratings](rater_scores.csv), [candidate links](results/candidate_links.csv) and [consensus scores](quality_scores_for_included_papers.csv) |
| Section 3.6 and Table 3 | [Subset definitions](sensitivity/), [counts](results/sensitivity.csv) and [findings that lose support](results/lost_support.csv) |
| Section 4.3 and Table 4 | [Evidence by family](results/evidence_by_family.csv), [coding decisions](rq3/evidence_basis.csv) and [source passages](results/assignment_trace.csv) |
| Section 4.5.2 | [Automation examples](automation_examples.csv), [Compliance](automation/) and [coverage by subset](results/automation_pairs.csv) |

Run `python3 scripts/reproduce_synthesis.py` from the repository root to reproduce the 15 result tables offline.

## Start here

| File | Rows | Content |
|:---|---:|:---|
| [included_studies.csv](included_studies.csv) | 114 | Stable IDs, titles, links, included-copy dates/venues, and consensus scores |
| [quality_scores_for_included_papers.csv](quality_scores_for_included_papers.csv) | 114 | Final consensus quality totals, 10–16 |
| [rater_scores.csv](rater_scores.csv) | 134 | Three independent pre-consensus totals per quality-assessment candidate |
| [search_summary.csv](search_summary.csv) | 13 | Database counts, selection totals, and search/snowballing scope |
| [rq1_code_quality.csv](rq1_code_quality.csv) | 195 | Paper–dimension memberships across eight generated-code dimensions |
| [rq2_data_quality.csv](rq2_data_quality.csv) | 165 | Paper–heading memberships across thirteen training-data headings |
| [method_taxonomy.csv](method_taxonomy.csv) | 32 | Final RQ4/RQ5 method leaves, hierarchy paths, and study counts |
| [method_assignments.csv](method_assignments.csv) | 249 | Paper–method memberships linked by `method_id` |
| [automation_examples.csv](automation_examples.csv) | 21 | Detection and mitigation examples, source links, locators and scope |
| [rq3/](rq3/) | 101 assignments | Final relationship evidence and graph tables |
| [sensitivity/](sensitivity/) | 114 status records | Publication and author-overlap results, dependence checks, and replacement exemplars |

The independent rating totals are included to reproduce the reported interval alpha of 0.717. Consensus totals reflect subsequent discussion. These are total scores on the 0–16 rubric; criterion-level scores are not present. The threshold of 10 was set after initial scoring and serves minimum-quality screening.

The paper register preserves included-copy metadata, with one documented correction: S008 has its DOI and May 2022 publication date restored from the included ACM paper. Its two RQ1 temporal labels are corrected consistently; category memberships and counts are unchanged. See `provenance.json`. Use `sensitivity/publication_status.csv` for the independently audited publication snapshot; later publication does not change the paper's stable ID or silently replace the evaluated copy.

The Correctness entries for S077 in RQ1 and RQ2 and assignments PA0009 and PA0050 in RQ3 refer to the code benchmarks in [Aryabumi et al.](https://arxiv.org/abs/2408.10914). The [RQ3 guide](rq3/) links the assignments to the source sections.

## Evidence and counting

RQ1, RQ2, and method memberships are multi-label: one paper can contribute to several categories. RQ3 has a different unit: a unique paper–family–source–outcome assignment. Its **101 assignments from 67 papers** link to **105 used evidence records through 108 links**. Detailed definitions and counting rules appear in the [RQ3 guide](rq3/).

An automation row establishes one detection example and one mitigation example for a broad heading. They need not concern the same subtype. The 8/8 and 13/13 results are existence tests, not exhaustive subtype coverage or effectiveness estimates.

Primary-paper links and reported pages/sections are retained. Some locators also record line ranges in the extracted text used during the source audit. Those line numbers identify that source extraction and are not links to bundled files; this release contains no third-party paper PDFs or text copies.

## Reproduction

From the repository root:

```bash
python3 scripts/validate_release.py
python3 scripts/render_sankey.py --no-static-export
python3 scripts/render_sankey_panels.py --no-static-export
python3 scripts/check_english.py
```

The data validator uses the Python standard library. The language check additionally uses PyMuPDF for PDF text. See [the script guide](https://github.com/SYSUSELab/From-Data-to-Code/blob/main/scripts/README.md) for optional static figure export and site preview.

[validation_report.md](validation_report.md) records the arithmetic and structural checks. [checksums.json](checksums.json) fixes the delivered CSV/JSON bytes. [provenance.json](provenance.json) identifies the source revision, source hashes, and release transformations. The validation report is an integrity check, not a re-evaluation of each paper's empirical claims.

The result package excludes raw retrieval exports, batch adjudication work, API response snapshots, reviewer correspondence, and the full-text paper collection.

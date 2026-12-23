---
layout: default
title: RQ3 Evidence
parent: Data and Reproducibility
nav_order: 1
permalink: /data/rq3/
---

# {% include rq_icon.html rq=3 %} RQ3: Final relationship evidence
{: #rq3-final-relationship-evidence }

The authoritative unit is `(study_id, mapping_id, rq2_source_id, rq1_target_id)`. Each unique accepted combination has weight one. Repeated passages for the same combination are collapsed while retaining every evidence link. A paper can support several substantively different combinations.

There are **101 assignments from 67 papers**, **12 families**, **13 RQ2 source headings**, **eight RQ1 outcomes**, **25 atomic branches**, and **37 combined graph edges**. The 26 relationship subtypes in the sensitivity analysis are more specific. A single branch can cover several subtypes. All percentages use 101 as their denominator. Counts represent literature coverage, not causal strength or effect size.

## Tables and identifiers

| Table | Rows | Role |
|:---|---:|:---|
| [study_screening.csv](study_screening.csv) | 114 | Final graph participation and assignment count for every included paper |
| [taxonomy_codebook.csv](taxonomy_codebook.csv) | 25 | RQ1/RQ2 nodes, structural parents, definitions, and boundaries |
| [mapping_definitions.csv](mapping_definitions.csv) | 12 | Final family definitions and routing rules |
| [study_mapping_assignments.csv](study_mapping_assignments.csv) | 101 | Authoritative final paths, supported subtypes, evidence IDs, and qualifiers |
| [relationship_evidence.csv](relationship_evidence.csv) | 105 | Only evidence used by final paths; reported conditions, outcomes, locators, and source URLs |
| [path_evidence_links.csv](path_evidence_links.csv) | 108 | Normalized path–evidence bridge with direction, source location, and qualification |
| [mapping_summary.csv](mapping_summary.csv) | 12 | Family totals, percentages, and supporting paper/evidence IDs |
| [sankey_atomic_branches.csv](sankey_atomic_branches.csv) | 25 | Exact RQ2–family–RQ1 branches and supporting path IDs |
| [sankey_nodes.csv](sankey_nodes.csv), [sankey_edges.csv](sankey_edges.csv) | 33 / 37 | Combined graph with positive integer weights |
| [mapping_arrow_labels.csv](mapping_arrow_labels.csv) | 12 | Two-part display labels and complete observed endpoints |
| [sankey_left_nodes.csv](sankey_left_nodes.csv), [sankey_left_edges.csv](sankey_left_edges.csv) | 27 / 27 | Left panel: RQ2 parent → leaf → family source half |
| [sankey_right_nodes.csv](sankey_right_nodes.csv), [sankey_right_edges.csv](sankey_right_edges.csv) | 20 / 23 | Right panel: family outcome half → RQ1 dimension |
| [mapping_panel_alignment.csv](mapping_panel_alignment.csv) | 12 | Shared family order, geometry, and connector anchors |

`study_id` joins the [paper register](../included_studies.csv). `mapping_id` uses stable F01–F12 codes; F12 appears next to the code-attribute families in display order. `evidence_id` joins final evidence; `source_evidence_id` and M-prefixed subtype IDs preserve source-audit identities. They are identifiers, not counts or an additional taxonomy of final families. Non-consecutive evidence numbers reflect filtering to used records.

`study_screening.csv` describes final graph participation. A paper without a final RQ3 assignment remains an included review paper; its status does not imply exclusion from other research questions. Initial screening and consolidation checkpoints are not included.

Read `reported_or_discussed`, `evidence_qualifiers`, and `notes` with each path. For example, the two Robustness-Pattern paths include a bundled cleaning intervention and a study-author hypothesis about an unobserved corpus; they are not two isolated causal effects.

## Figures and reproduction

The [interactive combined graph](../../figures/rq3/sankey.html) and [SVG](../../figures/rq3/sankey.svg) are generated from the combined node/edge tables. The [manuscript PDF](../../images/sankey.pdf) and [PNG](../../images/sankey.png) preserve the revision's cropped two-panel figure. Both views use the same frozen assignments.

```bash
python3 scripts/validate_release.py
python3 scripts/render_sankey.py --no-static-export
python3 scripts/render_sankey_panels.py --no-static-export
```

The panel renderer writes to `.local/rq3-panels/`. Both panels share each family's order, count, percentage, vertical center, and height. Horizontal arrows pair family labels and add no quantitative layer. Every flow layer sums to 101. CSV shares use two decimals; figure labels use one, so rounded layer totals may differ from 100%.

## Evidence for the relationship families

[Table 4 data](../results/evidence_by_family.csv) group the 101 assignments from 67 papers by their evidential basis. Select `sample = all` for the manuscript table. The other rows use the same coding within each [subset](../sensitivity/README.md).

### Units and files

A [study assignment](study_mapping_assignments.csv) is a unique combination of paper, [relationship family](mapping_definitions.csv), [training-data heading and generated-code outcome](taxonomy_codebook.csv). An assignment can carry several more specific relationship labels. For example, PA0010 concerns obsolete APIs and other incorrect examples. It has two subtype labels, M01 and M02, and contributes one assignment to Defect-Pattern Carryover. The 26 distinct subtype identifiers retain their original numbering.

The [link table](path_evidence_links.csv) connects assignments to passages in the [evidence file](relationship_evidence.csv). The 108 links refer to 105 distinct evidence records. One passage can support separate assignments if it addresses different outcomes or data issues. Repeated passages for the same assignment do not increase the counts.

The [assignment index](../results/assignment_trace.csv) brings together the study title, [coding decision and rationale](evidence_basis.csv), page and section, and a source URL. The detailed evidence file also records the measure, direction, wording and qualifications. Line numbers in locators refer to text extracted from the source papers. Use the cited page, section or phrase to locate the passage in the linked version.

### Coding decisions

Each assignment receives one code for the evidence bearing on that particular link. A study can contribute different kinds of evidence to different relationships.

| Code | Basis for the decision | Example |
|:--|:--|:--|
| `focal` | A study varies one data property, mixture proportion or selection criterion relevant to the link under a common training procedure and examines generated outputs. The number of examples may also change. | PA0008 varies syntax filtering under a fixed token budget. |
| `joint` | The relevant change is bundled with other changes to the data, model, training procedure or test conditions. The study examines the resulting outputs. | PA0007 removes syntactically invalid functions together with functions exhibiting other quality issues. |
| `indirect` | The study relates outputs to observed source patterns or a proxy for training exposure, such as API frequency, reference snippets or a time boundary. | PA0001 compares repository usage patterns with deprecated API completions. |
| `proposed` | The primary study proposes the explanation, risk or recommendation without testing the specific link. It may measure one endpoint. | PA0035 estimates the propensity to produce code smells from next-token probabilities. The authors propose a possible source in training data. |
| `synthesis` | The relationship comes from a review or a summary of other studies in a paper's related work. | PA0041 discusses an earlier efficiency result. |

The property of interest depends on the link. In a coverage study, adding or removing one source or task can vary that coverage directly (PA0076–PA0078). For a claim about a particular defect, a filter removing several defect types together is joint (PA0007 and PA0034). The same rule applies to a change in both origin and verification of code (PA0009), several kinds of noise in security fixes (PA0090 and PA0093), changes in both authorship and alignment of comments (PA0098), and changes in structure, signatures and annotations (PA0101).

For multiple passages, use the most direct comparison addressing the same relationship. In S104, PA0057 concerns the proportions of single-API and multi-API examples (Table 2). PA0081 uses the ablation that removes all examples of one task type (Table 4). Both link to E0130, which records the two experiments. The equal-size comparison in Table 1 uses two different methods to synthesize HarmonyOS examples (E0128). An experiment on another property does not establish an intervention for the link being coded. In S059 the experiment varied selection policies (PA0049), while redundancy (PA0061) and noise (PA0094) were offered as explanations. A secondary account stays in `synthesis` even when the cited work was experimental.

For `focal` and `joint` assignments, `intervention_outcome` distinguishes a quantitative result for the linked outcome from a qualitative description of generated code. The four qualitative assignments correspond to three observations about generated hardware designs in S089 and a report about adherence to the requested format in S081. A quantitative result can use a proxy, such as completion similarity. The detailed qualifications remain in the evidence file. Counts describe study designs and do not weight effect sizes.

### Source identification

PA0009 and PA0050 use the code benchmarks in Sections 3.4 and 3.3, respectively, of [Aryabumi et al.](https://arxiv.org/abs/2408.10914) (S077, consensus score 10). The corresponding Correctness memberships in RQ1 and RQ2 use the same study. [Petty et al.](https://arxiv.org/abs/2409.04556) (S063, score 13) also vary the code mixture, with different downstream tasks. The two studies retain their own identifiers and scores.

---
layout: default
title: Automation Examples
parent: Data and Reproducibility
nav_order: 4
permalink: /data/automation/
---

# Automated detection and mitigation

The [21-row table](../automation_examples.csv) identifies one automated detection example and one automated mitigation example for each of eight generated-code dimensions and 13 training-data headings. Each concerns a specific subtype. The two examples in a row can address different subtypes. The method must operate on individual artifacts without requiring a human judgment for each item. People may design tests or rules, label training data and set thresholds.

The source links identify the papers. The line numbers refer to extracted primary text. The [sensitivity analyses](../sensitivity/README.md) show which pairs remain under the specified filters.

## Generated-code Compliance

S032, [Bias Unveiled](https://arxiv.org/abs/2411.10351), evaluates Solar. In the [paper](https://arxiv.org/pdf/2411.10351), see the test construction and Eq. (2) on p. 4, iterative prompting on p. 5 and Table 5 on p. 7.

1. Solar holds the other profile fields constant and varies a sensitive attribute. A difference between return values fails the test for that attribute.
2. The implementation uses the [recorded attributes and the previous code](https://github.com/janeeyre912/fairness_testing_code_generation/blob/29177c1fdbb1d19df2de7fa4da9282caa5540602/generate_code/feed_bias_code.py#L157-L184) to request a revision. The [iteration script](https://github.com/janeeyre912/fairness_testing_code_generation/blob/29177c1fdbb1d19df2de7fa4da9282caa5540602/commands/exp_by_iterations.sh#L22-L48) regenerates code, reruns the tests and processes the results for the next round.
3. On SocialBias-Bench with GPT-3.5-turbo-0125, the overall Code Bias Score was 60.58% by default and 29.15%, 15.39% and 8.77% after the three rounds. Its denominator is the number of executable snippets in the respective condition. The model identifier and results are those reported in Table 5. The [released client](https://github.com/janeeyre912/fairness_testing_code_generation/blob/29177c1fdbb1d19df2de7fa4da9282caa5540602/generate_code/feed_bias_code.py#L50-L64) uses the unversioned `gpt-3.5-turbo` alias.

The relevant outcome is discriminatory behavior under the benchmark's tests. S034, [CodeIP](https://arxiv.org/abs/2404.15639), embeds and recovers a model watermark. Its evaluation concerns provenance and code quality. We count S032 under Feedback-Guided Regeneration and omit S034 from Decoding-Time Intervention. Both studies remain in the review. The [method table](../method_assignments.csv) records these decisions.

## Training-data coverage

The Inadequate Diversity row uses a coverage proxy within an existing pool of code. [WaveCoder](https://arxiv.org/pdf/2312.14187#page=3) applies KCenterGreedy to code embeddings. In [Algorithm 1 of the cited selection method](https://arxiv.org/pdf/1708.00489#page=6), the distance from each candidate to its nearest selected example measures how well the sample represents it. We count that measurement as automated screening and the subsequent selection of a poorly represented example as mitigation. This measure cannot identify domains absent from the candidate pool. Restricting detection to checks independent of selection would leave 12 of the 13 training-data headings with such an example.

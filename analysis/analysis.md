# CPBench analysis overview

CPBench compares conformal prediction methods across healthcare tasks, datasets and models. We explore nine questions, starting with how well the methods perform, then examining what varies across experiments and which patterns recur. The results are preliminary.

In classification, conformal prediction uses examples with known outcomes to decide which labels to include for a new patient. This step is called **calibration**. A 90% **coverage** target means the set should include the true outcome in at least 90% of cases overall. Including every label achieves 100% coverage but rules nothing out. We therefore look at both coverage and set size.

## Findings at a glance

| Research question | What we observed |
|---|---|
| [1. Coverage](#rq1-validity) | Of eight methods evaluated in all 216 settings, two stayed within one percentage point of target throughout. |
| [2. Set size](#rq2-efficiency) | At similar coverage, smaller sets tended to come with higher accuracy when a method returned a single label. |
| [3. Coverage by outcome](#rq3-conditional-reliability) | In 216 of 232 configurations close to 90% coverage overall, average worst-class coverage was below 89%. |
| [4. Failed attempts](#rq4-stability) | One method accounted for all 561 failures. Most occurred with just ten calibration patients. |
| [5. Predictive model](#rq5-predictive-model) | Across all 19 model pairs, higher AUROC went with smaller sets when we took the median difference across methods. |
| [6. Calibration sample size](#rq6-calibration-data) | Larger samples brought typical coverage closer to target. Sixteen settings still fell short at every sample size. |
| [7. Changes in population](#rq7-distribution-shift) | Using calibration data from the population being tested brought mean coverage closer to 90% in both cross-hospital comparisons and the comparison across time periods. |
| [8. Method selection](#rq8-method-selection) | Requiring minimum coverage for each class and limiting empty predictions changed the preferred method in 49 of 51 eligible settings. |
| [9. Consistency across tasks](#rq9-generalizability) | Compared with a common cutoff, separate cutoffs for each class improved worst-class coverage on all 19 classification tasks. Sets grew on 18. |

The [tracker](02_exploratory_analysis/README.md) links each question to its notebooks and open checks. The [journal](03_research_journal.md) records hypotheses and counterexamples. The [explorer](../explorer/results.html) shows individual results.

## Stage 1 · What did we compare?

The [inventory](01_experiment_inventory/inventory.ipynb) found at least one result for **38 of 84 planned items** in the [14 December 2026 export](../data/healthcp_bench_results.csv). The [experiment list](../docs/cpbench.md) includes work still in progress and results awaiting export.

A **configuration** summarizes repeated runs of one method, dataset, task, model and evaluation procedure. Of 9,288 configurations, 9,110 concern classification. The rest cover multilabel prediction (54), regression (40), survival (40), segmentation (24) and generation (20).

In the main campaign and its extension, we have **54 settings** per target where calibration and testing use separate groups of patients. Within a setting, we hold the task, dataset, model and patient split procedure fixed and vary the method. We compare averages from complete configurations and count all attempts when studying failures. The CSV lacks identifiers to verify that runs used identical patients.

Other experiments vary the number of calibration patients or simulate changes in the data. We also check [interactions](01_experiment_inventory/interactions.ipynb), such as whether a model difference depends on the conformal method. We keep simple baselines and tuning experiments separate from the main comparisons.

### How to interpret a guarantee

A guarantee describes what error a method controls, for whom and under which assumptions. The relevant evidence depends on the question.

| Question | What we measure | What else matters |
|---|---|---|
| Is the true outcome included overall? | Overall coverage of sets or intervals | Number of labels, empty sets or interval width |
| Is each outcome class covered? | Coverage of the worst-covered class | Which class it was and how many examples it had |
| Is each patient group covered? | Coverage within each named group | Group membership and counts, currently missing |
| Does coverage hold when the population changes or outcomes arrive over time? | Coverage by site, region or time period | Where calibration labels came from and when earlier outcomes became available |
| Does a prediction limit a particular error? | Missed labels, missed tissue or errors in survival bounds | Extra labels, volume marked or length of the bound |
| Does a generated set contain an acceptable answer? | How often every candidate misses the benchmark criterion | Sampling budget, scoring rule and whether calibration succeeded |

A guarantee about overall coverage can hold even when one class is poorly covered. Changing hospitals can violate assumptions about how similar calibration and test patients are. Before interpreting a shortfall, [check the method’s promise and assumptions](analysis-plan.md).

## Stage 2 · What did the nine analyses find?

Most classification comparisons below use a 90% target. We flag differences over one percentage point (pp) for inspection. At 88% coverage the shortfall is 2 pp. At 92% there is no shortfall, though the prediction sets may be larger. The cutoff is descriptive.

### RQ1. Validity

**How close is coverage to the target?** On the main campaign’s patient splits, the median difference from 90% was −0.01 pp across 272 configurations. All 14 shortfalls over 1 pp occurred on TUEV, an EEG event classification task. [Removing the method with the largest miss](02_exploratory_analysis/rq1_validity/01_coverage_targets.ipynb) left 12 shortfalls across eight methods. In the extension, shortfalls occurred on seven tasks.

Eight of 18 candidates appeared in all 54 settings at all four targets (80%, 90%, 95% and 99%). Of those eight, only [adaptive prediction sets (APS) and adaptive conformal inference (ACI)](02_exploratory_analysis/rq1_validity/03_method_comparisons.ipynb) stayed within 1 pp across all 216 comparisons. APS uses a fixed rule. ACI updated its rule after receiving each outcome. [Journal](03_research_journal.md#rq1-validity)

### RQ2. Efficiency

**Are smaller sets more informative?** We paired methods whose coverage was within 1 pp of the target and of each other. For each setting, we took the median change from the larger to the smaller set. [Accuracy when the method returned a single label](02_exploratory_analysis/rq2_efficiency/03_metric_relationships.ipynb) rose in 46 of 54 settings. Worst-class coverage rose in only three. The methods may return a single label for different patients, and empty predictions also reduce average size.

For [length-of-stay regression](02_exploratory_analysis/rq2_efficiency/02_regression_intervals.ipynb), the comparison depended on the target. Across two models, CQR intervals were 13–17% wider on average than EnbPI intervals at 80% coverage and 35–41% narrower at 99%. [Journal](03_research_journal.md#rq2-efficiency)

### RQ3. Conditional reliability

**Can high overall coverage hide poor coverage for one outcome?** In the main campaign, 232 of 272 configurations were within 1 pp of 90% overall. In 216 of those 232, coverage for the worst-covered outcome class was below 89%.

Across [54 matched settings in both campaigns](02_exploratory_analysis/rq3_conditional_reliability/01_class_coverage.ipynb), replacing one common cutoff with a cutoff for each class raised median worst-class coverage from **21.52% to 89.05%**. With separate cutoffs, 26 settings still fell below 89%, but only three fell below 85%. All three were on TUEV.

For one eICU mortality model, overall coverage barely moved (89.97% to 89.95%). Worst-class coverage rose from 6.77% to 89.45%, and sets grew by 50.5%.

An outcome class here is death or survival. A patient subgroup could be an age band. The worst-covered class can change between runs. The export omits that class’s identity and coverage by age, sex or race and ethnicity. The [analysis of poorly covered regions](02_exploratory_analysis/rq2_efficiency/03_metric_relationships.ipynb) also leaves patient group membership unknown. [Journal](03_research_journal.md#o22)

### RQ4. Stability

**How often did a run fail to produce a result?** One method, black box shift estimation (BBSE), accounted for all [561 failed attempts](02_exploratory_analysis/rq4_stability/00_overview.ipynb). With ten calibration patients, 450 of 1,200 attempts failed. With 100, all 1,200 succeeded. The cause remains open. We need the error logs and the number of examples from each class in each calibration sample. [Journal](03_research_journal.md#rq4-stability)

### RQ5. Predictive model

**Can model quality predict set size?** We compared models on the same task and took the median size difference across methods where both models were within 1 pp of target. Higher AUROC, a measure of how well a model distinguishes outcomes, identified the model with smaller sets in [all 19 pairs](02_exploratory_analysis/rq5_predictive_model/02_model_quality.ipynb). Accuracy did so in 15. Only 11 size differences reached 0.01 labels.

On MIMIC-IV length of stay, the Transformer returned [0.73 to 1.60 more labels than the RNN](02_exploratory_analysis/rq5_predictive_model/01_models_and_methods.ipynb), depending on the conformal score. The model ordering held even as the gap changed. [Journal](03_research_journal.md#rq5-predictive-model)

### RQ6. Calibration data

**Does more calibration data prevent shortfalls?** We followed [144 settings with complete results at every sample size](02_exploratory_analysis/rq6_calibration_data/00_overview.ipynb). With 10 calibration patients, the median distance from target was 1.86 pp. With 1,000 it was 0.16 pp. Far fewer settings overshot the target, yet more fell short.

| Coverage relative to target | 10 patients | 1,000 patients |
|---|---:|---:|
| More than 1 pp above | 77 | 6 |
| Within 1 pp | 47 | 113 |
| More than 1 pp below | 20 | 25 |

[Sixteen settings fell short by over 1 pp at every budget](02_exploratory_analysis/rq6_calibration_data/02_persistent_shortfalls.ipynb). All used calibration data from the original population. The broad pattern [persisted when we included BBSE](02_exploratory_analysis/rq6_calibration_data/03_budget_interactions.ipynb) over the range where it completed every attempt. [Journal](03_research_journal.md#rq6-calibration-data)

### RQ7. Distribution shift

**Does it matter where calibration patients come from?** We compared calibration on the original population with calibration on a separate sample from the population being tested. At a 90% target, we averaged [six shared methods and two models per scenario](02_exploratory_analysis/rq7_distribution_shift/03_real_shifts.ipynb) equally.

| Test setting | Calibrated on original population | Calibrated on held-out population |
|---|---:|---:|
| MIMIC-IV to eICU | 85.12% | 89.95% |
| ChestX-ray14 to MIMIC-CXR | 88.06% | 90.01% |
| Earlier to later MIMIC-IV years | 88.73% | 90.05% |
| Four held-out eICU regions, range of regional means | 88.51–90.62% | 89.92–90.03% |

The calibration sample sizes also varied. [Holding the budget at 1,000 patients](02_exploratory_analysis/rq6_calibration_data/01_budget_and_source.ipynb), APS still averaged 80.98% with MIMIC-IV calibration and 90.08% with eICU calibration. Sets grew by 0.23 labels on average. For BBSE, the direction of the coverage change differed between models.

[Simulated shifts](02_exploratory_analysis/rq7_distribution_shift/02_synthetic_baselines.ipynb) let us compare against an unshifted baseline. Across 12 methods, changes in model confidence increased mean shortfall by 6.65 pp with calibration on the original population and 0.09 pp with calibration on the shifted population. The real-world comparisons lack that baseline. [Journal](03_research_journal.md#rq7-distribution-shift)

### RQ8. Method selection

**When does the choice of method change?** We first found the smallest sets with at least 89% overall coverage. Adding a minimum of 85% worst-class coverage and a maximum of 5% empty predictions left no option in three TUEV settings. The [choice changed in 49 of the remaining 51 settings](02_exploratory_analysis/rq8_method_selection/00_overview.ipynb). Per-class calibration gave the smallest qualifying sets in 44. These are illustrative criteria applied after seeing the results.

We compare methods as designed and then [limit the choices to those a site could run](02_exploratory_analysis/rq8_method_selection/02_information_access.ipynb). Some can use a batch of unlabeled cases in advance. ACI can learn from earlier outcomes, but a hospital predicting readmission may wait weeks for that feedback. The label-shift oracle uses the true outcome frequencies in the test data, so it serves only as a reference.

Starting with fixed calibration, we allowed each additional source of information separately. Group attributes and model features remained available where recorded.

| Extra information | Smaller sets with overall coverage alone | Smaller sets with all three criteria |
|---|---:|---:|
| Unlabeled batch | 20 of 54 | 0 of 51 |
| Immediate feedback | 9 of 54 | 2 of 51 |

Only one of the 20 batch gains saved at least 0.01 labels on average, compared with seven of the nine feedback gains. The methods also differ in how they use the data, so these results cannot isolate the effect of feedback. [Journal](03_research_journal.md#rq8-method-selection)

### RQ9. Generalizability

**Which findings recur across tasks?** After averaging differences between methods across models within each of [19 classification tasks](02_exploratory_analysis/rq9_generalizability/00_overview.ipynb), per-class calibration improved worst-class coverage on all 19. Sets grew on 18. The exception was TUAB, an EEG task. The median increase was largest on [electronic health record tasks](02_exploratory_analysis/rq9_generalizability/01_method_and_modality.ipynb), though the mix of tasks and models differed by modality.

For other tasks, we paired each measure of error with a measure of usefulness.

- **Multilabel prediction.** LTT missed fewer true labels than CRC in [all 24 comparisons](02_exploratory_analysis/rq9_generalizability/02_task_specific_methods.ipynb) and returned more labels each time.
- **Survival.** DR-COSARC had a lower error estimate after accounting for incomplete follow-up in 17 of 20 comparisons with CSD. In 16 of those, it also gave a shorter lower bound on survival time.
- **Segmentation.** All 24 [average losses](02_exploratory_analysis/rq1_validity/02_segmentation_risk.ipynb) met their respective limits. At a 10% limit both methods marked the entire image volume for prostate and spleen, leaving no tissue ruled out.
- **Generation.** For GPT-2 next-visit prediction, [35.34% of patients](02_exploratory_analysis/rq9_generalizability/02_task_specific_methods.ipynb) had no match among 20 candidates on average. No subset could meet the 10%, 20% or 30% error targets on these samples. At those targets all four methods fell back to returning all candidates without a certified guarantee. At 40% and 50% none did. This result depends on the generator, sampling budget and [definition of a match](03_research_journal.md#o23).

## Stage 3 · What should we check next?

We follow up when a pattern recurs, a result changes under a reasonable alternative comparison, or an exception challenges the explanation. The [research journal](03_research_journal.md) records what we tested and what remains uncertain.

For example, the median distance from target shrank as calibration samples grew, yet [16 settings fell short at every budget](03_research_journal.md#o12). All 16 used calibration patients from the original population. To test whether population differences explain those misses, we would change the calibration population while keeping the sample size and test patients fixed.

The [analysis plan](analysis-plan.md) describes how to repeat these checks as results arrive. The [tracker](02_exploratory_analysis/README.md) lists the next comparison or missing data for each question. Findings that persist across independent runs and tasks will carry more weight than observations from a single setting.

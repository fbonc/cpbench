# CPBench analysis overview

CPBench compares CP methods across tasks, datasets and models. The nine questions below cover how well the methods perform, what varies across experiments and which patterns recur.

| Research question | What the results show |
|---|---|
| [1. Coverage](#rq1-validity) | Of eight methods evaluated in all 216 settings, two stayed within one percentage point of target throughout. |
| [2. Set size](#rq2-efficiency) | At similar coverage, smaller sets tended to come with higher accuracy when a method returned a single label. |
| [3. Coverage by outcome](#rq3-conditional-reliability) | In 216 of 232 configurations close to 90% coverage overall, average worst-class coverage was below 89%. |
| [4. Failed attempts](#rq4-stability) | One method accounted for all 561 failures. Most occurred with just ten calibration patients. |
| [5. Predictive model](#rq5-predictive-model) | In all 19 model pairs, the model with higher AUROC produced smaller sets by the median difference across methods. |
| [6. Calibration sample size](#rq6-calibration-data) | Larger samples brought typical coverage closer to target. In 16 settings, coverage remained more than 1 percentage point below target at every sample size. |
| [7. Changes in population](#rq7-distribution-shift) | Using calibration data from the population being tested brought mean coverage closer to 90% in both cross-hospital comparisons and the comparison across time periods. |
| [8. Method selection](#rq8-method-selection) | Requiring minimum coverage for each class and limiting empty predictions changed the preferred method in 49 of 51 eligible settings. |
| [9. Consistency across tasks](#rq9-generalizability) | Compared with a common cutoff, separate cutoffs for each class improved worst-class coverage on all 19 classification tasks. Sets grew on 18. |

The [tracker](02_exploratory_analysis/README.md) links each question to its notebooks and open checks. The [journal](03_research_journal.md) records hypotheses and counterexamples. The [explorer](../explorer/results.html) shows individual results.

## Stage 1 · What can we compare?

The [current results](../data/healthcp_bench_results.csv) cover [38 of 84 planned items](01_experiment_inventory/inventory.ipynb). Classification accounts for 98% of configurations, so we have limited evidence for other tasks.

I used 8,002 of 9,288 configurations (86.2%) in at least one performance analysis, including 489 used only as oracle references. The [failure analysis](#rq4-stability) includes all 9,288.

Of the remaining 1,286 configurations, 864 lacked split details, 220 lacked error targets, 59 had failed attempts and 143 oracle references either used a different target or matched incomplete runs.

### What information can a method use?

I noticed that even when I matched the task, model and coverage target, the methods could use different information. Adaptive conformal inference (ACI) used each patient’s outcome to update the next prediction. Methods with fixed calibration never saw that feedback. Could we fairly compare them?

I kept ACI in the benchmark because learning from feedback is part of how it works. But a hospital predicting readmission may wait weeks for those outcomes. To see when that matters, I [repeated the comparison](#rq8-method-selection) with different limits on the information available at prediction time.

| Information required | Classification methods | Included in the main RQ8 comparison? |
|---|---|---|
| Labeled calibration data and model scores for the current case | Threshold, APS, RAPS, SAPS, margin, top-k, LABEL, per-class LABEL and RC3P | Yes |
| Patient attributes | Group-conditional conformal prediction by sex, age band or race and ethnicity | Yes |
| Model embeddings | ClusterLabel and NeighborhoodLabel | Yes |
| Predictions for an unlabeled batch of new cases | BBSE for label shift | Yes |
| Embeddings for an unlabeled batch of new cases | KDE and KMM for covariate shift | Yes |
| Earlier outcomes available before the next prediction | ACI | Yes |
| Immediate feedback and time periods | Ordered ACI | No |
| True outcome frequencies in the test data | Label-shift oracle | No |

## Stage 2 · What did the nine analyses find?

### RQ1. Validity

How close is coverage to the target? Coverage deviation is empirical coverage minus the nominal target. Negative values indicate undercoverage, positive values indicate overcoverage, and the absolute deviation measures distance from the target in either direction.

I flagged deviations greater than one percentage point (pp) to see where they clustered. This exploratory cutoff carries no statistical or clinical significance on its own.

At the 90% target, the median deviation across 272 main-campaign configurations was −0.01 pp. All 14 configurations more than 1 pp below target came from TUEV, an EEG event classification task. [Removing the method with the lowest coverage](02_exploratory_analysis/rq1_validity/01_coverage_targets.ipynb) left 12 such configurations across eight methods. In the extension, undercoverage greater than 1 pp occurred on seven tasks.

Across both campaigns, I compared classification methods in 54 settings per target, holding the dataset, task, model and split procedure fixed. Eight of 18 methods appeared in every setting at all four targets (80%, 90%, 95% and 99%). Of those eight, only [adaptive prediction sets (APS) and adaptive conformal inference (ACI)](02_exploratory_analysis/rq1_validity/03_method_comparisons.ipynb) stayed within 1 pp across all 216 comparisons. APS uses a fixed rule. ACI updated its rule after receiving each outcome. [Journal](03_research_journal.md#rq1-validity)

### RQ2. Efficiency

Are smaller sets more informative? To compare set sizes at similar coverage, I paired methods only when both were within 1 pp of 90% and within 1 pp of each other. For each setting, I took the median change from the larger to the smaller set. [Accuracy when the method returned a single label](02_exploratory_analysis/rq2_efficiency/03_metric_relationships.ipynb) rose in 46 of 54 settings. Worst-class coverage rose in only three. The methods may return a single label for different patients, and empty predictions also reduce average size.

For [length-of-stay regression](02_exploratory_analysis/rq2_efficiency/02_regression_intervals.ipynb), the comparison depended on the target. Across two models, CQR intervals were 13–17% wider on average than EnbPI intervals at 80% coverage and 35–41% narrower at 99%. [Journal](03_research_journal.md#rq2-efficiency)

### RQ3. Conditional reliability

Can high overall coverage hide poor coverage for one outcome? I focused on the 232 of 272 main-campaign configurations within 1 pp of 90% overall. In 216 of those 232, coverage for the worst-covered class fell below the same 89% lower bound.

Across [54 matched settings in both campaigns](02_exploratory_analysis/rq3_conditional_reliability/01_class_coverage.ipynb), replacing one common cutoff with a cutoff for each class raised median worst-class coverage from 21.52% to 89.05%. With separate cutoffs, 26 settings still fell below 89%, but only three fell below 85%. All three were on TUEV.

For one eICU mortality model, overall coverage barely moved (89.97% to 89.95%). Worst-class coverage rose from 6.77% to 89.45%, and sets grew by 50.5%.

An outcome class here is death or survival. A patient subgroup could be an age band. The worst-covered class can change between runs. The export omits that class’s identity and coverage by age, sex or race and ethnicity. The [analysis of poorly covered regions](02_exploratory_analysis/rq2_efficiency/03_metric_relationships.ipynb) also leaves patient group membership unknown. [Journal](03_research_journal.md#o22)

### RQ4. Stability

How often did a run fail to produce a result? One method, black box shift estimation (BBSE), accounted for all [561 failed attempts](02_exploratory_analysis/rq4_stability/00_overview.ipynb). With ten calibration patients, 450 of 1,200 attempts failed. With 100, all 1,200 succeeded. To investigate the cause, we need error logs and class counts for each calibration sample. [Journal](03_research_journal.md#rq4-stability)

### RQ5. Predictive model

Can model quality predict set size? To limit the influence of coverage differences on set size, I compared models on the same task only when both achieved coverage within 1 pp of 90%. I took the median size difference across qualifying methods. Higher AUROC, a measure of how well a model distinguishes outcomes, identified the model with smaller sets in [all 19 pairs](02_exploratory_analysis/rq5_predictive_model/02_model_quality.ipynb). Accuracy did so in 15. Only 11 size differences reached 0.01 labels.

On MIMIC-IV length of stay, the Transformer returned [0.73 to 1.60 more labels than the RNN](02_exploratory_analysis/rq5_predictive_model/01_models_and_methods.ipynb), depending on the conformal score. The model ordering held even as the gap changed. [Journal](03_research_journal.md#rq5-predictive-model)

### RQ6. Calibration data

Does more calibration data prevent undercoverage? Across [144 settings with complete results at every sample size](02_exploratory_analysis/rq6_calibration_data/00_overview.ipynb), the median absolute coverage deviation fell from 1.86 pp to 0.16 pp. To see what drove that change, I counted settings more than 1 pp above and below the 90% target separately.

| Coverage relative to target | 10 patients | 1,000 patients |
|---|---:|---:|
| More than 1 pp above | 77 | 6 |
| Within 1 pp | 47 | 113 |
| More than 1 pp below | 20 | 25 |

The number of settings more than 1 pp below target rose from 20 to 25. The count also rose when I used cutoffs of 0.5 or 2 pp. [Sixteen settings were more than 1 pp below target at every budget](02_exploratory_analysis/rq6_calibration_data/02_persistent_undercoverage.ipynb). All used calibration data from the original population. The broad pattern [persisted when I included BBSE](02_exploratory_analysis/rq6_calibration_data/03_budget_interactions.ipynb) over the range where it completed every attempt. [Journal](03_research_journal.md#rq6-calibration-data)

### RQ7. Distribution shift

Does it matter where calibration patients come from? I compared calibration on the original population with calibration on a separate sample from the population being tested. At a 90% target, I averaged [six shared methods and two models per scenario](02_exploratory_analysis/rq7_distribution_shift/03_real_shifts.ipynb) equally.

| Test setting | Calibrated on original population | Calibrated on held-out population |
|---|---:|---:|
| MIMIC-IV to eICU | 85.12% | 89.95% |
| ChestX-ray14 to MIMIC-CXR | 88.06% | 90.01% |
| Earlier to later MIMIC-IV years | 88.73% | 90.05% |
| Four held-out eICU regions, range of regional means | 88.51–90.62% | 89.92–90.03% |

The calibration sample sizes also varied. [Holding the budget at 1,000 patients](02_exploratory_analysis/rq6_calibration_data/01_budget_and_source.ipynb), APS still averaged 80.98% with MIMIC-IV calibration and 90.08% with eICU calibration. Sets grew by 0.23 labels on average. For BBSE, the direction of the coverage change differed between models.

Only the [simulated shifts](02_exploratory_analysis/rq7_distribution_shift/02_synthetic_baselines.ipynb) have an unshifted baseline. I measured how far each configuration fell below target, counting zero at or above target. That way, overcoverage in one setting could not offset undercoverage elsewhere. Across 12 methods, changes in model confidence increased mean undercoverage by 6.65 pp with calibration on the original population and 0.09 pp with calibration on the shifted population.

To exclude near ties, I counted a reversal only when one method had over 1 pp less undercoverage in one eICU region and the other method led by over 1 pp elsewhere. At the 90% target, 3 of 30 comparisons reversed with calibration on the original population and none did with calibration on the held-out population. [Journal](03_research_journal.md#rq7-distribution-shift)

### RQ8. Method selection

When does the choice of method change? I allowed up to 1 pp of undercoverage at the 90% target and selected the smallest sets meeting that 89% floor. Adding a minimum of 85% worst-class coverage and a maximum of 5% empty predictions left no option in three TUEV settings. The [choice changed in 49 of the remaining 51 settings](02_exploratory_analysis/rq8_method_selection/00_overview.ipynb). Per-class calibration gave the smallest qualifying sets in 44. These are illustrative criteria applied after seeing the results.

Starting from fixed calibration, I [added batch access and immediate feedback separately](02_exploratory_analysis/rq8_method_selection/02_information_access.ipynb) while keeping access to patient attributes and model features fixed. The table counts settings where the added methods reduced the smallest qualifying mean set size.

| Extra information | Smaller sets with overall coverage alone | Smaller sets with all three criteria |
|---|---:|---:|
| Unlabeled batch | 20 of 54 | 0 of 51 |
| Immediate feedback | 9 of 54 | 2 of 51 |

Only one of the 20 batch gains saved at least 0.01 labels on average, compared with seven of the nine feedback gains. The methods also differ in how they use the data, so these results cannot isolate the effect of feedback. [Journal](03_research_journal.md#rq8-method-selection)

### RQ9. Generalizability

Which findings recur across tasks? After averaging differences between methods across models within each of [19 classification tasks](02_exploratory_analysis/rq9_generalizability/00_overview.ipynb), per-class calibration improved worst-class coverage on all 19. Sets grew on 18. The exception was TUAB, an EEG task. The median increase was largest on [electronic health record tasks](02_exploratory_analysis/rq9_generalizability/01_method_and_modality.ipynb), though the mix of tasks and models differed by modality.

For other tasks, I paired each measure of error with a measure of usefulness.

- Multilabel prediction. LTT missed fewer true labels than CRC in [all 24 comparisons](02_exploratory_analysis/rq9_generalizability/02_task_specific_methods.ipynb) and returned more labels each time.
- Survival. DR-COSARC had a lower error estimate after accounting for incomplete follow-up in 17 of 20 comparisons with CSD. In 16 of those, it also gave a shorter lower bound on survival time.
- Segmentation. All 24 [average losses](02_exploratory_analysis/rq1_validity/02_segmentation_risk.ipynb) met their respective limits. At a 10% limit both methods marked the entire image volume for prostate and spleen, leaving no tissue ruled out.
- Generation. For GPT-2 next-visit prediction, [35.34% of patients](02_exploratory_analysis/rq9_generalizability/02_task_specific_methods.ipynb) had no match among 20 candidates on average. No subset could meet the 10%, 20% or 30% error targets on these samples. At those targets all four methods fell back to returning all candidates without a certified guarantee. At 40% and 50% none did. This result depends on the generator, sampling budget and [definition of a match](03_research_journal.md#o23).

## Stage 3 · What should we check next?

The [research journal](03_research_journal.md) records what I tested and what remains uncertain.

For example, the median absolute coverage deviation decreased as calibration samples grew, yet [16 settings remained more than 1 pp below target at every budget](03_research_journal.md#o12). All 16 used calibration patients from the original population. We could test whether the population difference explains the undercoverage by changing the calibration population while keeping the sample size and test patients fixed.

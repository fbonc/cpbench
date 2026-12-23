# 03 · Research journal

[Analysis overview](analysis.md) · [Research coverage tracker](02_exploratory_analysis/README.md) · [Analysis plan](analysis-plan.md)

| Reading order | Questions |
|---|---|
| Describe performance | [RQ1 validity](#rq1-validity) · [RQ2 efficiency](#rq2-efficiency) · [RQ3 conditional reliability](#rq3-conditional-reliability) · [RQ4 stability](#rq4-stability) |
| Explain differences | [RQ5 predictive model](#rq5-predictive-model) · [RQ6 calibration data](#rq6-calibration-data) · [RQ7 distribution shift](#rq7-distribution-shift) |
| Check what transfers | [RQ8 method selection](#rq8-method-selection) · [RQ9 generalizability](#rq9-generalizability) |

**Evidence base.** Observations O01–O23 use the [results export](../data/healthcp_bench_results.csv), SHA-256 prefix `83bf97bff99f8ecb`. The main campaign and extension share this export. All checks are exploratory. The [inventory](01_experiment_inventory/inventory.ipynb) describes the available configurations. Coverage differences are in percentage points (pp).

**Scope revision · 22 December.** We now include ACI wherever evaluated. The label-shift oracle stays separate throughout the classification summaries. Previously some overviews included the oracle while selected comparisons excluded ACI. For continuity, the earlier coverage screen found APS alone within 1 pp across seven shared candidates, and the earlier constrained selection gave per-class calibration 46 wins or ties. With ACI, those results become two of eight candidates and 44 wins or ties. The 49 switches persist. [O21](#o21) compares deployment constraints.

The O-numbers identify observations across updates. Start each question with the linked overview. For each follow-up, record the selection rule, how often it applied, the explanation tested and what changed. Keep the original observation when a check contradicts it.

## RQ1. Validity

[Overview notebook](02_exploratory_analysis/rq1_validity/00_overview.ipynb) · [Summary](analysis.md#rq1-validity) · See [RQ3](#rq3-conditional-reliability) for outcomes hidden by the average.

### O04

**Does one method explain the coverage shortfalls?** [Coverage targets](02_exploratory_analysis/rq1_validity/01_coverage_targets.ipynb)

**Observation.** At a 90% target the median gap across 272 main-campaign patient-split configurations was −0.01 pp. TUEV accounted for all 14 shortfalls over 1 pp, including one of 10.41 pp under `neighborhood`.

**Hypothesis and check.** If one outlier method explained the pattern, removing it should largely eliminate the cluster. Removing `neighborhood` left 12 shortfalls across eight methods. At the 90% target, all flagged configurations still came from TUEV when we used cutoffs of 0.5 or 2 pp. Across four targets, TUEV accounted for 38 of 39 shortfalls over 1 pp. In the extension, 11 shortfalls at 90% spanned seven tasks.

**Next test.** Repeat on fresh patient splits and compare patient-weighted and event-weighted coverage. Check whether patients contributing many EEG events dominate the shortfall. These cutoffs are descriptive.

**Exception worth auditing.** Of 816 adjacent target changes, one decreased mean size. MIMIC-IV length-of-stay RNN with SAPS fell from 4.6848 to 4.5001 labels between 80% and 90%. Check score tuning, seeds and common splits before inferring a nesting problem.

### O09

**When does meeting the stated risk limit leave an uninformative mask?** [Segmentation risk](02_exploratory_analysis/rq1_validity/02_segmentation_risk.ipynb)

**Observation.** All 24 mean losses met their respective limits. At α = 0.10, both methods reported 100% predicted fraction on prostate and spleen, with false discovery rates of 97.33% and 99.54%. On hippocampus, false-negative control predicted 5.58% of the volume and miscoverage control predicted 99.26%. These losses describe different errors.

**Check.** If strict limits drive full masks, relaxing α should reduce predicted fraction. At 0.20, false-negative control fell to 33.79% on prostate and 1.62% on spleen. Miscoverage control remained above 99% on both.

**Next test.** Vary calibration volume count within organ and loss. Counts are absent for all `crc_fnr` rows. Check actual mask volumes and thresholds before attributing the pattern to small samples or anatomy.

### O13

**Which methods stay close to target?** [Matched method comparisons](02_exploratory_analysis/rq1_validity/03_method_comparisons.ipynb)

Eight of 18 candidates covered all 216 classification settings across four targets on patient splits. APS and ACI stayed within 1 pp throughout. ACI receives immediate feedback, while APS uses fixed calibration. BBSE fell over 1 pp short in 27 settings and exceeded target by over 1 pp in 19. RC3P exceeded it by over 1 pp in 51.

**Check.** LABEL and threshold agreed on coverage, size, worst-class coverage and empty rate in all 216 settings at reported precision. Verify the implementation and predictions before treating them as equivalent. [O15](#o15) and [O16](#o16) check sensitivity to counting them once.

## RQ2. Efficiency

[Overview notebook](02_exploratory_analysis/rq2_efficiency/00_overview.ipynb) · [Summary](analysis.md#rq2-efficiency) · See [O09](#o09) for a case where meeting a risk limit still leaves an uninformative mask.

### O05

**Does higher accuracy buy more informative sets?** [Classification sets](02_exploratory_analysis/rq2_efficiency/01_classification_sets.ipynb)

**Hypothesis.** Within a task, the more accurate model should need fewer labels at a fixed target. If smaller sets also yield more empty predictions, mean size alone overstates the benefit.

**Check.** Thirteen of 32 task–protocol settings had exactly two models with distinct accuracies and all three methods. At 90%, the more accurate model had smaller sets in 13/13 threshold, 13/13 per-class and 11/13 APS comparisons. The pattern held for all three methods in the five pairs separated by at least 1 pp in accuracy. Under threshold calibration, five pairs combined smaller sets with more empty predictions.

**Related comparison.** [RQ8](#rq8-method-selection) holds the model fixed and changes the CP method.

### O08

**Does one regression method yield the narrowest intervals across targets?** [Regression intervals](02_exploratory_analysis/rq2_efficiency/02_regression_intervals.ipynb)

**Check.** Seven ACI width summaries reported fewer observations than attempts. The all-method table includes ACI and compares it with EnbPI under immediate feedback. A separate sensitivity check excludes ACI for consistent width counts across targets. Missing counts elsewhere leave denominators uncertain. The largest absolute coverage gap among retained configurations was 0.22 pp.

**Finding.** On MIMIC-IV length of stay, mean CQR intervals were 17% wider than EnbPI for the RNN and 13% wider for the Transformer at 80%. At 99%, CQR was 41% and 35% narrower, respectively. CQR had the lowest reported median width in all eight model–target combinations.

**Hypothesis.** A tail of unusually wide intervals could change mean rankings. Compare patient-level width quantiles and coverage for short and long stays, then repeat on another regression task.

### O15

**Do smaller sets convey more information?** [Within-setting metric relationships](02_exploratory_analysis/rq2_efficiency/03_metric_relationships.ipynb)

At 90%, the median within-setting rank correlation between size and singleton accuracy was −0.58 across 54 settings. With both coverages within 1 pp of target and each other, and LABEL removed, the median paired change toward smaller sets improved singleton accuracy in 46 of 54 settings. It improved worst-class coverage in only 3 of 54. Within fixed methods alone these counts were 44 of 53 and 2 of 54. Within batch methods they were 9 of 43 and 1 of 43. Only ACI used immediate feedback here, so there is no within-category pair. Six singleton accuracy values were missing and 34 had reduced counts.

**Check.** Worst-class coverage tracked the class gap closely (median correlation −0.98 across 54 settings) but tracked worst-slab coverage weakly (+0.17 across 46). Compare patient-level errors and subgroup membership before inferring who benefits. Singleton accuracy can change because different predictions qualify.

## RQ3. Conditional reliability

[Overview notebook](02_exploratory_analysis/rq3_conditional_reliability/00_overview.ipynb) · [Summary](analysis.md#rq3-conditional-reliability) · [O11](#o11) checks whether this trade-off recurs across healthcare modalities.

[O15](#o15) compares class gaps and worst-slab coverage within settings.

### O01

**When does improving worst-class coverage require much larger sets?** [Class coverage](02_exploratory_analysis/rq3_conditional_reliability/01_class_coverage.ipynb)

**2026-12-21 · Observed.** Main campaign, classification, patient splits, 90% nominal coverage. Compare `label_per_class` with `naive_threshold` under the same recorded conditions.

| Task and model | Change in overall coverage | Change in worst-class coverage | Relative change in mean set size |
|---|---:|---:|---:|
| eICU 24-hour mortality · RNN | −0.02 pp | +82.68 pp | +50.5% |
| MIMIC-IV length of stay · RNN | −0.02 pp | +14.88 pp | +2.8% |

The overall changes match at the reported precision. Relative size changes use threshold calibration as the baseline.

**Hypothesis.** Class imbalance may explain part of the variation in the cost of per-class calibration. The number of possible labels, model quality and per-class calibration counts also differ across tasks.

**Next check.** Retrieve class identities, counts and class-specific coverage. Compare tasks with similar label counts. Look for imbalanced tasks where the set size barely changes, and check whether the least frequent class is actually the worst covered.

**Interpretation.** Similar overall coverage can hide large differences in which outcomes the sets cover.

**2026-12-21 · Extension check.** The expectation that better worst-class coverage always requires more labels failed. At 90%, all 38 extension comparisons improved worst-class coverage, but only 36 increased set size. On TUAB both models improved with smaller sets at 80%, 90%, 95% and 99%. Check which classes lost unnecessary labels and whether this recurs on new EEG tasks. The imbalance explanation remains open.

**2026-12-22 · Task overview on the same export.** Across all 36 non-oracle main-campaign MIMIC-IV mortality configurations at a 90% target on patient splits, median overall coverage was 90.00% and median worst-class coverage was 1.73%. For the eICU RNN example above, overall coverage changed from 89.97% to 89.95% while worst-class coverage rose from 6.77% to 89.45%.

### O22

**Does better coverage for the worst class mean every patient group is covered?** [Class coverage and available group metrics](02_exploratory_analysis/rq3_conditional_reliability/01_class_coverage.ipynb)

At a 90% target, 54 patient-split settings had both a single cutoff and per-class cutoffs. The median of the reported worst-class coverage rose from 21.52% to 89.045%. With per-class calibration, 26 settings remained below 89%, 14 below 88% and three below 85%. Those three were all TUEV, ranging from 59.78% to 60.76%.

**Interpretation.** Each test set contributes its lowest class coverage. The class attaining that minimum can vary. A low average of these minima cannot identify a specific outcome that is consistently missed. Compare each class's own coverage and count across runs.

**Patient groups.** At the same target the export contains 21 age-band, 22 race and ethnicity, and 27 sex-based calibration configurations. It has no per-group metric columns. The [PyHealth subgroup report](https://github.com/lehendo/PyHealth/blob/6b8537949eff16621bdb7fc00105351302c11e9b/pyhealth/benchmarks/cpbench/shared/subgroups.py#L18-L59) records counts, errors and sizes. In this version groups with fewer than 30 rows are listed but excluded from the worst-group summary. Retrieve the original `subgroup/<field>/<group>/...` metrics where available and verify the threshold used. Compare methods on the same groups and splits.

## RQ4. Stability

[Overview notebook](02_exploratory_analysis/rq4_stability/00_overview.ipynb) · [Summary](analysis.md#rq4-stability) · [RQ6](#rq6-calibration-data) considers how much calibration data changes the outcome.

### O03

**Why do BBSE runs fail at small calibration budgets?** [Execution failures](02_exploratory_analysis/rq4_stability/01_execution_failures.ipynb)

**2026-12-21 · Observed.** In the calibration-budget experiment for `label_shift_bbse`, 450 of 1,200 attempts failed with 10 calibration patients, 86 with 25 patients and 22 with 50 patients. All 1,200 attempts at 100 patients succeeded.

**Hypothesis.** Small samples may omit a class needed by the estimator. A software or input-handling error could produce a similar pattern. The recorded `ValueError` counts cannot distinguish the two explanations.

**Next check.** Compare failed and successful attempts at the same budget, site, calibration source and model. Inspect exception logs and class counts. A failure with all classes represented would rule out missing classes as a complete explanation.

**Interpretation.** Comparing only successful runs leaves out a substantial fraction of attempts at the smallest calibration budget.

**2026-12-21 · Scenario check.** BBSE accounted for all 561 failed attempts, including 558 in the budget experiment and three under synthetic shift. The 47 other methods recorded none. At ten patients, failure rates ranged from 20% to 50% across six shifts and two sources. Every combination fell to zero at 100. A single difficult shift cannot explain the pattern. Zero observed failures does not establish a safe minimum budget.

## RQ5. Predictive model

[Overview notebook](02_exploratory_analysis/rq5_predictive_model/00_overview.ipynb) · [Summary](analysis.md#rq5-predictive-model) · [O05](#o05) checks whether the more accurate model also returns smaller sets.

The median absolute model difference exceeded half a label on two of eight tasks. The EHR comparison below includes MIMIC-IV length of stay. For TUEV and other model pairs, see [O16](#o16).

### O02

**Does changing the model or the CP method make a larger difference?** [Models and methods](02_exploratory_analysis/rq5_predictive_model/01_models_and_methods.ipynb)

**2026-12-21 · Observed.** In MIMIC-IV length-of-stay classification at a 90% target, changing from the RNN to the Transformer corresponded to roughly one extra label per set under both threshold calibration and APS. Changing from threshold to APS corresponded to about 0.14 extra labels under either model. All four reported overall coverages were between 89.98% and 90.04%.

**Hypothesis.** The relative importance of model and method choice may vary by task. The result could also reflect these particular checkpoints or the choice of two similar methods.

**2026-12-21 · Under investigation.** Four tasks had all four combinations. Length of stay was the only one where the average absolute difference between models exceeded the difference between methods. The opposite held for eICU mortality, MIMIC-IV mortality and MIMIC-IV readmission. Threshold calibration returned smaller sets than APS under both models on all four tasks.

**Next check.** [O16](#o16) repeats the comparison on other model pairs at comparable coverage. Check stability across training seeds.

**Interpretation.** Which choice has the larger effect on set size depends on the task and the particular models and methods compared.

**2026-12-21 · Follow-up.** A two-method average hides differences between scores. [O06](#o06) checks the signed model difference under six scores.

### O06

**Does the model difference depend on the conformal score?** [Model and method interactions](02_exploratory_analysis/rq5_predictive_model/01_models_and_methods.ipynb)

**Hypothesis from [O02](#o02).** If model and method differences are additive, Transformer minus RNN set size should be constant across scores. Compare the signed differences at the same coverage target. All 96 configuration means were within 0.16 pp of target.

**Check at 90%.** Positive values mean the Transformer returned more labels. The last column measures how much the model difference changes between two scores.

| Length-of-stay task | Threshold | APS | Margin | SAPS | SAPS minus margin |
|---|---:|---:|---:|---:|---:|
| MIMIC-IV | 1.008 | 1.001 | 0.728 | 1.602 | +0.875 |
| MIMIC-III | 1.491 | 1.437 | 1.095 | 0.575 | −0.520 |

**Interpretation.** The size of the model difference changes. The Transformer still returned larger sets under all six scores at all four targets in both datasets. Excluding SAPS after [O04](#o04) left a 0.42-label range on MIMIC-IV and 0.55 on MIMIC-III at 90%. Repeat the contrasts across training seeds to separate architecture from checkpoint variation. The datasets may share patients.

### O16

**Which predictive score tracks smaller sets?** [Model quality and interactions](02_exploratory_analysis/rq5_predictive_model/02_model_quality.ipynb)

Compare models within the same method and protocol. Of 306 method-specific contrasts at 90%, 274 had both coverages within 1 pp. Across 19 task-specific model pairs, higher AUROC accompanied smaller median sets in 19, higher accuracy in 15 and lower ECE in 12. Only 11 AUROC comparisons saved at least 0.01 labels. The AUROC direction held in 18 pairs at 80% and 99%, and all 19 at 95%. At 90%, it held in 19 pairs among fixed methods and 17 with ACI alone.

**Exceptions.** On TUEV only ACI, APS, SAPS and top-k passed the screen for both models. SPaRCNet averaged 0.33–0.60 more labels than BIOT across these methods. Across all tasks, the model ordering reversed by over 0.01 labels on each side in two of 19 pairs when changing CP method. Changing between adjacent targets reversed the method ordering by that margin in 411 of 12,318 comparisons within 1 pp of target.

**Next test.** Repeat on fresh checkpoints. Model pairs share tasks and methods, and the same setting contributes to many contrasts.

## RQ6. Calibration data

[Overview notebook](02_exploratory_analysis/rq6_calibration_data/00_overview.ipynb) · [Summary](analysis.md#rq6-calibration-data) · [O03](#o03) records what happens to execution failures as the budget grows.

Of 168 non-oracle settings in the budget experiment, 144 had complete results at every budget. The 24 excluded settings used BBSE. At 1,000 patients the median absolute gap was 0.16 pp, yet the largest shortfall was 12.35 pp on MIMIC-IV to eICU. O07 examines APS in that scenario.

### O07

**Can a larger calibration budget overcome cross-site undercoverage?** [Calibration budget and source](02_exploratory_analysis/rq6_calibration_data/01_budget_and_source.ipynb)

**Observation.** Under APS at 90%, pool minus source coverage averaged 9.135 pp across two models for MIMIC-IV to eICU. The main campaign uses different calibration sample sizes, which could explain part of that difference.

**Budget check.** At fixed budgets from 50 through 1,000 patients, source coverage stayed near 81% and pool coverage near 90%. At 1,000, the gap was about 9.1 pp versus at most 0.72 pp in the five regional and temporal scenarios. Pool calibration added 0.226 labels per set on average in the cross-site comparison.

**Counterexample.** For BBSE, averaging the two models nearly erased the contrast. At 1,000 patients the change was +6.64 pp for the RNN and −6.93 pp for the Transformer. The signs persisted at 100, 250 and 500 patients. Inspect source and pool membership, label access, effective sample counts and identical test IDs before attributing this to population differences.

### O12

**Does a smaller typical gap mean fewer shortfalls?** [Track the same settings across budgets](02_exploratory_analysis/rq6_calibration_data/02_persistent_shortfalls.ipynb)

**Observation.** From 10 to 1,000 patients, the median absolute gap fell from 1.855 to 0.16 pp. Of 144 settings, the number more than 1 pp above target fell from 77 to 6. The number more than 1 pp below target rose from 20 to 25.

**Check.** All shortfalls over 1 pp occurred among the 72 source-calibrated settings. Of these, 17 fell short at both endpoints, eight only at 1,000 and three only at 10. Sixteen fell short at every budget. More settings fell short at 1,000 than at 10 even after excluding MIMIC-IV to eICU or changing the cutoff to 0.5 or 2 pp.

**Next test.** A mismatch between calibration and test populations could explain persistent shortfalls. Verify patient membership and label access in each pool. Repeat the source comparison on common test patients and fresh splits.

### O17

**Do methods benefit equally from larger budgets?** [Budget interactions](02_exploratory_analysis/rq6_calibration_data/03_budget_interactions.ipynb)

Across 24 matched model, source and shift settings, the reduction in absolute coverage gap from 10 to 1,000 patients was larger for APS than LABEL in 17 cases, but larger for APS than KDE in only nine. A large reduction can reflect a poor starting point. KDE’s median absolute gap fell from 5.205 to 0.35 pp and APS’s from 2.30 to 0.15 pp.

**BBSE sensitivity.** Restricting to 100–1,000 patients retains all BBSE settings. Across 168 complete non-oracle trajectories, the median absolute gap fell from 0.560 to 0.225 pp while the number over 1 pp short rose from 22 to 30. The pattern in [O12](#o12) persists. The model ordering by shortfall reversed by over 1 pp on both sides in 10 of 1,618 model × budget comparisons. Check per-draw class counts and failures before interpreting why.

## RQ7. Distribution shift

[Overview notebook](02_exploratory_analysis/rq7_distribution_shift/00_overview.ipynb) · [Summary](analysis.md#rq7-distribution-shift) · [O07](#o07) examines real shifts across sites, regions and time periods.

### O10

**Does the preferred CP method change with the type of shift?** [Synthetic shifts](02_exploratory_analysis/rq7_distribution_shift/01_synthetic_shifts.ipynb)

**Measure.** For each of eight matched task–model settings, take the larger of zero and 90% minus observed coverage. Average these shortfalls. Excess coverage in one setting cannot offset another setting's deficit. Compare methods within each scenario. Shift levels across families have different meanings.

| Synthetic scenario | APS shortfall (pp) | Per-class shortfall (pp) |
|---|---:|---:|
| `confidence-2/source` | 0.37 | 28.54 |
| `confidence-1/source` | 0.28 | 15.99 |
| `label+1/source` | 2.15 | 0.40 |
| `label+2/source` | 6.16 | 0.31 |

**Check.** The ordering reversed at both magnitudes. At `label+2/source`, ChestX-ray14 and MIMIC-IV mortality drove most of the advantage for per-class calibration. TUEV still favored APS. With the `target` suffix, APS had the smaller average shortfall in all four scenarios.

**Next test.** Repeat each perturbation at fixed severity across new seeds. Check signed gaps and set sizes alongside shortfall. At `confidence-2/source`, APS had a smaller shortfall in all eight settings but smaller sets in only four. Verify how the shifts and calibration sources were constructed before translating this result to real sites.

**2026-12-21 · Same-level check.** The original contrast changed both shift family and direction. Holding the source suffix and level −2 fixed, APS minus per-class shortfall averaged −28.17 pp under confidence shift and +1.01 pp under label shift. The average ordering also reversed at −1. Only two of eight settings individually switched strict preference at each level. A reversal of the mean need not be typical. At +1, per-class calibration had the smaller mean shortfall in both families.

### O18

**Which synthetic shifts change reliability most?** [Changes from the unshifted baseline](02_exploratory_analysis/rq7_distribution_shift/02_synthetic_baselines.ipynb)

All 2,077 complete candidate rows matched a main-campaign protocol. Across the 12 methods present throughout, mean shortfall under confidence shifts increased by 6.645 pp with source calibration and 0.093 pp with target calibration. At confidence −2 the mean source disadvantage was 12.603 pp versus a median of 1.965 pp. Large differences drive the average.

**Check.** Across families at the same signed level, 146 of 7,452 method comparisons reversed by over 1 pp on both sides. Only two of 622 model comparisons did. Mean test counts differed in 575 of 958 two-model settings with recorded counts. ACI lacks these counts. Verify patient selection, calibration access and shift construction before attributing changes to architecture.

### O19

**Do ordering changes recur across real shifts?** [Held-out sites, regions and time periods](02_exploratory_analysis/rq7_distribution_shift/03_real_shifts.ipynb)

**Calibration population.** The [split code](https://github.com/lehendo/PyHealth/blob/6b8537949eff16621bdb7fc00105351302c11e9b/pyhealth/benchmarks/cpbench/scenarios/splits.py#L121-L151) separates the held-out population. The [evaluation code](https://github.com/lehendo/PyHealth/blob/6b8537949eff16621bdb7fc00105351302c11e9b/pyhealth/benchmarks/cpbench/shared/evaluation_preparation.py#L228-L246) draws calibration examples from that population under `pool` and from the original population under `source`. The CSV does not verify the exact revision or individual assignments.

At 90%, giving each of six shared methods and two models equal weight, mean coverage rose from 85.119% to 89.946% for MIMIC-IV to eICU and from 88.726% to 90.053% for earlier to later MIMIC-IV years. In the Midwest, mean coverage fell from 90.621% to 89.996% while the average shortfall declined. Coverage above target contributes zero shortfall. [O07](#o07) checks one method at fixed budgets.

Across four eICU regions at 90%, three of 30 method-pair and model comparisons reversed by more than 1 pp in both directions with source calibration. None did with pool calibration. Six methods were shared across all real shifts.

**Check.** Giving seven scenarios equal weight, the mean shortfall reduction with pool calibration was 2.81 pp at 80% and 0.79 pp at 99%. The Midwest showed the opposite trend. MIMIC-IV to eICU retained a 3.795 pp difference at 99%. Check sample counts and patient overlap because source and pool sizes also change.

## RQ8. Method selection

[Overview notebook](02_exploratory_analysis/rq8_method_selection/00_overview.ipynb) · [Summary](analysis.md#rq8-method-selection)

### Which method would we choose under different objectives?

[Method trade-offs](02_exploratory_analysis/rq8_method_selection/01_method_tradeoffs.ipynb) · Follow-up to [O05](#o05)

**Two-method check.** At a 90% target, we held the model fixed and changed the CP method. APS returned larger sets and higher worst-class coverage than threshold in all 54 comparisons. Overall coverage changed by at most 0.39 pp. APS also produced more empty sets in 39/54.

**2026-12-22 · Three-method check on the same export.** Among threshold, APS and per-class calibration, threshold returned the smallest mean sets in 52 of 54 settings. Per-class calibration had the highest worst-class coverage in 53. Ties count for each method involved. These counts treat each objective separately.

**Exceptions.** In both TUAB settings, per-class calibration gave smaller sets than threshold. On COVID-19 radiography with ResNet-18, APS exceeded per-class calibration on worst-class coverage by only 0.01 pp. The ordering alone overstates this difference.

**Hypothesis.** Adding a minimum worst-class coverage requirement changes which method offers the smallest acceptable sets. [O14](#o14) tests this directly with more candidates.

**Next test.** Choose limits appropriate to the intended use before examining new tasks. [O08](#o08) and [O10](#o10) show why the target and shift scenario also matter.

### O14

**Does the smallest acceptable set depend on the constraints?** [Method selection under explicit limits](02_exploratory_analysis/rq8_method_selection/00_overview.ipynb)

At 90%, expanding the candidates from three to all locally available methods reduced threshold’s wins or ties on size alone from 52 to 21 of 54 settings. With an 89% overall floor, it won or tied in 22, or 49 when restricted to naive scores and per-class calibration. Adding an 85% worst-class floor and 5% empty-set ceiling forced a switch in 49 of the 51 settings still eligible. All three TUEV settings lost every option.

**Sensitivity.** Per-class calibration gave the smallest eligible sets in 44 settings using either local candidates or only the eight shared methods. Raising the overall floor to 90% reduced its count to 18 with local candidates. RC3P then led in 23. These illustrative limits are sensitive to rounding and sampling variability. Validate decision-specific thresholds on fresh data.

### O21

**When does additional information change the best feasible choice?** [Information access and method selection](02_exploratory_analysis/rq8_method_selection/02_information_access.ipynb)

At a 90% target, we fixed an 89% overall floor and compared the smallest eligible mean set within each of 54 patient-split settings. Starting from fixed calibration, we allowed either unlabeled target batches or immediate outcome feedback. Group fields and embeddings remained available where recorded.

| Methods added | Strictly smaller | Saving ≥0.01 labels | Strictly smaller with worst-class ≥85% and empty rate ≤5% |
|---|---:|---:|---:|
| Batch methods | 20/54 | 1/54 | 0/51 |
| ACI | 9/54 | 7/54 | 2/51 |

No added option qualified on the three previously ineligible TUEV settings. The 0.01-label threshold tests sensitivity to very small gains. ACI returned smaller sets than APS in 53 settings, including 43 where worst-class coverage was lower. Its advantage over the best available fixed method was much less frequent.

**Order and feedback.** Ordered ACI had larger sets and higher worst-class coverage than default ACI in all 16 MIMIC-IV temporal comparisons across targets and all 28 across budgets. Both variants receive immediate labels. Check tuning and outcome timing before attributing the difference to ordering.

**Oracle reference.** In the 48 patient-split pairs with both methods at 90%, BBSE’s absolute coverage gap exceeded the oracle’s by a median 0.14 pp. BBSE was closer in five pairs. At fixed budgets, only 112 of 168 BBSE configurations completed every attempt. [O03](#o03) records the missing attempts.

**Next test.** Fix the data a site can supply and compare the same online algorithm under immediate, delayed and withheld feedback. Vary batch size for shift estimation. Report improvements and losses on common test patients, including worst-class coverage, size and failure rates. The current contrasts combine algorithm and information differences.

## RQ9. Generalizability

[Overview notebook](02_exploratory_analysis/rq9_generalizability/00_overview.ipynb) · [Summary](analysis.md#rq9-generalizability) · [O04](#o04) revisits coverage shortfalls in the extension. [O06](#o06) compares model differences on MIMIC-III and MIMIC-IV.

### O11

**Does the cost of per-class calibration vary by healthcare modality?** [Method and modality](02_exploratory_analysis/rq9_generalizability/01_method_and_modality.ipynb)

**Hypothesis from [O01](#o01).** Moving from threshold to per-class calibration increases mean set size more on electronic health record (EHR) tasks than on imaging or signal tasks.

**Check.** At a 90% target, we paired methods within 54 patient-split settings, averaged changes within each dataset–task pair and took the median across tasks in each modality.

| Modality | Tasks | Median change in size | Task range | Median change in worst-class coverage |
|---|---:|---:|---:|---:|
| EHR | 13 | +44.66% | +2.63% to +71.37% | +66.73 pp |
| Imaging | 3 | +9.14% | +0.35% to +29.17% | +20.81 pp |
| Signals | 3 | +1.22% | −4.98% to +28.14% | +6.01 pp |

**Sensitivity.** Removing the six EHRSHOT tasks reduced the EHR median to 26.22%, still the largest. Restricting to the main campaign switched the order of imaging and signals. EHR tasks also gained more worst-class coverage, so these estimates compare different amounts of improvement.

**Next test.** Compare tasks with similar baseline worst-class coverage, prevalence and label counts. Modality, model family and task mix change together. The observed ordering cannot establish an independent modality effect.

### O20

**Do task-specific error reductions carry a cost?** [Multilabel, survival and generation](02_exploratory_analysis/rq9_generalizability/02_task_specific_methods.ipynb)

LTT reported fewer missed labels and larger sets than CRC in all 24 matched multilabel comparisons. DR-COSARC had lower censoring-weighted miscoverage than CSD in 17 of 20 survival comparisons, with shorter mean lower bounds in 16 of those. At α = 0.50 on the generation task, adding rejection reduced first-k set size from 7.10 to 6.82 but increased samples drawn from 7.10 to 7.46.

### O23

**Could selecting different candidates meet the stricter error targets?** [Next-visit generation](02_exploratory_analysis/rq9_generalizability/02_task_specific_methods.ipynb)

The [suite](https://github.com/lehendo/PyHealth/blob/6b8537949eff16621bdb7fc00105351302c11e9b/pyhealth/benchmarks/cpbench/configs/suites/healthcp_generation.yaml) compares four selection rules on GPT-2 predictions for MIMIC-IV. The [scoring function](https://github.com/lehendo/PyHealth/blob/6b8537949eff16621bdb7fc00105351302c11e9b/pyhealth/benchmarks/cpbench/adapters/generation.py#L35-L74) compares the first three characters of each code. The intersection of the generated and observed code categories must be at least 30% of their union. This match criterion is distinct from the allowed fraction of patients without a match.

**Observation.** All 20 configurations reported 64.66% of test patients with any acceptable candidate on average. Any subset of the same 20 candidates must therefore miss at least 35.34% on average. At 10%, 20% and 30% allowed error, all four policies reported abstention in all 50 runs per policy and level. The mean set contained all 20 candidates and the error was 35.34%. At 40% and 50%, none abstained. Observed mean errors were 39.03–39.29% and 48.71–49.15%, respectively.

**Interpretation.** In the [calibration code](https://github.com/lehendo/PyHealth/blob/6b8537949eff16621bdb7fc00105351302c11e9b/pyhealth/calib/generation/language_modeling.py#L282-L303), abstention triggers a fallback to all samples without certification. The [adapter](https://github.com/lehendo/PyHealth/blob/6b8537949eff16621bdb7fc00105351302c11e9b/pyhealth/benchmarks/cpbench/adapters/generation.py#L190-L210) scores the resulting set and records the fallback once per run. The policies reuse generated candidates. These comparisons describe one task and one model.

**Next test.** Verify the exact run revision and judge settings. Hold the patients and judge fixed and increase the sample budget. If the fraction with any match plateaus, investigate the generator and match criterion. Evaluate radiology separately and justify any proposed clinical threshold.

## Updating the journal

Add a new observation under the RQ it answers. Use the next available O-number, link the notebook and export, and cross-link any other relevant RQs. For an existing observation, append a dated check with the denominator, result, exceptions and next test. Update the [tracker](02_exploratory_analysis/README.md) when the next check changes.

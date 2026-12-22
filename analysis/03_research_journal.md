# 03 · Research journal

Record observations while experiments are running. Keep the evidence separate from hypotheses and append dated updates when a check changes the interpretation. Retain exceptions and null results.

| ID | Observation | Status | Evidence |
|---|---|---|---|
| [O01](#o01) | Similar overall coverage can conceal large differences by class | Observed | [Coverage and set size](02_exploratory_analysis/01_coverage_and_set_size.ipynb) |
| [O02](#o02) | The larger source of variation in set size may depend on the task | Under investigation | [Models and methods](02_exploratory_analysis/02_models_and_methods.ipynb) |
| [O03](#o03) | BBSE failures concentrate at small calibration budgets | Observed | [Calibration budgets](02_exploratory_analysis/03_calibration_budgets.ipynb) |

**Snapshot · 2026-12-21.** Entries O01–O03 use the [results CSV](../data/healthcp_bench_results.csv) with SHA-256 prefix `83bf97bff99f8ecb`. The [inventory](01_experiment_inventory/inventory.ipynb) checks which configurations are present. The export lacks identifiers for pairing individual runs, so the comparisons below describe reported means and attempt counts.

## O01

### When does improving worst-class coverage require much larger sets?

**2026-12-21 · Observed.** Main campaign, classification, patient splits, 90% nominal coverage. Compare `label_per_class` with `naive_threshold` under the same recorded conditions.

| Task and model | Change in overall coverage | Change in worst-class coverage | Relative change in mean set size |
|---|---:|---:|---:|
| eICU 24-hour mortality · RNN | −0.02 pp | +82.68 pp | +50.5% |
| MIMIC-IV length of stay · RNN | −0.02 pp | +14.88 pp | +2.8% |

The two changes in overall coverage are identical at the reported precision. The cost in extra labels differs substantially. Percentage points (pp) measure differences in coverage. Relative size changes use threshold calibration as the baseline.

**Hypothesis.** Class imbalance may explain part of the variation in the cost of per-class calibration. The number of possible labels, model quality and per-class calibration counts also differ across tasks.

**Next check.** Retrieve class identities, counts and class-specific coverage. Compare tasks with similar label counts. Look for imbalanced tasks where the set size barely changes, and check whether the least frequent class is actually the worst covered.

**Potential contribution.** Identify settings where marginal coverage alone gives a misleading picture of which outcomes the sets cover.

## O02

### Does changing the model or the CP method make a larger difference?

**2026-12-21 · Observed.** In MIMIC-IV length-of-stay classification at a 90% target, changing from the RNN to the Transformer corresponded to roughly one extra label per set under both threshold calibration and APS. Changing from threshold to APS corresponded to about 0.14 extra labels under either model. All four reported overall coverages were between 89.98% and 90.04%.

**Hypothesis.** The relative importance of model and method choice may vary by task. The result could also reflect these particular checkpoints or the choice of two similar methods.

**2026-12-21 · Under investigation.** Four tasks had all four combinations. Length of stay was the only one where the average absolute difference between models exceeded the difference between methods. The opposite held for eICU mortality, MIMIC-IV mortality and MIMIC-IV readmission. Threshold calibration returned smaller sets than APS under both models on all four tasks.

**Next check.** Repeat with other model and method pairs where coverage is comparable, then check stability across training seeds.

**Potential contribution.** Help practitioners decide when to revisit the predictive model and when to compare calibration methods.

## O03

### Why do BBSE runs fail at small calibration budgets?

**2026-12-21 · Observed.** In the calibration-budget experiment for `label_shift_bbse`, 450 of 1,200 attempts failed with 10 calibration patients, 86 with 25 patients and 22 with 50 patients. All 1,200 attempts at 100 patients succeeded.

**Hypothesis.** Small samples may omit a class needed by the estimator. A software or input-handling error could produce a similar pattern. The recorded `ValueError` counts cannot distinguish the two explanations.

**Next check.** Compare failed and successful attempts at the same budget, site, calibration source and model. Inspect exception logs and class counts. A failure with all classes represented would rule out missing classes as a complete explanation.

**Potential contribution.** Document when reliability estimates based on successful runs alone leave out a substantial fraction of attempts.

## Adding an entry

Use a stable ID and add a row to the index. Choose **Observed**, **Under investigation**, **Supported**, **Contradicted** or **Inconclusive**. When reserving future experiments for validation, specify the planned check before inspecting them.

```markdown
## O04

### Question

**YYYY-MM-DD · Observed.** What changed, by how much, and in which settings?

**Evidence.** Link the notebook and record the input version, filters and denominator.

**Hypothesis.** State one explanation and a plausible alternative.

**Next check.** What evidence would distinguish them or change the interpretation?

**Potential contribution.** What decision or scientific claim could this inform?

**YYYY-MM-DD · Update.** Record the check, result and revised status.
```

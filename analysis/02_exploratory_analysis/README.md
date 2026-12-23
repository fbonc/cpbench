# Research coverage tracker

[Analysis overview](../analysis.md) · [Research journal](../03_research_journal.md) · [Analysis plan](../analysis-plan.md)

The [inventory](../01_experiment_inventory/inventory.ipynb) found results for 38 of 84 planned items. Each row below links to the general pattern, the evidence available so far and the follow-up notebooks. The last column identifies a remaining check.

## Describe performance

| Overview | Current evidence | Focused follow-ups | Next check |
|---|---|---|---|
| [RQ1 · Validity](rq1_validity/00_overview.ipynb) | Eight methods share all 216 settings across four targets. | [All methods](rq1_validity/03_method_comparisons.ipynb) · [TUEV](rq1_validity/01_coverage_targets.ipynb) · [Segmentation](rq1_validity/02_segmentation_risk.ipynb) | Repeat TUEV on fresh splits and verify where LABEL and threshold agree. |
| [RQ2 · Efficiency](rq2_efficiency/00_overview.ipynb) | Set size and single-label accuracy are available for 54 settings. Regression covers one task. | [Metric relationships](rq2_efficiency/03_metric_relationships.ipynb) · [Accuracy and empty sets](rq2_efficiency/01_classification_sets.ipynb) · [Regression](rq2_efficiency/02_regression_intervals.ipynb) | Check which patients receive a single label under each method. |
| [RQ3 · Conditional reliability](rq3_conditional_reliability/00_overview.ipynb) | Worst-class coverage is available. Coverage by named patient group is missing. | [Per-class calibration](rq3_conditional_reliability/01_class_coverage.ipynb) · [Class gaps and slabs](rq2_efficiency/03_metric_relationships.ipynb) | Retrieve [per-group reports](../03_research_journal.md#o22) and class counts for each run. |
| [RQ4 · Stability](rq4_stability/00_overview.ipynb) | The export counts failed attempts and summarizes successful ones. | [BBSE failures](rq4_stability/01_execution_failures.ipynb) | Inspect failure logs and check variation across runs. |

## Explain differences

| Overview | Current evidence | Focused follow-ups | Next check |
|---|---|---|---|
| [RQ5 · Predictive model](rq5_predictive_model/00_overview.ipynb) | We compared 19 model pairs at similar coverage. | [AUROC, accuracy and ECE](rq5_predictive_model/02_model_quality.ipynb) · [Model × method](rq5_predictive_model/01_models_and_methods.ipynb) | Repeat with independently trained models. |
| [RQ6 · Calibration data](rq6_calibration_data/00_overview.ipynb) | 144 settings have complete results at all seven budgets. | [Budget interactions](rq6_calibration_data/03_budget_interactions.ipynb) · [Persistent shortfalls](rq6_calibration_data/02_persistent_shortfalls.ipynb) · [Cross-site gap](rq6_calibration_data/01_budget_and_source.ipynb) | Hold test patients fixed as the calibration sample changes. |
| [RQ7 · Distribution shift](rq7_distribution_shift/00_overview.ipynb) | Seven real shifts allow calibration comparisons. Simulated shifts also have an unshifted baseline. | [Synthetic baselines](rq7_distribution_shift/02_synthetic_baselines.ipynb) · [Real shifts](rq7_distribution_shift/03_real_shifts.ipynb) · [Ordering reversals](rq7_distribution_shift/01_synthetic_shifts.ipynb) | Verify calibration access and obtain an unshifted comparison for real shifts. |

## Check what transfers

| Overview | Current evidence | Focused follow-ups | Next check |
|---|---|---|---|
| [RQ8 · Method selection](rq8_method_selection/00_overview.ipynb) | 54 settings allow comparisons under different reliability requirements and information access. | [Information access](rq8_method_selection/02_information_access.ipynb) · [Three-method comparison](rq8_method_selection/01_method_tradeoffs.ipynb) | Test delayed feedback and realistic batch sizes with criteria set in advance. |
| [RQ9 · Generalizability](rq9_generalizability/00_overview.ipynb) | 19 classification tasks and five other task families are represented. Generation covers one task. | [Other task families](rq9_generalizability/02_task_specific_methods.ipynb) · [Modality and task mix](rq9_generalizability/01_method_and_modality.ipynb) | Repeat across new tasks and vary the generation sample budget. |

<details>
<summary>What needs additional data?</summary>

| Question | Missing evidence |
|---|---|
| RQ1, RQ4 | Individual attempts with split and seed IDs to measure shortfall frequency and stability |
| RQ2 | Patient-level predictions to compare single-label and empty sets |
| RQ3 | Class and subgroup identities, counts and coverage to identify who is poorly covered |
| RQ5 | New training runs to separate differences between architectures from differences between checkpoints |
| RQ6 | Calibration class counts per draw, including failed attempts, to test the imbalance hypothesis |
| RQ7, RQ9 | Split membership to verify overlap, independent results for validation and the radiology export |
| RQ8 | Outcome timestamps, batch availability and the exact run commit to verify feasibility. Runtime and memory for cost comparisons. |

</details>

<details>
<summary>How to run and update the analysis</summary>

Use a Python 3.10+ Jupyter kernel with pandas and Matplotlib. Run any notebook from its folder or the repository root. The [comparison helpers](../../data/cpbench_comparisons.py) match recorded protocols and retain original row indices for contrasts. The [shared loader](../../data/cpbench_data.py) checks the [results CSV](../../data/healthcp_bench_results.csv).

After a new export, rerun the [inventory](../01_experiment_inventory/inventory.ipynb). Use the [interaction map](../01_experiment_inventory/interactions.ipynb) when a pattern suggests a two-factor comparison. Record the result and exceptions in the [journal](../03_research_journal.md), then update the evidence and next check in the relevant row.

Rerun `00_overview.ipynb` first in each affected folder. Keep the same comparison rules and check whether flagged cases changed. Add a numbered follow-up only for a distinct test. Use the [analysis plan](../analysis-plan.md) to decide when to move on.

</details>

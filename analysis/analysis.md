# CPBench exploratory analysis plan

This paper is a study of when conformal prediction works in healthcare, when it breaks down, and what it costs to make it reliable.

Experiments are still running. The immediate goal is to understand what the available results show, where comparisons are possible, and which patterns warrant further investigation. **Decide how to compare experiments now. Choose the paper’s central questions as the evidence develops.**

## Where research questions come from

Three things guide exploration. Conformal prediction theory tells us what a method promises. The experimental design tells us which factors we can vary independently. The decisions practitioners face tell us which differences matter.

For example, varying both the predictive model and the conformal method makes it possible to ask which choice matters more for prediction-set size. To answer that question, we need tasks where several models were each evaluated with the same methods under comparable conditions. If every model was evaluated on a different task, we cannot separate model differences from task differences.

Use the benchmark’s dimensions to organize the first pass. Keep several explanations open until we know which ones the data can distinguish.

## 1. Establish what we can compare

Reconcile the [benchmark inventory](./cpbench.md) with the [results CSV](./healthcp_bench_results.csv) and run records. Build a matrix of tasks by method, grouped by task family, and record which models were evaluated in each cell. Distinguish completed, partially failed, failed, pending and inapplicable experiments. Mark unexplained gaps as unknown.

For each comparison, specify **what changes and what stays fixed**. To compare conformal methods, match the dataset, task, model checkpoint, calibration and test splits, target level, shift scenario and calibration budget. To compare models, hold the conformal method fixed and vary the checkpoint. Check the protocol definitions against the actual runs.

Keep each original metric alongside its parsed mean, reported spread and sample count. Verify what `±` represents. Retain failed attempts in the denominator when reporting failure rates, and identify which performance summaries include only successful runs.

## 2. Explore from distributions to interactions

Start within a task family and a common protocol. Repeat the same analyses as new results arrive, recording the data version and number of eligible comparisons each time.

| Pass | What to examine | Useful first plot |
|---|---|---|
| Distributions | Typical values, spread, extreme results and missing metrics | Histograms by target level |
| Individual factors | How results change across methods, models, tasks or budgets when other conditions match | Paired dot plots or small multiples |
| Relationships | Whether smaller sets coincide with more empty predictions, or high overall coverage conceals poor class coverage | Scatterplots with one panel per task |
| Interactions | Whether a method’s advantage changes with the model, calibration budget or shift scenario | Lines showing paired differences across conditions |

Choose metrics that reflect each method’s guarantee. Pair classification coverage with set size, singleton rate and empty rate. Pair regression coverage with interval width in the same outcome units. For risk-control methods, identify the controlled loss and compare it with its stated limit. Check how censoring and abstention affect the denominators for survival and generation.

For a coverage target, calculate the signed gap as `100 × (observed coverage − target coverage)` in percentage points, using proportions as inputs. Keep shortfalls separate from excess coverage. Two runs at 85% and 95% average to a 90% target, yet one falls five points short. **The aggregate mean cannot tell us how often a method missed its target.** Use individual runs for that analysis.

Sort unusually large gaps and frequent failures to prioritize investigation. A method ranking becomes useful once we can specify a shared objective, comparable settings and the cost of falling short.

## 3. Turn observations into testable questions

Keep a dated research journal. Separate the measured pattern from its possible explanation, and record what evidence would change the interpretation.

### Worked example from the current results

In the [results explorer](../explorer/results.html), select classification with patient splits, 90% nominal coverage, eICU and the RNN. Compare threshold calibration with LABEL per class for 24-hour mortality prediction.

| Method | Overall coverage | Worst-class coverage | Mean labels returned |
|---|---:|---:|---:|
| Threshold | 89.97% | 6.77% | 0.976 |
| LABEL per class | 89.95% | 89.45% | 1.468 |

**Observation.** Overall coverage differed by only 0.02 percentage points. Per-class calibration increased reported worst-class coverage by 82.68 points and returned about 50% more labels on average.

**Candidate question.** Under what conditions does improving worst-class coverage require substantially larger prediction sets?

**Possible explanations.** Class imbalance, model quality and the number of calibration examples per class could each influence the trade-off. The table alone cannot distinguish them or identify which outcome received the lowest coverage.

**Next check.** Retrieve per-class counts and coverage. Compute paired changes in worst-class coverage and set size across comparable settings. Look for cases where coverage improves at little cost, then examine what distinguishes those cases. Check whether the pattern persists at other target levels.

Use the same journal format for unexpected failures. For example, the current results show more BBSE failures at small calibration budgets. Inspect exception logs and class counts before attributing the failures to missing classes.

## 4. Decide which findings belong in the paper

Prioritize a question when the answer could change a practical decision, the design supports a fair comparison, and the result adds something to prior work. Record exceptions and alternative explanations alongside the main pattern.

For a promising hypothesis, specify the comparison, outcome, exclusions, weighting and uncertainty analysis **before inspecting any results reserved for validation**. Check whether new runs reuse patients, sites or checkpoints. Repeated splits of the same cohort can show sensitivity to the split, but they provide limited evidence about generalization to a new site. Label findings developed and assessed on the same results as exploratory.

The benchmark itself may contribute reusable infrastructure, consistent evaluation protocols and a record of where methods succeed or fail. The empirical contribution will depend on which patterns survive scrutiny and what the literature already establishes.

## Next working session

1. Update the experiment matrix and identify the largest set of comparable runs.
2. Plot the distributions of reliability and efficiency within that set.
3. Record one recurring pattern, one exception and the evidence needed to distinguish plausible explanations.
4. Decide whether the next step is a data check, a targeted comparison or an additional experiment.

As the CSV changes, rebuild the explorer from the repository root with `python3 explorer/build_explorer.py`. Keep the journal and analysis steps reproducible so we can tell when new evidence changes an earlier conclusion.

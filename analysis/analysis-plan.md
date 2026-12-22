# CPBench exploratory analysis plan

This paper is a study of when conformal prediction works in healthcare, when it breaks down, and what it costs to make it reliable.

Experiments are still running. The immediate goal is to understand what the available results show, where comparisons are possible, and which patterns warrant further investigation. **Decide how to compare experiments now. Choose the paper’s central questions as the evidence develops.**

## Where research questions come from

Three things guide exploration. Conformal prediction (CP) theory tells us what a method promises. The experimental design tells us which factors we can vary independently. The decisions practitioners face tell us which differences matter.

Consider a team that wants smaller prediction sets while maintaining 90% coverage. Should it invest in a better predictive model, try a different CP method, or collect more calibration data? Each option suggests a comparison. The benchmark can help answer the question wherever the experiments let us change one factor while holding the others fixed.

A useful way to narrow the search is to follow a pattern until we find its limits. If one method usually produces smaller sets, look for tasks where the advantage disappears or reverses. Those exceptions can tell us when the choice matters and suggest what to investigate next.

## 1. Establish what we can compare

Run the [inventory notebook](01_experiment_inventory/inventory.ipynb) on the full [results CSV](../data/healthcp_bench_results.csv) after each export. Keep every task family, model, method, protocol and target level in this step.

The [task register](01_experiment_inventory/task_register.csv) links the [benchmark plan](docs/cpbench.md) to CSV identifiers. Mark a planned item **observed** when it matches at least one row and **not yet observed** otherwise. Review new identifiers after each export.

Keep planning notes and run outcomes separate. An item marked done may still be missing from the export, and an observed item may include failed runs. These counts cannot establish a benchmark-wide completion rate.

### Define the unit of comparison

One CSV row summarizes repeated attempts for a configuration. Several rows can share a trained model, a calibration sample or the same test patients. For each comparison, specify **what changes and what stays fixed**.

| Choice under study | Vary | Hold fixed |
|---|---|---|
| Conformal method | Score or calibration procedure | Dataset, task, checkpoint, splits, target and label access |
| Predictive model | Model and trained checkpoint | Dataset, task, evaluation patients, CP method and target |
| Calibration budget | Number of calibration patients | Calibration source, test cases, model, CP method and target |
| Distribution shift | Site, region, time or shift severity | Task definition, model, CP method, target and calibration policy |

Verify these conditions against the run records. If two models were evaluated on different tasks, their performance difference could reflect either choice. Report how many settings support each comparison and which settings drop out.

Preserve the original metric strings alongside parsed means, reported spreads and sample counts. Confirm what `±` represents. Keep failed attempts in the denominator for failure rates and identify metrics calculated only over successful runs.

### Measure overlap before choosing comparisons

For each factor, count how many settings contain at least two values when the other recorded fields match. For instance, a task with three models can support a model comparison only if at least two models share a method and protocol.

- **Shared settings** have at least two recorded values of the factor.
- **Screened settings** have at least two values with complete attempts, a recorded split and a reported α. This conservative screen leaves out some methods with different target definitions. Review those separately.
- **Metric availability** determines which screened pairs support a specific analysis. Use `support(required=...)` with the relevant metric names. Check run-level matching before making paired statistical claims.

Inspect the number of datasets, tasks and protocols behind each count. Repeated targets or shifts on one dataset can give a pair many shared settings but little evidence of generalization.

## 2. Explore from distributions to interactions

Use the [exploratory notebooks](02_exploratory_analysis/README.md) for focused comparisons. Choose the methods, tasks and targets here. For each selection, state the motivation, list exclusions and report how many matched settings remain. Check whether the pattern holds for other eligible comparisons.

Run the same sequence as new results arrive. Save the data version, filters and number of eligible comparisons with each figure. When a summary changes, check whether existing estimates changed or newly completed tasks altered the mix.

| Pass | What to examine | Useful first plot |
|---|---|---|
| Distributions | Typical values, spread, extreme results and missing metrics | Histograms by target level |
| Individual factors | How results change across methods, models or budgets within matched settings | Paired dot plots or small multiples |
| Relationships | Whether smaller sets coincide with more empty predictions, or high overall coverage conceals poor class coverage | Scatterplots with one panel per task |
| Interactions | Whether a method’s advantage changes with the model, calibration budget or shift scenario | Lines showing paired differences across conditions |

### Measure reliability and usefulness together

For a coverage target, calculate the signed gap as `100 × (observed coverage − target coverage)` in percentage points, using proportions as inputs. A negative gap indicates a shortfall. A positive gap indicates excess coverage. Small deviations can arise from finite samples, so inspect their magnitude and variability before interpreting them as evidence of a problem.

Two runs at 85% and 95% average to a 90% target, yet one falls five points short. **The aggregate mean cannot tell us how often a method missed its target.** With individual runs, report both the frequency and magnitude of shortfalls.

| Task family | Reliability measure | Read alongside |
|---|---|---|
| Classification | Overall, class-specific and subgroup coverage | Mean set size, singleton rate and empty rate |
| Regression | Interval coverage | Mean and median width in outcome units |
| Multilabel or segmentation | The loss the method controls, such as false-negative rate | Number of labels or predicted fraction, plus false discoveries |
| Survival | Miscoverage accounting for censoring | Magnitude of the lower bound |
| Generation | Admissibility under the stated evaluation policy | Abstention rate and samples drawn |

For methods that control risk, compare the specified loss with its limit. Check which cases enter the denominator, especially when outcomes are censored or a method abstains. Keep comparisons within compatible task families and units.

### Look for relationships worth explaining

- **Predictive performance and efficiency.** Within each task, plot model accuracy or AUROC against mean set size. Connect models evaluated with the same CP method. Does the association hold for each method?
- **Class prevalence and coverage.** Plot the least frequent class’s prevalence against its coverage. Retrieve class identities and counts first. The least frequent class and the worst-covered class may differ.
- **Calibration budget and stability.** Plot coverage gaps, variation across splits and failure rates against the number of calibration patients. A stable mean among successful runs can conceal frequent failures at small budgets.

Use rankings to locate unusual configurations or compare methods under a specific objective. For example, a team seeking compact sets might rank methods by set size among those meeting a stated coverage criterion. Report the criterion, eligible methods and empty-set rates. Check how the ranking changes when the team also requires class-wise coverage.

## 3. Turn observations into testable questions

Record patterns in the [research journal](03_research_journal.md) as they appear. Link each entry to the export and notebook, quantify the observation and describe a plausible alternative explanation. Specify what evidence would change the interpretation.

Keep null results and exceptions. Append dated updates when a check supports, weakens or contradicts a hypothesis. The journal is the record of findings. This plan describes how to investigate them.

## 4. Decide which findings belong in the paper

Prioritize questions that could change a practical decision, support a fair comparison and add something to prior work. For each candidate, write down the narrowest claim the evidence supports and the additional evidence needed to extend it.

Before inspecting any results reserved for validation, specify the comparison, outcome, exclusions, weighting and uncertainty analysis. Check for shared patients, sites and checkpoints. Repeated splits of one cohort help measure sensitivity to calibration sampling. Generalization to a new site requires evidence from other sites. Describe findings developed and assessed on the same results as exploratory.

The paper can make several kinds of contributions.

- **Benchmark design.** Reusable evaluation protocols and a clear account of which methods apply to each healthcare task.
- **Empirical findings.** Recurring patterns, their magnitude and the conditions under which they change or disappear.
- **Practical guidance.** Evidence that helps researchers choose a model, CP method or calibration budget for a stated objective.

Organize the eventual results section around the strongest supported claims. For each, show the comparison, quantify the difference, describe an exception and explain the practical consequence.

## Next working session

1. Reconcile new task IDs and investigate missing protocol fields.
2. Review the overlap tables and choose a comparison with a clear practical motivation.
3. Examine metric distributions, differences and exceptions across the eligible settings.
4. Record the observation and the next check in the journal.

As the CSV changes, rebuild the explorer from the repository root with `python3 explorer/build_explorer.py`.

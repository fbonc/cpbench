# CPBench

CPBench benchmarks conformal prediction methods across healthcare datasets, tasks, and models. Experiments are ongoing, so the current results are preliminary.

## Analysis

Start with the [analysis overview](analysis/analysis.md) for the nine research questions, current findings and open questions. The [analysis plan](analysis/analysis-plan.md) describes the comparison methods. The [benchmark inventory](docs/cpbench.md) describes the planned experiments, and the [results CSV](data/healthcp_bench_results.csv) contains the current export.

1. [Experiment inventory](analysis/01_experiment_inventory/inventory.ipynb) — check available results and use the [interaction map](analysis/01_experiment_inventory/interactions.ipynb) to find open comparisons.
2. [Research coverage tracker](analysis/02_exploratory_analysis/README.md) — find the notebooks and next check for each question.
3. [Research journal](analysis/03_research_journal.md) — record observations, competing explanations and follow-up checks.

## Results explorer

Open [explorer/results.html](explorer/results.html) locally in a browser to compare methods, inspect individual results, and export filtered data as CSV. No server is required.

After updating the results CSV, rebuild the explorer from the repository root using Python 3 and its standard library.

```bash
python3 explorer/build_explorer.py
```

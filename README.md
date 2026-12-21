# CPBench

CPBench benchmarks conformal prediction methods across healthcare datasets, tasks, and models. Experiments are ongoing, so the current results are preliminary.

## Analysis

The [analysis directory](analysis/) contains the [benchmark inventory](analysis/cpbench.md), [exploratory analysis plan](analysis/analysis.md), and [aggregated results](analysis/healthcp_bench_results.csv).

## Results explorer

Open [explorer/results.html](explorer/results.html) locally in a browser to compare methods, inspect individual results, and export filtered data as CSV. No server is required.

After updating the results CSV, rebuild the explorer from the repository root using Python 3 and its standard library.

```bash
python3 explorer/build_explorer.py
```

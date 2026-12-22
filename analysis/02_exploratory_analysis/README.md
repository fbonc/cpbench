# 02 · Exploratory analysis

Each notebook answers one question and runs independently. The numbers give a suggested reading order. Use the [experiment inventory](../01_experiment_inventory/inventory.ipynb) to check which configurations overlap before extending a comparison.

| Notebook | Starting question | Journal |
|---|---|---|
| [01 · Coverage and set size](01_coverage_and_set_size.ipynb) | How many additional labels accompany gains in worst-class coverage? | [O01](../03_research_journal.md#o01) |
| [02 · Models and methods](02_models_and_methods.ipynb) | Within a task, which choice makes a larger difference to set size? | [O02](../03_research_journal.md#o02) |
| [03 · Calibration budgets](03_calibration_budgets.ipynb) | How often do attempts fail at each budget and calibration source? | [O03](../03_research_journal.md#o03) |

## Running an analysis

Use a Python 3.10+ Jupyter kernel with pandas and Matplotlib. Open any notebook, adjust the settings near the top and run all cells. Each reads the [current CSV](../../data/healthcp_bench_results.csv) and prints a fingerprint of the input. Saved charts reflect the last execution.

## Adding a comparison

Use the next available number and a descriptive filename. State what varies, what stays fixed and which rows are excluded. Include a chart or table that shows exceptions as well as the overall pattern. Link the notebook here and record its interpretation in the [journal](../03_research_journal.md).

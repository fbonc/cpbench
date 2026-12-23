"""Shared CSV checks, metric parsing and notebook displays for CPBench."""

from html import escape
from itertools import combinations
from pathlib import Path

import pandas as pd
from IPython.display import HTML, display

HERE = Path(__file__).resolve().parent
CSV = HERE / "healthcp_bench_results.csv"
TASK = ["task_type", "dataset", "task"]
PROTOCOL = ["results_group", "suite", "alpha", "target_coverage", "split_or_shift",
            "calibrate_on", "calibration_budget_patients", "synthetic_shift"]
CONFIG = TASK + ["model", "method"] + PROTOCOL
COUNTS = ["n_runs", "n_ok", "n_failed"]
REFERENCE_ONLY = ("label_shift_oracle",)

TASK_NAMES = {
    "InHospitalMortality24hEICU": "eICU · Mortality 24h",
    "LengthOfStayPredictionMIMIC4": "MIMIC-IV · Length of stay",
    "MortalityPredictionMIMIC4": "MIMIC-IV · Mortality",
    "ReadmissionPredictionMIMIC4": "MIMIC-IV · Readmission",
    "ChestXray14BinaryClassification": "ChestX-ray14 · Binary",
    "COVID19CXRClassification": "COVID-19 · Radiography",
    "PTBXLHeartbeatMI": "PTB-XL · Heartbeat MI",
    "EEGEventsTUEV": "TUEV · Events",
    "EEGAbnormalTUAB": "TUAB · Abnormal EEG",
    "LengthOfStayPredictionMIMIC3": "MIMIC-III · Length of stay",
    "MortalityPredictionMIMIC3": "MIMIC-III · Mortality",
    "ReadmissionPredictionMIMIC3": "MIMIC-III · Readmission",
    "RSNAPneumoniaClassification": "RSNA · Pneumonia",
}


def load_results():
    df = pd.read_csv(CSV, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    for key in COUNTS + ["alpha", "target_coverage", "calibration_budget_patients"]:
        df[key] = pd.to_numeric(df[key].replace("", pd.NA), errors="raise")

    identifiers = TASK + ["model", "method", "suite", "results_group"]
    counts = df[COUNTS]
    issues = {
        "Missing identifier": df[identifiers].eq("").any(axis=1),
        "Duplicate configuration": df.duplicated(CONFIG, keep=False),
        "Invalid counts": (counts.isna() | counts.lt(0) | counts.mod(1).ne(0)).any(axis=1),
        "Inconsistent totals": df.n_runs.ne(df.n_ok + df.n_failed),
        "Inconsistent coverage target": df.target_coverage.notna() & (
            df.alpha.isna() | (df.target_coverage + df.alpha - 1).abs().gt(1e-9)),
    }
    for reason, mask in issues.items():
        if mask.any():
            raise ValueError(f"{reason} in {mask.sum()} rows, starting at index {df.index[mask][0]}")
    df["status"] = "complete"
    df.loc[df.n_failed.gt(0), "status"] = "partial"
    df.loc[df.n_ok.eq(0), "status"] = "failed"
    df.loc[df.n_runs.eq(0), "status"] = "unknown"
    return df


def parse_metric(series):
    number = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
    pattern = rf"^(?P<mean>{number})(?:\s*±\s*(?P<spread>{number}))?(?:\s*\(n=(?P<n>\d+)\))?$"
    values = series.str.strip()
    parts = values.str.extract(pattern)
    bad = values.ne("") & parts["mean"].isna()
    if bad.any():
        raise ValueError(f"Unexpected values in {series.name}: {values[bad].head().tolist()}")
    return parts.apply(pd.to_numeric, errors="raise").astype({"n": "Int64"})


def patient_results(alpha, metrics, campaigns=("main campaign",), *, references=False):
    """Patient-split candidates, including online methods. Opt in to oracle rows."""
    df = load_results()
    scope = df.loc[df.results_group.isin(campaigns) & df.task_type.eq("classification")
                   & df.split_or_shift.str.contains("PatientSplit", regex=False)
                   & df.target_coverage.notna()].copy()
    if alpha is not None:
        scope = scope.loc[scope.alpha.eq(alpha)].copy()
    if not references:
        scope = scope.loc[~scope.method.isin(REFERENCE_ONLY)].copy()
    for metric in metrics:
        scope[metric] = parse_metric(scope[metric])["mean"]
    return scope


def matched_grid(frame, factor, levels, metrics):
    """Match complete rows at every requested level, holding all other settings fixed."""
    fixed = [key for key in CONFIG if key != factor] + ["n_runs"]
    if factor == "target_coverage":
        fixed.remove("alpha")
    rows = frame.loc[frame.status.eq("complete") & frame[factor].isin(levels)]
    grid = rows.pivot(index=fixed, columns=factor, values=metrics)
    columns = pd.MultiIndex.from_product([metrics, levels], names=[None, factor])
    grid = grid.reindex(columns=columns).dropna()
    if grid.empty:
        raise ValueError(f"No complete matches for {factor} across {levels}")
    return grid


def show_table(frame, summary=None):
    html = frame.rename_axis(columns=None).to_html(
        index=False, border=0, na_rep="—", float_format=lambda x: f"{x:g}")
    if summary:
        html = f"<details><summary>{escape(summary)}</summary>{html}</details>"
    display(HTML(html))


def audit_plan(df):
    planned = pd.read_csv(HERE.parent / "analysis/01_experiment_inventory/task_register.csv", keep_default_na=False)
    item = ["area", "planned_item"]
    assert not planned.duplicated(item).any()
    assert planned.plan_line.between(1, len((HERE.parent / "docs/cpbench.md").read_text().splitlines())).all()
    observed = df.groupby(TASK + ["suite"]).size().rename("rows").reset_index()
    linked = planned.merge(observed, on=TASK)
    matches = linked.apply(lambda r: r.suite.endswith(r.suite_suffix), axis=1)
    matched = linked.loc[matches]
    audit = planned.join(matched.groupby(item).rows.sum(), on=item)
    audit["rows"] = audit.rows.fillna(0).astype(int)
    audit["observation"] = audit.rows.gt(0).map({True: "Observed", False: "Not yet observed"})
    ids = TASK + ["suite"]
    check = observed.merge(matched[ids].drop_duplicates(), on=ids, how="left", indicator=True)
    return audit, check.loc[check._merge.eq("left_only"), ids]


FACTORS = {
    "model": "Model", "method": "Method", "alpha": "α",
    "calibration_budget_patients": "Budget (patients)", "calibrate_on": "Calibration source",
    "shift_type": "Shift type", "shift_level": "Shift level", "synthetic_source": "Synthetic source",
}


def comparison_design(df, *, failures=False):
    """Normalize the recorded factors for one- and two-factor comparisons."""
    eligible = df.n_runs.gt(0) if failures else df.status.eq("complete")
    design = df.loc[eligible & df.split_or_shift.ne("") & df.alpha.notna(),
                    CONFIG + ["n_runs"]].copy()
    # Target coverage is derived from alpha when reported. Keep other target types separate.
    design["has_target"] = design.pop("target_coverage").notna()
    shift = design.pop("synthetic_shift")
    parts = shift.str.extract(r"^([a-z_]+)([+-]\d+(?:\.\d+)?)/(source|target)$")
    if (shift.ne("") & parts.isna().any(axis=1)).any():
        raise ValueError("Unrecognized synthetic shift. Check the export before matching.")
    design["shift_type"], design["shift_level"], design["synthetic_source"] = (
        parts[0], pd.to_numeric(parts[1]), parts[2])
    if design.duplicated().any():
        raise ValueError("Multiple rows map to the same comparison setting.")
    return design


def interaction_settings(design, first, second):
    """Find fixed settings with a complete 2 × 2 and retain a witness for each.

    Two different levels of the first factor must share at least two levels
    of the second. Extra or missing cells outside that rectangle are allowed.
    """
    if first == second or {first, second} - FACTORS.keys():
        raise ValueError("Choose two distinct experimental factors.")
    fixed = design.columns.drop([first, second]).tolist()
    rows = design.dropna(subset=[first, second])
    rows = rows.loc[rows[first].ne("") & rows[second].ne("")]
    if rows[first].nunique() > rows[second].nunique():
        first, second = second, first
    found = []
    for key, group in rows.groupby(fixed, dropna=False, sort=False):
        if len(group) < 4:
            continue
        # Store row IDs so every example can be traced to the unmodified export.
        levels = {}
        for idx, x, y in zip(group.index, group[first], group[second]):
            levels.setdefault(x, {})[y] = idx
        for a, b in combinations(levels, 2):
            shared = levels[a].keys() & levels[b].keys()
            if len(shared) >= 2:
                c, d = sorted(shared)[:2]
                ids = tuple(levels[x][y] for x in (a, b) for y in (c, d))
                found.append((*key, ids))
                break
    return pd.DataFrame(found, columns=[*fixed, "row_ids"])


def direct_groups(df):
    """One row per matched setting. Values and source indices have the same order."""
    design = comparison_design(df)
    groups = {}
    for factor in FACTORS:
        fixed = design.columns.drop(factor).tolist()
        valid = design[factor].notna() & design[factor].ne("")
        rows = design.loc[valid].sort_values(factor).assign(row_id=lambda x: x.index)
        grouped = rows.groupby(fixed, dropna=False, sort=False)
        matches = grouped.agg(choices=(factor, tuple), row_ids=("row_id", tuple)).reset_index()
        groups[factor] = matches.loc[matches.choices.map(len).ge(2)].reset_index(drop=True)
    return groups


def comparison_table(groups, factor):
    """Fold identical comparisons across fixed values only for complete Cartesian blocks."""
    def label(value):
        if pd.isna(value):
            return ""
        return f"{value:g}" if isinstance(value, (float, int)) else str(value)

    table = groups.drop(columns="row_ids").copy()
    table["choices"] = table.choices.map(lambda xs: ", ".join(map(label, xs)))
    # At each pass every other column, including previously folded lists, must match.
    for key in FACTORS:
        if key == factor:
            continue
        others = table.columns.drop(key).tolist()
        table = (table.sort_values(key).groupby(others, dropna=False, sort=False)[key]
                 .agg(lambda xs: ", ".join(map(label, xs))).reset_index())
    table = table.sort_values(["dataset", "task", "suite"])
    fields = [k for k in FACTORS if k != factor and table[k].ne("").any()]
    columns = ["dataset", "task", "suite", "choices", *fields]
    return table[columns].rename(columns={**FACTORS, "dataset": "Dataset", "task": "Task",
                                          "suite": "Suite", "choices": f"{FACTORS[factor]} options"})


def show_comparisons(groups, factor):
    if groups.empty:
        return
    table = comparison_table(groups, factor)
    options = table.columns[3]
    rows = []
    for record in table.to_dict("records"):
        setting = "<br>".join(escape(record[c]) for c in ("Dataset", "Task", "Suite"))
        controls = "<br>".join(f"<b>{escape(c)}</b> {escape(record[c])}"
                                for c in table.columns[4:] if record[c])
        rows.append([escape(record[options]), setting, controls])
    result = pd.DataFrame(rows, columns=[options, "Dataset / task / suite", "Hold fixed"])
    html = result.to_html(index=False, border=0, escape=False)
    title = f"{FACTORS[factor]} · {len(groups):,} matched settings"
    display(HTML(f'<details><summary>{escape(title)}</summary>'
                 f'<div style="max-height:32em;overflow:auto;overflow-wrap:anywhere">{html}</div></details>'))

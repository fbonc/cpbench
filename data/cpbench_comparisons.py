"""Within-protocol comparisons of CPBench configuration means."""

import pandas as pd

from cpbench_data import CONFIG, REFERENCE_ONLY, comparison_design, load_results, parse_metric

# Target information used by the classification suites. See RQ8 for source
# links and assumptions. Patient attributes and embeddings are separate inputs.
FIXED = "Fixed"
BATCH = "Unlabeled batch"
ONLINE = "Immediate feedback"
ORACLE = "Oracle"
ACCESS = {
    FIXED: ("naive_threshold", "naive_aps", "naive_margin", "naive_topk",
            "naive_raps", "naive_saps", "label", "label_per_class", "rc3p",
            "cluster", "neighborhood", "group_conditional_sex",
            "group_conditional_age_band", "group_conditional_race_ethnicity"),
    BATCH: ("covariate_kde", "covariate_kmm", "label_shift_bbse"),
    ONLINE: ("aci", "aci_ordered"),
    ORACLE: REFERENCE_ONLY,
}
METHOD_ACCESS = {method: group for group, methods in ACCESS.items() for method in methods}
PATIENT_CAMPAIGNS = ("main campaign", "extension")
SETTING = [key for key in CONFIG if key != "method"] + ["n_runs"]
ABSTAIN = ["singleton_rate", "empty_rate", "singleton_accuracy"]
QUALITY = ["accuracy", "ECE", "roc_auc_weighted_ovr"]


def classification(panel, extra=(), *, references=False, attempts=False):
    """Select rows with a recorded protocol and nominal coverage target.

    Set attempts=True only for availability and failure counts. Preserve raw row
    indices for tracing individual comparisons back to load_results().
    """
    df = load_results()
    target = df.task_type.eq("classification") & df.target_coverage.notna() & df.split_or_shift.ne("")
    primary = df.results_group.isin(PATIENT_CAMPAIGNS)
    patient = df.split_or_shift.str.contains("PatientSplit", regex=False)
    panels = {
        "patient": primary & patient,
        "real": primary & ~patient & df.calibrate_on.isin(["pool", "source"]),
        "budget": df.results_group.eq("calibration budget"),
        "synthetic": df.results_group.eq("synthetic shift"),
    }
    rows = df.loc[target & panels[panel]].copy()
    rows["access"] = rows.method.map(METHOD_ACCESS)
    if rows.access.isna().any():
        unknown = sorted(rows.loc[rows.access.isna(), "method"].unique())
        raise ValueError(f"Review information requirements for {unknown}")
    if not references:
        rows = rows.loc[~rows.method.isin(REFERENCE_ONLY)].copy()
    if not attempts:
        rows = rows.loc[rows.status.eq("complete")].copy()
    for col in dict.fromkeys(["coverage", "set_size", "worst_class_coverage", *extra]):
        parts = parse_metric(rows[col])
        rows[col] = parts["mean"]
        # A blank count is unreported. Only explicit short counts are flagged.
        if parts.n.notna().any() or col == "singleton_accuracy":
            rows[col + "_partial"] = parts.n.lt(rows.n_runs).fillna(False)
    rows["gap"] = (100 * (rows.coverage - rows.target_coverage)).round(6)
    rows["undercoverage"] = (-rows.gap).clip(lower=0)
    rows["abs_gap"] = rows.gap.abs()
    return rows


def available(rows, *, batch=False, feedback=False, ordered=False,
              groups=(), embeddings=False):
    """Select feasible strategies, assuming calibration data and model scores.

    groups lists available fields such as 'sex'. Embeddings enable neighborhood,
    clustering and covariate methods. Ordered ACI also requires feedback.
    """
    allowed = rows.access.eq(FIXED)
    if batch:
        allowed |= rows.access.eq(BATCH)
    if feedback:
        allowed |= rows.access.eq(ONLINE)
    if not ordered:
        allowed &= rows.method.ne("aci_ordered")
    if not embeddings:
        allowed &= ~rows.method.isin(["neighborhood", "cluster", "covariate_kde", "covariate_kmm"])
    group_method = rows.method.str.startswith("group_conditional_")
    allowed &= ~group_method | rows.method.isin(["group_conditional_" + g for g in groups])
    return rows.loc[allowed].copy()


def common_methods(rows):
    """Methods observed in every setting of the supplied panel."""
    support = rows.groupby("method").size()
    if rows.duplicated(SETTING + ["method"]).any():
        raise ValueError("More than one row per method and setting")
    return support.index[support.eq(len(rows[SETTING].drop_duplicates()))].tolist()


def pairs(rows, factor, metrics, keys=None):
    """Each unordered pair once, holding all other recorded factors fixed.

    The returned frame includes both original row IDs. Differences are b − a.
    """
    if keys is None:
        keys = [c for c in CONFIG + ["n_runs"] if c != factor]
        if factor in ("alpha", "target_coverage"):
            keys.remove("target_coverage" if factor == "alpha" else "alpha")
    frame = rows[[*keys, factor, *metrics]].dropna(subset=[factor, *metrics]).copy()
    if frame.duplicated([*keys, factor]).any():
        raise ValueError("Ambiguous contrast. Check the fixed columns.")
    frame["row"] = frame.index
    joined = frame.merge(frame, on=keys, suffixes=("_a", "_b"))
    joined = joined.loc[joined[factor + "_a"] < joined[factor + "_b"]].copy()
    for metric in metrics:
        joined[metric] = (joined[metric + "_b"] - joined[metric + "_a"]).round(8)
    return joined.reset_index(drop=True)


def rectangles(rows, first, second, metrics=("undercoverage", "set_size")):
    """All complete 2 × 2 contrasts in a single classification panel.

    For each first-factor pair, compare its signed differences at two levels
    of the second factor. No implicit averaging across missing cells.
    """
    design = comparison_design(rows)
    fixed = [c for c in design if c not in (first, second)]
    design = design.loc[design[first].notna() & design[second].notna()
                        & design[first].ne("") & design[second].ne("")].copy()
    design[list(metrics)] = rows[list(metrics)]
    diff = pairs(design, first, metrics, fixed + [second])
    keys = fixed + [first + "_a", first + "_b"]
    result = pairs(diff, second, metrics, keys)
    # The four original indices in first-factor order at each second-factor level.
    for suffix in ("a", "b"):
        ids = result.pop("row_" + suffix)
        for side in ("a", "b"):
            result["id_" + side + suffix] = diff.loc[ids, "row_" + side].to_numpy()
    return result


def reversals(frame, metric, margin=0):
    """Strict sign changes with both contrasts larger than margin."""
    a, b = frame[metric + "_a"], frame[metric + "_b"]
    return (a.lt(-margin) & b.gt(margin)) | (a.gt(margin) & b.lt(-margin))


def qualified(rows, *, tolerance=1, worst=None, empty=None):
    """Smallest sets among methods meeting illustrative percentage-point limits."""
    ok = rows.gap.ge(-tolerance) & ~rows.method.isin(REFERENCE_ONLY)
    if worst is not None:
        ok &= (rows.worst_class_coverage * 100).round(6).ge(worst)
    if empty is not None:
        ok &= (rows.empty_rate * 100).round(6).le(empty)
    kept = rows.loc[ok & rows.set_size.notna()].copy()
    best = kept.groupby(SETTING, dropna=False).set_size.transform("min")
    return kept.loc[kept.set_size.eq(best)]


def rank_links(rows, links, *, minimum=4):
    """Summarize within-setting Spearman coefficients, giving each setting one vote."""
    records = []
    for left, right in links:
        for key, group in rows.groupby(SETTING, dropna=False):
            values = group[[left, right]].dropna()
            if len(values) < minimum or values.nunique().min() < 2:
                continue
            rho = values.rank().corr().iloc[0, 1]
            records.append((*key, left, right, len(values), rho))
    return pd.DataFrame(records, columns=[*SETTING, "x", "y", "methods", "rho"])


def interaction_summary(rows, contrasts):
    """Count all rectangles and show the scale of differences in differences."""
    labels = {"model": "Model", "method": "Method", "alpha": "Target",
              "calibration_budget_patients": "Budget", "calibrate_on": "Calibration",
              "shift_type": "Family", "shift_level": "Level", "synthetic_source": "Source"}
    records = []
    for a, b in contrasts:
        grid = rectangles(rows, a, b)
        records.append([f"{labels[a]} × {labels[b]}", len(grid),
                        grid.undercoverage.abs().median(), grid.undercoverage.abs().quantile(.9),
                        reversals(grid, "undercoverage").sum(), reversals(grid, "undercoverage", 1).sum(),
                        grid.set_size.abs().median(), reversals(grid, "set_size", .01).sum()])
    return pd.DataFrame(records, columns=["Contrast", "Grids", "Median pp", "90th pp",
                                          "Flips", "Both >1 pp", "Median labels", "Flips >0.01"]).round(3)

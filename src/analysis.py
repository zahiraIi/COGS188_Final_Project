"""Metrics aggregation, paired bootstrap CI, and summary tables (Task 6).

Usage:
    from src.analysis import load_results, summarize, paired_bootstrap, hypothesis_grid
"""
import numpy as np
import pandas as pd


def load_results(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["map_type"] = df["condition"].str[0].map({"F": "Fixed", "V": "Varied"})
    df["sensor"] = df["condition"].str[2].map({"C": "Clean", "N": "Noisy"})
    return df


def summarize(df: pd.DataFrame, group_cols=None) -> pd.DataFrame:
    if group_cols is None:
        group_cols = ["condition", "noise"]
    agg = df.groupby(group_cols).agg(
        arrival_rate=("arrive_dest", "mean"),
        crash_rate=("crash_vehicle", lambda x: x.astype(bool).mean()),
        mean_reward=("reward", "mean"),
        std_reward=("reward", "std"),
        mean_route=("route_completion", "mean"),
        std_route=("route_completion", "std"),
        n=("reward", "count"),
    ).reset_index()
    return agg


def paired_bootstrap(a: np.ndarray, b: np.ndarray, n_boot: int = 10000,
                     seed: int = 42) -> dict:
    """Paired bootstrap test: is mean(a) > mean(b)?

    Returns observed difference, 95% CI, and p-value (one-sided).
    """
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    assert len(a) == len(b), "arrays must be same length for paired test"
    diff = a - b
    obs = diff.mean()
    rng = np.random.default_rng(seed)
    boot_means = np.array([
        rng.choice(diff, size=len(diff), replace=True).mean()
        for _ in range(n_boot)
    ])
    ci_lo, ci_hi = np.percentile(boot_means, [2.5, 97.5])
    p_value = (boot_means <= 0).mean()
    return {"obs_diff": obs, "ci_lo": ci_lo, "ci_hi": ci_hi,
            "p_value": p_value, "n": len(a)}


def hypothesis_grid(df: pd.DataFrame) -> list[dict]:
    """Run the three planned hypotheses across noise levels.

    H1: Varied > Fixed (generalization)
    H2: Noisy > Clean under novel noise (robustness)
    H3: Varied+Noisy > Fixed+Clean (combined)
    """
    results = []
    for noise in sorted(df["noise"].unique()):
        sub = df[df["noise"] == noise]
        scenarios = sorted(sub["scenario"].unique())

        for hyp_name, cond_a, cond_b in [
            ("H1: Varied > Fixed", ["V-C", "V-N"], ["F-C", "F-N"]),
            ("H2: Noisy > Clean", ["F-N", "V-N"], ["F-C", "V-C"]),
            ("H3: V-N > F-C", ["V-N"], ["F-C"]),
        ]:
            a_df = sub[sub["condition"].isin(cond_a)]
            b_df = sub[sub["condition"].isin(cond_b)]
            a_vals = a_df.groupby("scenario")["route_completion"].mean().reindex(scenarios).fillna(0).values
            b_vals = b_df.groupby("scenario")["route_completion"].mean().reindex(scenarios).fillna(0).values

            test = paired_bootstrap(a_vals, b_vals)
            results.append({
                "hypothesis": hyp_name,
                "noise": noise,
                "metric": "route_completion",
                **test,
            })
    return results

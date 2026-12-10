"""Deterministic paired evaluation of trained PPO models (Task 5).

Runs each model on the same 50 test scenarios × 4 noise levels (L0-L3),
using deterministic actions so results are reproducible. Noise RNG is
seeded per-scenario so every model sees identical sensor corruption.

Usage:
    python scripts/eval.py --models-dir results/final/lr_0.0003 --out results/eval_results.csv
"""
import argparse
import csv
import os
import sys
import time
from pathlib import Path

import numpy as np
from stable_baselines3 import PPO

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.envs import SPLITS, make_env  # noqa: E402
from src.noise_wrapper import NOISE_LEVELS  # noqa: E402

NOISE_KEYS = list(NOISE_LEVELS.keys())
METRIC_KEYS = [
    "arrive_dest", "crash_vehicle", "crash_object", "out_of_road",
    "max_step", "route_completion", "velocity", "cost",
]


def evaluate_episode(model, env, scenario_seed: int) -> dict:
    obs, _ = env.reset(seed=scenario_seed)
    total_reward = 0.0
    steps = 0
    info = {}
    while True:
        action, _ = model.predict(obs, deterministic=True)
        obs, reward, terminated, truncated, info = env.step(action)
        total_reward += reward
        steps += 1
        if terminated or truncated:
            break
    result = {"reward": total_reward, "steps": steps}
    for k in METRIC_KEYS:
        result[k] = info.get(k, 0)
    return result


def evaluate_model(model_path: str, split: str = "test") -> list[dict]:
    model = PPO.load(model_path, device="cpu")
    start, num = SPLITS[split]
    rows = []
    for noise in NOISE_KEYS:
        env = make_env(split, noise_level=noise)
        try:
            for scenario in range(start, start + num):
                result = evaluate_episode(model, env, scenario)
                result["noise"] = noise
                result["scenario"] = scenario
                rows.append(result)
        finally:
            env.close()
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--models-dir", required=True,
                        help="Parent dir with <COND>_seed<S>/final_model.zip subdirs")
    parser.add_argument("--out", default="results/eval_results.csv")
    parser.add_argument("--split", default="test")
    args = parser.parse_args()

    models_dir = Path(args.models_dir)
    model_dirs = sorted(d for d in models_dir.iterdir()
                        if d.is_dir() and ((d / "best_model.zip").exists()
                                           or (d / "final_model.zip").exists()))
    if not model_dirs:
        print(f"No final_model.zip found under {models_dir}")
        sys.exit(1)

    fieldnames = ["condition", "seed", "noise", "scenario",
                  "reward", "steps"] + METRIC_KEYS
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    out_path = args.out
    all_rows = []

    for md in model_dirs:
        name = md.name
        parts = name.split("_seed")
        condition = parts[0]
        seed = int(parts[1])
        best = md / "best_model.zip"
        model_path = str(md / "best_model") if best.exists() else str(md / "final_model")
        print(f"Evaluating {name} ({condition}, seed {seed})...")
        t0 = time.time()
        rows = evaluate_model(model_path, args.split)
        elapsed = time.time() - t0
        for r in rows:
            r["condition"] = condition
            r["seed"] = seed
        all_rows.extend(rows)
        n_arrive = sum(1 for r in rows if r.get("arrive_dest"))
        total = len(rows)
        print(f"  {n_arrive}/{total} arrivals, {elapsed:.1f}s")

    with open(out_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_rows)
    print(f"\nResults saved to {out_path} ({len(all_rows)} rows)")


if __name__ == "__main__":
    main()

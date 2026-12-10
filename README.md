# Learning to Drive Under Sensor Noise

**COGS 188 · UC San Diego · Fall 2026**
**Zahir Ali · Yasir Rizvi · Muhammad Omer**

We train PPO driving agents in [MetaDrive](https://github.com/metadriverse/metadrive) and ask: does training on diverse maps and noisy LiDAR make policies more robust on roads they've never seen?

## The Experiment

```
                        Clean Training    Noisy Training (L0–L2)
                       ┌───────────────┬───────────────────────┐
   5 training maps     │     F-C       │        F-N            │
                       ├───────────────┼───────────────────────┤
  50 training maps     │     V-C       │        V-N            │
                       └───────────────┴───────────────────────┘
                        
  Tested on: 50 held-out maps × 4 noise levels (L0 clean → L3 severe)
  L3 is never seen during training
```

Each agent observes 259 values (240 LiDAR beams + ego state + navigation) and outputs continuous steering and throttle. Our noise wrapper corrupts LiDAR with Gaussian noise, range clipping, and beam dropout at four severity levels.

## Results

Route completion (%) on 50 held-out test scenarios:

```
              L0 (clean)   L1 (mild)   L2 (moderate)   L3 (severe)
           ┌────────────┬───────────┬───────────────┬─────────────┐
  F-C      │   31.7     │   29.7    │     30.4      │    28.8     │
  F-N      │   31.9     │   31.2    │     30.6      │    28.6     │
  V-C      │   35.2     │   35.0    │     32.8      │    33.0     │
  V-N      │   35.6 ★   │   36.1 ★  │     33.9 ★    │    32.1 ★   │
           └────────────┴───────────┴───────────────┴─────────────┘
  ★ = best condition at that noise level
```

**H1 — Map diversity helps (p < 0.01 at all noise levels).** Varied-map agents consistently outperform fixed-map agents, replicating MetaDrive's original finding.

**H2 — Noise training alone doesn't help (not significant).** Adding LiDAR noise during training did not measurably improve robustness.

**H3 — Combined benefit is real (p < 0.03 at all noise levels).** V-N outperforms the F-C baseline everywhere, but the effect is driven primarily by map diversity.

## Demo Videos

Top-down recordings of trained agents on test scenario 7. The best model (V-N, varied maps + noise training) vs the baseline (F-C, fixed maps + clean training), under clean and severe LiDAR noise:

| | Clean LiDAR (L0) | Severe Noise (L3) |
|---|---|---|
| **V-N** (best) | [V-N_test7_L0.mp4](demos/V-N_test7_L0.mp4) | [V-N_test7_L3.mp4](demos/V-N_test7_L3.mp4) |
| **F-C** (baseline) | [F-C_test7_L0.mp4](demos/F-C_test7_L0.mp4) | [F-C_test7_L3.mp4](demos/F-C_test7_L3.mp4) |

> To view: clone the repo and open the files, or download from GitHub. Additional demos in [`demos/`](demos/).

## Setup

Requires **Python 3.11** (MetaDrive doesn't support 3.12+).

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Verify:
```bash
python -c "from metadrive.envs import MetaDriveEnv; e=MetaDriveEnv(dict(use_render=False)); o,_=e.reset(); print(o.shape); e.close()"
# Should print (259,)
```

## Reproducing

**Train a model:**
```bash
python scripts/train.py --condition V-N --seed 42 --lr 0.0003 --timesteps 3000000 --n-envs 8
```

**Evaluate all models:**
```bash
python scripts/eval.py --models-dir results/final/lr_0.0003 --out results/eval_results.csv
```

**Run analysis:**
```python
from src.analysis import load_results, summarize, hypothesis_grid
df = load_results("results/eval_results.csv")
print(summarize(df))
print(hypothesis_grid(df))
```

**Record a demo video:**
```bash
python scripts/record.py --model results/final/lr_0.0003/V-N_seed42/best_model.zip --scenario 7 --noise L0 --out demos/demo.mp4
```

Trained models are available as [GitHub Releases](https://github.com/zahiraIi/COGS188_Final_Project/releases).

## Repository Structure

```
src/
  envs.py              Environment config, scenario splits, make_env factory
  noise_wrapper.py     LiDAR corruption model (L0–L3)
  analysis.py          Metrics, paired bootstrap, hypothesis tests
scripts/
  train.py             PPO training with checkpoint/resume
  eval.py              Deterministic paired evaluation
  record.py            Top-down demo video recorder
  sweep.py             Learning-rate sweep
results/
  eval_results.csv     Full evaluation (1,600 episodes)
  RESULTS_SUMMARY.md   Key findings and interpretation
  final/lr_0.0003/     Model configs and training summaries
tests/                 Unit tests (pytest)
docs/                  Experiment design and build plan
FinalProject_YourGroupNameHere.ipynb   Final report
```

## References

1. Li et al. (2022). [MetaDrive: Composing Diverse Driving Scenarios for Generalizable RL](https://arxiv.org/abs/2109.12674). *IEEE TPAMI*.
2. Schulman et al. (2017). [Proximal Policy Optimization Algorithms](https://arxiv.org/abs/1707.06347).
3. Raffin et al. (2021). [Stable-Baselines3](https://jmlr.org/papers/v22/20-1364.html). *JMLR*.

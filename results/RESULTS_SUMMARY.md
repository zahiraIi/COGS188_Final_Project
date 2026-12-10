# Results Summary

Generated Dec 9, 2026. Use `src/analysis.py` to reproduce from `results/eval_results.csv`.

## Project motivation

This project was inspired by a class discussion about autonomous vehicles failing in
adverse conditions — specifically the flood problem raised by Professor in lecture.
Real-world incidents in 2026 (Waymo's flood recall, Zoox's smoke recall, Tesla's FSD
visibility investigation) showed that sensor degradation is a critical unsolved problem
for self-driving systems. We asked: can we train RL driving agents that are more robust
to degraded sensors by exposing them to noise during training? And does training on
diverse road layouts help? The Background section of the notebook covers these
motivating incidents in detail.

## Compute journey

Initial training (1M steps) was done on UCSD's DSMLP cluster, but the models were
severely undertrained (0% arrival, ~2% route completion). Retraining to 3M steps on
DSMLP failed due to OOM kills (16 GB memory limit couldn't handle 8 parallel MetaDrive
environments). We rented a vast.ai CPU instance (72 cores, 251 GB RAM, Tesla T4,
$0.139/hr) and retrained all 8 models to 3M steps there. Total cloud cost was under
$2.00. MetaDrive is CPU-bound (small MLP policy), so the GPU was not utilized —
any multi-core CPU instance would have worked.

## Best checkpoint per model

Training to 3M steps caused **policy collapse** (constant full-throttle, no steering)
in most models. We evaluated checkpoints at 500k, 1M, 1.5M, 2M, 2.5M, and 3M steps
on 10 test scenarios and selected the best per model.

### Checkpoint progression (V-C_seed123, route completion on 10 test scenarios)

| Checkpoint | Avg Route Completion | Behavior |
|---|---|---|
| 500k | 33.4% | Crashes frequently (learning to steer) |
| 1M | 35.7% | Crashes (slightly better) |
| **1.5M** | **50.1%** | Best — crashes but gets much further (up to 86%) |
| 2M | ~35% | Starting to degrade |
| 2.5M | ~35% | Continued degradation |
| 3M | 1.9% | **Policy collapsed** — full throttle, no steering |

### Selected best checkpoints

| Model | Best Checkpoint | Route Completion (L0, 10 scenarios) |
|---|---|---|
| F-C_seed42 | 1.5M steps | 40.1% |
| F-C_seed123 | 2.5M steps | 35.4% |
| F-N_seed42 | 2.0M steps | 40.0% |
| F-N_seed123 | 1.5M steps | 43.7% |
| V-C_seed42 | 2.5M steps | 43.5% |
| V-C_seed123 | 1.5M steps | 50.1% |
| V-N_seed42 | 1.5M steps | 48.4% |
| V-N_seed123 | 1.5M steps | 46.6% |

## Full evaluation results (50 test scenarios × 4 noise levels)

Route completion (mean) by condition and noise level:

| Condition | L0 | L1 | L2 | L3 |
|---|---|---|---|---|
| F-C | 31.7% | 29.7% | 30.4% | 28.8% |
| F-N | 31.9% | 31.2% | 30.6% | 28.6% |
| V-C | 35.2% | 35.0% | 32.8% | 33.0% |
| **V-N** | **35.6%** | **36.1%** | **33.9%** | **32.1%** |

Arrival rate: 0–2% across all conditions (effectively zero). Route completion is
the primary metric.

## Hypothesis tests (paired bootstrap, 10k resamples)

| Hypothesis | Noise | Diff | 95% CI | p-value | Verdict |
|---|---|---|---|---|---|
| H1: Varied > Fixed | L0 | +0.036 | [0.006, 0.067] | 0.009 | **Supported** |
| H1: Varied > Fixed | L1 | +0.051 | [0.025, 0.084] | 0.000 | **Supported** |
| H1: Varied > Fixed | L2 | +0.029 | [0.008, 0.053] | 0.003 | **Supported** |
| H1: Varied > Fixed | L3 | +0.038 | [0.015, 0.062] | 0.001 | **Supported** |
| H2: Noisy > Clean | L0 | +0.003 | [-0.015, 0.022] | 0.373 | Not significant |
| H2: Noisy > Clean | L1 | +0.013 | [-0.007, 0.034] | 0.111 | Not significant |
| H2: Noisy > Clean | L2 | +0.007 | [-0.014, 0.029] | 0.282 | Not significant |
| H2: Noisy > Clean | L3 | -0.005 | [-0.021, 0.012] | 0.715 | Not significant |
| H3: V-N > F-C | L0 | +0.039 | [0.000, 0.080] | 0.025 | **Supported** |
| H3: V-N > F-C | L1 | +0.064 | [0.027, 0.103] | 0.000 | **Supported** |
| H3: V-N > F-C | L2 | +0.035 | [0.001, 0.072] | 0.021 | **Supported** |
| H3: V-N > F-C | L3 | +0.034 | [0.007, 0.060] | 0.005 | **Supported** |

## Figures to create in the notebook

Muhammad: add code cells using matplotlib/seaborn to generate these visualizations
inline in the Results section. Use `results/eval_results.csv` as the data source.

1. **Bar chart (RQ1):** Route completion by condition at L0, grouped by map type
   (Fixed vs Varied), with error bars across seeds. Shows H1 clearly.

2. **Line plot (RQ2/RQ3):** Route completion vs noise level (L0→L3), one line per
   condition (F-C, F-N, V-C, V-N). The key figure — shows how each condition
   degrades under increasing noise. V-N should stay highest.

3. **Stacked bar or pie (failure modes):** Breakdown of episode outcomes
   (out_of_road, crash_vehicle, crash_object, max_step, arrive_dest) per condition.
   Shows what the agent is doing wrong.

4. **Heatmap (optional):** Route completion as a 4×4 grid (conditions × noise levels),
   color-coded. Quick visual summary of the entire experiment.

5. **Checkpoint progression (optional):** Route completion vs training steps for
   V-C_seed123 showing the rise-then-collapse pattern (data in this file above).
   Illustrates the policy collapse finding.

Example code for figure 2:
```python
import matplotlib.pyplot as plt
import seaborn as sns
from src.analysis import load_results

df = load_results("results/eval_results.csv")
avg = df.groupby(["condition", "noise"])["route_completion"].mean().reset_index()

plt.figure(figsize=(8, 5))
for cond in ["F-C", "F-N", "V-C", "V-N"]:
    sub = avg[avg["condition"] == cond]
    plt.plot(sub["noise"], sub["route_completion"], marker="o", label=cond)
plt.xlabel("Noise Level")
plt.ylabel("Mean Route Completion")
plt.title("Route Completion vs LiDAR Noise Level")
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()
```

## Interpretation

1. **Map diversity matters (H1 supported).** Varied-map agents (V-C, V-N) outperform
   fixed-map agents (F-C, F-N) at every noise level. This replicates MetaDrive's
   original finding (Fig. 8) in our setup.

2. **Noise training alone doesn't help (H2 not significant).** F-N ≈ F-C and V-N ≈ V-C.
   Training with noisy LiDAR did not measurably improve robustness. The noise levels
   during training (L0–L2) may have been too mild, or the policy may have learned to
   ignore the corrupted beams rather than adapt to them.

3. **Combined benefit is real (H3 supported).** V-N > F-C at all noise levels, meaning
   the combination of varied maps + noise training outperforms the baseline. But this
   is driven primarily by map diversity, not noise augmentation.

4. **Policy collapse is a major limitation.** PPO's policy collapsed between 1.5M and
   3M steps in most runs — the agent outputs constant full-throttle with no steering.
   This is a known instability in PPO with continuous actions. Best-checkpoint
   selection was necessary.

5. **Environment is very hard.** With accident_prob=0.8, even the best models achieve
   only ~36% route completion and near-zero arrival rate. The models learn partial
   driving behavior but not complete route navigation.

## What we could have done better

1. **Reward shaping.** MetaDrive's default reward doesn't penalize slow driving or
   reward lane-keeping strongly enough. A shaped reward with a speed bonus and
   progress-per-step incentive could have prevented the "do nothing" local optimum.

2. **Entropy bonus / learning rate decay.** The policy collapse could have been
   mitigated with a higher entropy coefficient to maintain exploration, or a decaying
   learning rate schedule instead of a constant lr=0.0003.

3. **More seeds.** Only 2 seeds per condition gave limited statistical power. 5–10
   seeds would have tightened confidence intervals and made H2 testable.

4. **Curriculum training.** Starting with easy scenarios (low traffic, no accidents)
   and gradually increasing difficulty could have produced stronger base policies
   before exposing them to noise.

5. **Hyperparameter tuning beyond LR.** We only swept learning rate. Tuning
   n_steps, batch_size, GAE lambda, or the network architecture (deeper/wider MLP,
   or LSTM for temporal reasoning) could have improved performance.

6. **Longer, stable training.** With proper entropy and LR schedules, training to
   5–10M steps without collapse could have yielded much better policies.

## Future scope and iterations

This project was fundamentally about understanding how autonomous vehicle software
works and is trained — getting hands-on with the RL training loop, sensor models,
and evaluation methodology from the ground up. Here's where we'd take it next:

1. **3D simulator with camera input.** We used MetaDrive's top-down LiDAR
   representation. The natural next step is a 3D simulator (CARLA, MetaDrive's 3D
   mode, or NVIDIA's Isaac Sim) with camera/RGB input, which is closer to how
   production AV systems actually perceive the world. This would let us test whether
   noise robustness findings transfer to vision-based policies.

2. **The flood problem.** The original motivation from class — autonomous vehicles
   encountering flooded roads. Our noise model simulates sensor degradation, but
   floods are a decision problem: the car sees the water but doesn't know if it's
   passable. Future work could model this explicitly: a hazard detection module that
   classifies road conditions (dry / wet / flooded / impassable) and a policy that
   decides whether to proceed, slow down, or reroute. This connects to Waymo's
   actual recall — their cars detected floods but couldn't stop in time.

3. **Sim-to-real transfer.** Train in simulation with domain randomization (varying
   road textures, lighting, weather), then test on real-world driving datasets
   (nuScenes, Waymo Open) to see if the robustness transfers. This is the bridge
   between our academic experiment and actual AV deployment.

4. **Multi-sensor fusion.** Real AVs don't rely on LiDAR alone. Combining LiDAR +
   camera + radar with a fusion model, then corrupting individual sensors during
   training, would test whether sensor dropout (like the neural network dropout
   technique) produces policies that gracefully degrade when one sensor fails.

5. **Adversarial robustness.** Instead of random noise, train against a learned
   adversary (SA-MDP framework) that finds the worst-case sensor corruption.
   This would give stronger robustness guarantees than our uniform random noise.

6. **Real-time decision-making under uncertainty.** Extend beyond "drive to
   destination" to include real-time risk assessment: should the car pull over in
   heavy rain? Slow down in fog? This is the broader AV safety question our project
   scratches the surface of.

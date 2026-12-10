# Results Summary

Generated Dec 9, 2026. Use `src/analysis.py` to reproduce from `results/eval_results.csv`.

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

# Roadmap and status

**Deadline: Tue Dec 9, 2026, 11:59 p.m. Pacific.**

## Current status (Dec 9)

### Done
- [x] Environment setup, observation exploration (Zahir)
- [x] `src/envs.py`: config, splits, `make_env` (Zahir)
- [x] `src/noise_wrapper.py`: LiDAR corruption (Zahir)
- [x] `scripts/train.py`: PPO training with checkpoint/resume (Yasir)
- [x] `scripts/eval.py`: deterministic paired evaluator (Zahir)
- [x] `src/analysis.py`: metrics, paired bootstrap, hypothesis grid (Zahir)
- [x] `scripts/record.py`: top-down demo video recorder (Zahir)
- [x] LR sweep: selected lr=0.0003 (Yasir)
- [x] 8 final training runs (4 conditions × 2 seeds) trained to 3M steps on vast.ai
- [x] Best-checkpoint selection (1.5M–2.5M steps; 3M models collapsed)
- [x] Notebook: Background, Problem Statement (Zahir)
- [x] Notebook: Data, Proposed Solution (Yasir, updated by Zahir)
- [x] Full evaluation: 8 models × 4 noise levels × 50 test scenarios (`results/eval_results.csv`, 1,600 rows)

### TODO — Muhammad (Dubai)
- [x] Download `results/eval_results.csv` from vast.ai (already in repo)
- [ ] Download `models_best.tar.gz` from vast.ai, extract best_model.zip files (not needed for the report; only for re-running eval or recording videos)
- [x] Fill **Evaluation Metrics** (cell-7) — define all metrics, explain bootstrap test
- [x] Fill **Results** (cells 8–14) — load CSV, produce tables and figures
  - [x] Environment and setup check
  - [x] Model selection: LR sweep
  - [x] Learning curves (or checkpoint progression showing collapse)
  - [x] RQ1: map diversity on clean held-out maps
  - [x] RQ2 and RQ3: robustness to LiDAR noise
  - [x] Failure examples
- [x] Add code cells that use `src/analysis.py` helpers

### TODO — All
- [x] Fill **Discussion** (cell-15): interpretation, limitations, future work, ethics, conclusion
- [x] Write **Abstract** (cell-2) — last, once Results exist
- [x] Delete all `> Writing notes` blocks
- [x] Rename notebook from `YourGroupNameHere` (now `FinalProject_Ali_Rizvi_Omer.ipynb`)
- [ ] Final review and submit

## Key findings

Final evaluation (50 test maps, mean route completion; see RESULTS_SUMMARY.md):

| Condition | L0 | L3 |
|---|---|---|
| F-C (Fixed, Clean) | 31.7% | 28.8% |
| F-N (Fixed, Noisy) | 31.9% | 28.6% |
| V-C (Varied, Clean) | 35.2% | 33.0% |
| V-N (Varied, Noisy) | 35.6% | 32.1% |

- **V-N is best** — noise-augmented training on diverse maps generalizes best
- **Policy collapse after ~1.5M steps** — PPO instability, best-checkpoint selection needed
- **No model achieves reliable arrival** — route completion is the primary metric
- Environment is genuinely hard: `accident_prob=0.8` with dense traffic
- H1 (varied > fixed) supported in the pooled test at every noise level; the planned V-C − F-C contrast at L0 alone is borderline (p = 0.059)
- H2 (noise training improves robustness) not supported; H3 (V-N > F-C) supported but driven by map diversity
- Open question: `results/final/lr_0.0003/V-C_seed42/summary.json` records a 1M-step run, but its best checkpoint is listed at 2.5M; check the vast.ai logs

## Report sections

| Section | Owner |
|---|---|
| Abstract | Zahir |
| Background, Problem Statement | Zahir |
| Data, Proposed Solution | Yasir |
| Evaluation Metrics, Results | Muhammad |
| Discussion | All |

## Files

```
scripts/
  train.py          # PPO training with checkpoint/resume
  eval.py           # Deterministic paired evaluation
  record.py         # Top-down demo video recording
  sweep.py          # LR sweep runner
src/
  envs.py           # Environment config, splits, make_env
  noise_wrapper.py  # LiDAR corruption model
  analysis.py       # Metrics, bootstrap, hypothesis tests
results/
  eval_results.csv  # Full evaluation (from vast.ai, 1600 rows)
  final/lr_0.0003/  # 8 model directories with best_model.zip, config.json, summary.json
```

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
- [x] Full evaluation running: 8 models × 4 noise levels × 50 test scenarios

### TODO — Muhammad (Dubai)
- [ ] Download `results/eval_results.csv` from vast.ai
- [ ] Download `models_best.tar.gz` from vast.ai, extract best_model.zip files
- [ ] Fill **Evaluation Metrics** (cell-7) — define all metrics, explain bootstrap test
- [ ] Fill **Results** (cells 8–14) — load CSV, produce tables and figures
  - [ ] Environment and setup check
  - [ ] Model selection: LR sweep
  - [ ] Learning curves (or checkpoint progression showing collapse)
  - [ ] RQ1: map diversity on clean held-out maps
  - [ ] RQ2 and RQ3: robustness to LiDAR noise
  - [ ] Failure examples
- [ ] Add code cells that use `src/analysis.py` helpers

### TODO — All
- [ ] Fill **Discussion** (cell-15): interpretation, limitations, future work, ethics, conclusion
- [ ] Write **Abstract** (cell-2) — last, once Results exist
- [ ] Delete all `> Writing notes` blocks
- [ ] Rename notebook from `YourGroupNameHere`
- [ ] Final review and submit

## Key findings

| Condition | Avg Route Completion (L0) |
|---|---|
| F-C (Fixed, Clean) | ~37% |
| F-N (Fixed, Noisy) | ~42% |
| V-C (Varied, Clean) | ~47% |
| V-N (Varied, Noisy) | ~48% |

- **V-N is best** — noise-augmented training on diverse maps generalizes best
- **Policy collapse after ~1.5M steps** — PPO instability, best-checkpoint selection needed
- **No model achieves reliable arrival** — route completion is the primary metric
- Environment is genuinely hard: `accident_prob=0.8` with dense traffic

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

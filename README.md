# Round Budget

A six-position sampling bench that keeps conditional prediction error and calibration cost visible.

Alongside [Optimal Inference Schedules for Masked Diffusion Models](https://arxiv.org/abs/2511.04647v2), by Sitan Chen, Kevin Cong and Jerry Li, this project tests a finite-calibration schedule planner against a simple schedule family tuned on the same observations. It uses 32 authored six-bit distributions and controlled smoothing errors, not neural language models.

The primary reduction in population expected forward KL is **0.0049594471 nats**, with conditional case-bootstrap interval **[0.0014577125, 0.0096493718]**; 15 case wins, 4 losses, 13 ties. The noisy-parity family has a small average regression. See [FINDINGS.md](FINDINGS.md) for all methods and costs. This is not a measured latency or language-quality result.

[Website](https://harsh23kashyap.github.io/round-budget/) · [Protocol](PROTOCOL.md) · [Reading record](PAPER_READ_LEDGER.md) · [Independent checker](check.py)

## Verify

Python 3.12+ with NumPy 2.4.4, and Node 24+:

```sh
python3 -m pip install -r requirements.txt
python3 verify_release.py
node test_browser_model.mjs
python3 -m http.server 4615 --directory website
```

The checker reconstructs 69,184 complete sampler distributions and 800 schedule values per collection. It does not import the collector. All 33 first/fresh JSON files are byte-identical. Browser calculations match all 800 independently checked values.

To reproduce, run `python3 study.py results/new-collection` into a nonexistent directory, then `python3 check.py results/new-collection`. Do not overwrite original collections. `FREEZE.json` records the files committed before scoring at private protocol checkpoint a655203. The curated public snapshot includes the same frozen inputs and scripts with their original hashes.

## Use the bench

Choose a case, online round budget, calibration size and saved schedule. The calculator also accepts your own positive block sizes summing to six. That calculation uses saved population curves and has evaluator knowledge; it is not a calibration-free learned procedure.

Optional position animation illustrates block sizes in a fixed order. Study values average uniformly random coordinate partitions and are not model-generated samples. The page separates dependence and conditional prediction errors, displays nominal and cached calibration contexts, and exports a JSON receipt. Reviewer notes stay in local browser storage until exported and never change the saved study.

The paper already contains schedule optimization and an approximate-oracle decomposition. This project adds a bounded finite-calibration evaluation with a matched tuned control, not a new general theorem. Independent data access and full-distribution oracle references are explicitly different knowledge settings.

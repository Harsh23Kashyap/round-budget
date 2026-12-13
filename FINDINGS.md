# A schedule needs a conditional-error budget

The frozen finite diagnostic finds a small reduction in expected sampling error against a simple schedule family tuned on the same calibration data. The result is conditional on authored six-bit distributions and controlled oracle misspecification. It is not a language-model quality or latency finding.

## Primary result

Using 256 calibration observations, the full schedule planner reduces population expected forward KL by **0.0049594471 nats** versus the tuned five-setting geometric family. This averages round budgets 2, 3, 4 within each whole instance, then averages 32 instances. The conditional whole-case bootstrap95% interval is **[0.0014577125,0.0096493718] nats**. Across whole instances there are **15 wins, 4 losses and 13 ties**. The test set is an authored family; the interval does not establish natural-language generalization.

The planner's calibration objective cannot be worse because its schedule space contains the simple family's schedules. That training-objective fact is not the finding. The numbers above evaluate actual expected forward KL under the true finite distribution, which is not supplied to the calibration selector.

Mean approximate-oracle expected forward KL, nats (lower is better):

| Method | Two rounds | Three rounds | Four rounds |
|---|---:|---:|---:|
| Fixed balanced schedule |0.221597218|0.165077712|0.108907167|
| Exact-conditional sampling oracle |0.166736015|0.117745584|0.097638722|
| Full approximate-oracle reference |0.157294307|0.105508167|0.088096106|
| Planner, 32 calibration samples |0.161700180|0.106796459|0.090089449|
| Tuned simple, 32 samples |0.164897802|0.111232301|0.092859213|
| Planner, 256 samples |0.157306401|0.106059112|0.088527877|
| Tuned simple, 256 samples |0.164268454|0.110281357|0.092221920|

The two oracle rows have full-distribution knowledge and are nondeployable references, not cost-matched learned alternatives.

## Regressions and cost

Exploratory, post-collection family averages of the primary reduction are 0.0010545563 nats for products,0.0054964390 for mixtures,0.0135294618 for chains and **−0.0002426688 for noisy parity**. Thus the aggregate gain does not hold uniformly across the four families. No schedule or input was changed after inspecting these results.

Nominal offline calibration budget is 16,128 vector evaluations per 256-sample case, or 2,016 per 32-sample case. The candidate and tuned control share the same observations. These are un-cached mathematical evaluation equivalents, not external API calls. Post-collection cache accounting finds **528–665 distinct conditioning contexts** per 256-sample case and 337–591 per 32-sample case; the total six-bit context space is only 665. Reusing a schedule or cached oracle changes amortization. We measured no neural-network runtime, service bill or real wall-clock speedup. No model service was called.

## What extends the paper

[Optimal Inference Schedules for Masked Diffusion Models](https://arxiv.org/abs/2511.04647v2), by Sitan Chen, Kevin Cong and Jerry Li, already gives the exact information-curve objective, a dynamic program for an optimal schedule, lower bounds on discovering schedules through conditional queries, TC/DTC schedules and an approximate-oracle error decomposition.

This implementation adds a finite-calibration comparison under controlled conditional-oracle errors, using a matched calibrated control and exact population evaluation. The candidate receives only empirical conditional losses, while the evaluator alone has the full distribution. Granting independent data access does not contradict the paper's lower bounds in a different access model.

We report expected forward KL averaged over random fixed coordinate partitions. KL to the output mixture can be smaller by convexity. The companion application must not label these as equal. We independently derive the approximate-oracle relation as exact-oracle KL plus conditional prediction error; a displayed sign/order discrepancy in AppendixC is preserved in the reading ledger rather than copied into code. This algebra check is not a new general result.

## Frozen design and validation

Protocol, builder, cohort, collector and independent checker were committed at **a655203 before scoring**. The input consists of 32 full-support six-bit distributions, eight each from product, mixture, chain and parity families, with fixed early/late/middle/flat oracle-smoothing profiles. All probabilities and calibration state indices are saved in cohort.json. See PROTOCOL.md for complete selection rules, ranges, rounding and tie handling.

The independent checker imports none of the collector. It reconstructs oracle probabilities and calibration losses, checks both optimal-reference choices and tuned-control choices, verifies the planner via exhaustive schedule search, and explicitly builds **69,184 complete 64-state sampler distributions** over all relevant ordered coordinate partitions. Every distribution normalizes; every one of **800 schedule values** agrees with the collector within 1e−10. Exact-conditional error also matches the theorem's information-curve formula. Two-bit known-answer cases validate KL direction and the additive-error sign.

A second collection and second independent validation pass. All **33 first/fresh JSON files are byte-identical**; results/reproduction-proof.json records hashes. The repeat establishes deterministic reproduction, not a second independent sample of new environments.

## Current application status

The companion application separates dependence error, conditional prediction error and calibration cost. It supports manual schedule calculations, source-bound receipt exports, local review notes and finite optional position illustrations. Numerical calculations use saved population curves and have evaluator knowledge. Native phone checks found and repaired split numbers and a comparison-grid overflow; manual spoken-reader, OS motion, full contrast and print checks remain outside the verified coverage.

# Calibration-aware unmasking schedules

## Question and scope

The paper already characterizes optimal dependence-error schedules and decomposes approximate-conditional error. This study asks whether a finite offline calibration set helps select a schedule for an imperfect oracle, against a simple schedule family tuned on the same observations. It is an implementation and bounded empirical extension of the published framework, not a new general theorem, neural-model experiment or natural-language quality result.

Freeze this protocol, cohort builder, input cohort, collector and independent checker in Git before any selected-cohort scoring. The old draft is historical and superseded. Log units are natural-log nats throughout.

## Inputs

32 six-bit, full-support distributions, IDs C01–C32 and seeds90700–90731. Eight each are products (independent bit probabilities uniform .15–.85), two-component product mixtures (weight .25–.75, component probabilities .1–.9), chain Ising models (fields −.5–.5, positive neighbor couplings .3–1.4), and noisy parity models (fields −.25–.25, parity coupling .4–1.4). Exact parameter draws and every probability are saved by build_cohort.py. Gibbs masses are normalized after an exponential energy calculation. These are authored diagnostic families, not text datasets.

For visible count a=0,…,5, the conditional oracle is q=(1−e_a)p_true+e_a/2 for each binary outcome. For each case, choose error amplitude A uniformly .2–.8 after the distribution parameter draws. Profiles cycle early, late, middle, flat by case index modulo4: e_a=A(1−a/5), A(a/5), A sin²(πa/5), or A/2. This is controlled smoothing misspecification, not learned-model accuracy.

Use a separate RNG seed(case_seed+100000) to draw256 iid calibration state indices from the true distribution; first32 are the low-data sensitivity subset. Inputs are immutable before selection. The evaluator knows the complete finite distribution and conditional oracle. The candidate and tuned simple selector receive only empirical per-visible-count conditional losses, not population entropy, population losses or the information curve.

For each calibration state, evaluate all63 proper visible-coordinate masks, receiving the oracle probabilities for all remaining coordinates as one conceptual vector evaluation. Nominal un-cached offline budget is16,128 vector evaluations for256 samples or2,016 for32. Repeated contexts can be cached, and this mathematical implementation precomputes exact oracle probabilities; these counts are budget equivalents, not metered external API calls. There are zero model-service calls. Calibration samples are shared by the candidate and tuned control; no extra data are granted to either.

## Selection and matched controls

Round budgets k=2,3,4, positive block sizes summing6. Token positions are uniformly random ordered partitions with those block sizes. Ties use objective rounded to12decimal places and then lexicographic block sizes.

- Candidate32/256: dynamic program minimizing summed empirical cross entropy, with stage cost block_size × empirical_loss[visible_count]. The loss averages all masks of that cardinality and remaining target coordinates.
- Tuned-simple32/256: minimize the same objective over five geometric weight settings λ=−2,−1,0,1,2. Give every block one token, distribute6−k additional tokens proportionally to exp(λ linspace(−1,1,k)), floor then largest-remainder allocation, ties by earlier block. Deduplicate resulting schedules.
- Uniform: balanced blocks, extra tokens placed earlier.
- Sampling oracle: optimize the true conditional-entropy curve. It knows the true information curve but ignores oracle misspecification.
- Approximate oracle: optimize the true approximate-conditional cross entropy. This is a nondeployable evaluator reference with full-distribution knowledge.

Report all25 schedules per case across k2/3/4, all672 method rows and the exact knowledge advantage of oracle controls. Reference-oracle knowledge is not free information available to the empirical selector.

## Evaluation

Expected forward KL over fixed random coordinate partitions equals Σ block_size × population_cross_entropy[visible_count] − H(true joint distribution). Separately record exact-conditional sampling KL and the nonnegative difference from approximate-conditional error. Exact-conditional sampling KL must match the paper's information-curve left-step sum. This is expected partition KL, not generally KL to the mixture of sampler distributions.

Primary: mean population expected-KL reduction of candidate256 versus tuned-simple256. First average the three round budgets within each whole case, then average32cases. Positive means the candidate has lower KL. Report whole-case wins, losses and ties(tolerance1e−12), plus a conditional percentile bootstrap over32whole cases,2,000 replicates, seed90799. This interval concerns the authored family only. Low-data results, uniform and oracle comparisons are secondary; do not promote a successful secondary comparison if the primary fails.

The independent checker imports no collector code. Reconstruct every conditional probability from the saved joint distribution, empirical calibration losses, entropy curve, all control choices and candidate optimality by exhaustive schedule search. Independently enumerate all ordered coordinate partitions for all25schedules, multiply approximate conditional probabilities to form each complete64-state output distribution, check normalization and directly compute forward KL. The expected values must agree within1e−10. Expected69184partition distributions and800schedule values across32cases. Include two-bit known-answer fixtures confirming the approximate-minus-exact sign and one-block entropy identity.

The displayed AppendixC.1 sign/order is not adopted without derivation: forward KL using an imperfect oracle equals exact-oracle forward KL plus the conditional prediction-error term. The rendered PDF discrepancy is retained in reading notes; no original-author confirmation or general error claim is made.

Run the frozen collector twice into distinct nonexistent output directories; require33JSONfiles byte-identical, and independently validate both. Preserve every first failure; no outcome-guided tuning or silent replacement.

## Useful application and limits

Build a schedule bench that exposes online rounds, nominal offline calibration cost, sampling-vs-conditional error and nondeployable oracle knowledge. Optional finite unmasking animation must have static stepping and numerical values. A receipt exports exact case, selected policy, schedule, costs, result and caveats. No extrapolation to language-model latency, wall-clock speedup, human preferences or quality is licensed by these small mathematical experiments.

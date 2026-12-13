# Masked diffusion schedule paper reading

Paper: Optimal Inference Schedules for Masked Diffusion Models, Sitan Chen, Kevin Cong and Jerry Li, arXiv2511.04647v2. The arXiv abstract says33pages; the acquired PDF has34physicalpages (title, contents and32numberedpages). Extracted text has2028physicalLF lines.

Read all extracted text to EOF in untruncated chunks1–300,301–590,591–880,881–1160,1161–1450,1451–1740,1741–2028. This includes every theorem/proof, references and appendicesA–D. Rendered formula/figure inspection is pending; full PDF accessibility is not established by text coverage.

## Content that constrains follow-up work

- The exact characterization is expected forward KL(mu || nu_partition), averaged over uniformly random partitions with fixed block sizes. KL to the mixture over partitions is bounded above by that expectation, by convexity; it is not generally equal. The paper itself discusses this distinction explicitly in Theorem3.3.
- Information curve Z_j averages I(X_i;X_S) for |S|=j-1. It is monotone, with Z_1=0. Average entropy gives Z_j=H_1+H_{j-1}-H_j. TC=sum Z_j; DTC=nZ_n-sum Z_j.
- Schedule optimization given the whole curve is already a dynamic program over a left-step approximation. Merely coding that is a reproduction/application, not a new algorithmic contribution.
- Lower bounds concern conditional-marginal-oracle access without adequate prior information. They must not be contradicted by experiments granting the planner full distributions or independent data samples.
- TC-based and DTC-based schedules, the scalar hyperparameter sweep, logarithmic-overhead necessity, comparisons to Li–Cai and Austin, and approximate-oracle error decomposition are all already in this paper.
- AppendixC motivates learning-error cross entropy under data samples. Its displayed C.1 equality appears to reverse exact/learned sides relative to the direction of the log-ratio in the proof. A new implementation must independently derive the forward-KL decomposition and validate signs on known-answer cases rather than silently use the displayed equality. This is a local transcription/algebra concern, not yet a result about a model or a general criticism of the paper.
- Definition1.2 uses a strict last-node bound while the theorem covers k=n. Implement cumulative block boundaries explicitly with a terminal n+1 sentinel; verify singleton and one-block limits. Do not turn a notation edge into a scientific improvement claim.
- Exact oracle conditionals can be arbitrary on impossible partial assignments. Any numerical sampler must state a convention; full-support diagnostic distributions avoid unspecified support behavior.
- No author implementation link was present in the selected publication-sheet row, and no GitHub code URL was found in this text. This is a bounded source observation, not proof that none exists elsewhere.

## Candidate direction, not frozen or run

A schedule-review application could distinguish sampling dependence error from conditional-oracle error, with full costs and clear access assumptions. Test a planner using a finite held-out calibration sample, rather than pretending it knows the true information curve for free. Controls need the same calibration budget and matched number of sampling rounds. Exact small discrete distributions can support an independently reconstructed forward-KL check. A useful extension would have to show held-out performance against a strong cost-matched simple schedule family; training-objective optimality alone is not an improvement. No protocol, dataset, model fit or experiment selected yet.

Rendered physical PDF pages13and32 (numbered11and30) subsequently inspected. Theorem3.3 forward-KL orientation and mixture inequality confirmed visually. The AppendixC displayed sign/order mismatch is visible in the PDF, not merely a text extraction artifact. No external correction or original-author confirmation is claimed. See PROTOCOL_DRAFT.md for an unrun candidate design; it is not a frozen protocol.

Checkpoint: protocol/cohort/collector/independent checker frozen at a655203, then both collections and independent enumerations completed. All33scientificJSONfiles agree byte for byte. See FINDINGS.md and results/reproduction-proof.json. The earlier candidate-direction paragraph is historical; native application checks are recorded privately.

# Response to the simulated review

## S1 — Which comparison supports the reported gain?

We incorrectly attributed 83.3% to reranking the same two candidates. The Abstract and Results now report 3/6 (50.0%) for baseline and 4/6 (66.7%) for rerank, a gain of 16.7 percentage points. Figure 1 uses only this pair. The final Results paragraph reports deeper separately because adding c allowed a hit on q5, its only change from rerank.

For clarity, [guarded](toy/guarded.csv) also scored 5/6 with a and b. Its only change from rerank was a correct choice on q2. We keep this observation outside the manuscript for the reasons given under S4.

## S2 — Did every query benefit?

No. On q2 the prediction changed from a to b while the reference remained a. The Abstract gives the counts, and Results and Figure 1 identify the two corrections (q1, q3), one regression (q2), two unchanged hits (q4, q6) and one unchanged miss (q5). The final section confines the finding to the six synthetic examples.

## S3 — What supports the speed claim?

We have no timing measurements. We removed the speed claims from the title and Abstract and disclosed the gap in the final section. The hit counts provide no evidence about latency.

## S4 — Can readers reproduce the ranking decisions?

Readers can reproduce the evaluation from the linked predictions. They cannot reconstruct the selection rule from these records. For example, rerank chose b on q1 and a on q4 despite identical candidate lists. We withdrew the novelty claim and defined pairing, scoring and weighting in Evaluation. The final section identifies the missing rule. Without a documented rule or independent validation for guarded, its single correction on q2 cannot establish reliable protection against regressions.

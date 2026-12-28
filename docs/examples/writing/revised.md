# Corrections and Regressions in Reranking Six Synthetic Queries

## Abstract

Which queries suffer when average accuracy rises? With two fixed candidates per query, Hit@1 rose from 3/6 (50.0%) to 4/6 (66.7%), a gain of 16.7 percentage points. Reranking corrected two errors, introduced one and left three outcomes unchanged.

## Evaluation

We evaluate supplied predictions for six synthetic queries in `toy-dev`. We pair [baseline](toy/baseline.csv) and [rerank](toy/rerank.csv) by query ID. Both use candidates a and b in that order. A hit scores 1 when the top prediction equals the reference answer and 0 otherwise. Hit@1 is the equally weighted mean across queries.

## Results

The net gain of one hit (3/6 to 4/6) hides a regression on q2. The baseline chose the correct answer a, but the reranker chose b.

![Corrections on q1 and q3, regression on q2, no change on q4 through q6](change.png)

**Figure 1.** Rows 1–6 represent q1–q6. Triangles show the change in each binary hit score from baseline to rerank in percentage points, pointing right for corrections (q1, q3) and left for a regression (q2). Circles mark two shared hits (q4, q6) and one shared miss (q5).

On q5, no ordering of a and b could recover the correct answer c. The separate [deeper](toy/deeper.csv) configuration added c to every candidate set and scored 5/6. Only q5 changed relative to rerank.

## Interpretation and limits

Reporting corrections, regressions and candidate coverage alongside Hit@1 distinguishes selection errors such as q2 from missing answers such as q5. These examples cannot establish how often either occurs in real traffic. The records specify neither a prediction rule nor latency measurements.

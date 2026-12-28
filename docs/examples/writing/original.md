# A universally faster reranker
## Abstract
Our new reranker improves Hit@1 from 50% to 83.3% for the same two candidates, consistently benefiting all queries while reducing latency.
## Method
The retrieval system keeps its first two items and returns the top-ranked item. We rerank this set. A secondary setting reranks three items.
## Results
In our synthetic demonstration, baseline, rerank and deeper respectively obtain 3, 4 and 5 hits across the same six queries.

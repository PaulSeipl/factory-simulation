| policy | seed | tardy days none | tardy days norm3 | change | broken promises none / norm3 | lead time none / norm3 [d] | max pool norm3 [working days] |
|---|---|---|---|---|---|---|---|
| cpsat-phantoms | 1 | 81 | 67 | -17% | 20 / 20 | 10.71 / 10.27 | 3 |
| cpsat-phantoms | 2 | 90 | 57 | -37% | 20 / 20 | 11.07 / 9.28 | 3 |
| cpsat-phantoms | 3 | 84 | 62 | -26% | 20 / 20 | 10.71 / 9.52 | 3 |
| cpsat-phantoms | 4 | 141 | 87 | -38% | 24 / 24 | 12.35 / 9.58 | 3 |
| cpsat-phantoms | 5 | 95 | 86 | -9% | 19 / 18 | 11.35 / 10.91 | 3 |
| **cpsat-phantoms** | mean | 98.2 | 71.8 | -27% | 20.6 / 20.4 | 11.24 / 9.91 | 3 |
| rule | 1 | 73 | 53 | -27% | 20 / 20 | 10.74 / 8.88 | 3 |
| rule | 2 | 55 | 52 | -5% | 19 / 20 | 9.07 / 8.63 | 2 |
| rule | 3 | 53 | 50 | -6% | 20 / 20 | 8.63 / 8.25 | 3 |
| rule | 4 | 108 | 66 | -39% | 23 / 21 | 11.10 / 8.41 | 3 |
| rule | 5 | 69 | 73 | +6% | 20 / 20 | 10.01 / 9.62 | 3 |
| **rule** | mean | 71.6 | 58.8 | -18% | 20.4 / 20.2 | 9.91 / 8.76 | 3 |

| policy | (1) mean -15 % | (2) 4 of 5 seeds | (3) promises not up | (4) pool <= 2 working days |
|---|---|---|---|---|
| cpsat-phantoms | True | True | True | False |
| rule | True | True | True | False |

**Norm enters the main experiments: False**

Solo run against its paired twin (norm3, cpsat-phantoms, seed 1; one pair, CP-SAT's run-to-run spread included):

| run | host | wall [min] | replans | tardy days | broken promises | lead time [d] |
|---|---|---|---|---|---|---|
| paired | abakus22 | 116 | 265 | 67 | 20 | 10.27 |
| solo | abakus21 | 156 | 316 | 96 | 20 | 11.83 |

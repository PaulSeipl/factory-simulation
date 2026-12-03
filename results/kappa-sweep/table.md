# kappa sweep, Slurm job 238047

84 of 66 runs. Mean over the seeds present (`n`); per seed in brackets for tardy days. Orders accepted on the 3 measured days (12 per run).

- tardy days = `measured_tardy_days`. The rule of (153) names `acc_tardy_days` (by acceptance); the rows select by release. The sweep has no release norm and every row has max pool time 240 min (nested at 12:00 on the acceptance day), so both select the same orders. Residual risk: `measured` indexes days by nesting times, `by_acceptance` by the sorted accept times; backlog orders with an earlier accept time could shift that index. The window is the same for every policy.
- mill h, days 1-3: busy hours of mill1 + mill2 (setup, main operation, removal) in run days 1-3, Monday 08:00 to Thursday 08:00 (warm-up, as in (146)), not the measured days.
- Commit of the runs: 62abc4d, 6f3609c+dirty.


## load 85 %

| policy | n | tardy days | tardy | overtime [min] | buffer shortfall [min] | broken promises | replans | mill h, days 1-3 | lead time [d] | tardy days per seed |
|---|---|---|---|---|---|---|---|---|---|---|
| rule | 3 | 12.0 | 8.7 | 92.3 | 1828 | 11.0 | 43.3 | 35.8 | 6.1 | 1: 12, 2: 14, 3: 10 |
| cpsat | 3 | 28.0 | 12.0 | 183 | 1031 | 11.0 | 121 | 29.7 | 7.8 | 1: 30, 2: 22, 3: 32 |
| cpsat-k1-0-1 | 3 | 15.7 | 9.3 | 234 | 1347 | 11.7 | 117 | 36.9 | 6.4 | 1: 21, 2: 17, 3: 9 |
| cpsat-k1-2-0 | 3 | 19.7 | 11.7 | 266 | 1638 | 11.7 | 109 | 30.8 | 7.1 | 1: 25, 2: 19, 3: 15 |
| cpsat-k1-2-1 | 3 | 13.7 | 9.3 | 398 | 996 | 11.0 | 128 | 35.9 | 6.1 | 1: 17, 2: 12, 3: 12 |
| cpsat-k25-0-1 | 3 | 25.0 | 11.7 | 227 | 1179 | 11.7 | 127 | 36.9 | 7.6 | 1: 25, 2: 27, 3: 23 |
| cpsat-k25-2-0 | 3 | 21.7 | 11.0 | 88.3 | 1627 | 11.0 | 85.7 | 30.8 | 7.3 | 1: 13, 2: 26, 3: 26 |
| cpsat-k25-2-1 | 3 | 17.7 | 10.7 | 88.0 | 1128 | 11.0 | 112 | 35.9 | 6.6 | 1: 13, 2: 12, 3: 28 |
| cpsat-k5-0-1 | 3 | 13.7 | 9.0 | 253 | 1157 | 10.7 | 143 | 38.1 | 6.4 | 1: 12, 2: 11, 3: 18 |
| cpsat-k5-2-0 | 3 | 18.0 | 11.3 | 110 | 1862 | 9.7 | 108 | 30.7 | 7.0 | 1: 22, 2: 17, 3: 15 |
| cpsat-k5-2-1 | 3 | 13.3 | 9.7 | 199 | 1679 | 11.7 | 126 | 36.9 | 6.2 | 1: 17, 2: 11, 3: 12 |

## load 95 %

| policy | n | tardy days | tardy | overtime [min] | buffer shortfall [min] | broken promises | replans | mill h, days 1-3 | lead time [d] | tardy days per seed |
|---|---|---|---|---|---|---|---|---|---|---|
| rule | 3 | 22.0 | 11.3 | 299 | 1705 | 12.0 | 49.7 | 36.9 | 7.1 | 1: 23, 2: 21, 3: 22 |
| cpsat | 3 | 35.7 | 12.0 | 321 | 1572 | 12.0 | 147 | 29.0 | 8.6 | 1: 32, 2: 32, 3: 43 |
| cpsat-k1-0-1 | 3 | 19.7 | 10.7 | 396 | 1707 | 11.3 | 164 | 39.2 | 7.2 | 1: 18, 2: 18, 3: 23 |
| cpsat-k1-2-0 | 3 | 30.0 | 11.7 | 282 | 1755 | 11.7 | 172 | 33.9 | 8.0 | 1: 35, 2: 26, 3: 29 |
| cpsat-k1-2-1 | 3 | 24.3 | 11.7 | 177 | 1701 | 12.0 | 233 | 38.0 | 7.4 | 1: 30, 2: 16, 3: 27 |
| cpsat-k25-0-1 | 3 | 23.3 | 11.0 | 142 | 1308 | 11.7 | 149 | 36.3 | 7.3 | 1: 25, 2: 22, 3: 23 |
| cpsat-k25-2-0 | 3 | 32.7 | 12.0 | 428 | 2774 | 12.0 | 162 | 31.9 | 8.4 | 1: 29, 2: 42, 3: 27 |
| cpsat-k25-2-1 | 3 | 23.0 | 11.3 | 216 | 1753 | 12.0 | 156 | 40.4 | 7.4 | 1: 24, 2: 24, 3: 21 |
| cpsat-k5-0-1 | 3 | 21.7 | 11.0 | 304 | 2152 | 11.3 | 187 | 42.4 | 7.3 | 1: 30, 2: 19, 3: 16 |
| cpsat-k5-2-0 | 3 | 30.0 | 11.7 | 334 | 1667 | 11.7 | 128 | 36.1 | 8.0 | 1: 27, 2: 27, 3: 36 |
| cpsat-k5-2-1 | 3 | 24.3 | 11.7 | 310 | 1722 | 12.0 | 175 | 38.1 | 7.5 | 1: 22, 2: 30, 3: 21 |

## normal load (sw-kappa-constant-undisturbed, local runs, protocol (159))

Every day the default 4 orders of 5 telescopes, no disturbances, 3 measured + 1 runout day. Run on the laptop one at a time: not comparable in wall-clock terms with the Slurm runs above, and not part of the decision.

| policy | n | tardy days | tardy | overtime [min] | buffer shortfall [min] | broken promises | replans | mill h, days 1-3 | lead time [d] | tardy days per seed |
|---|---|---|---|---|---|---|---|---|---|---|
| rule | 3 | 0.0 | 0.0 | 0.0 | 0.0 | 2.7 | 8.0 | 31.9 | 3.5 | 1: 0, 2: 0, 3: 0 |
| cpsat | 3 | 0.0 | 0.0 | 0.0 | 2698 | 0.0 | 8.0 | 28.1 | 5.1 | 1: 0, 2: 0, 3: 0 |
| cpsat-flow | 3 | 0.0 | 0.0 | 1244 | 0.0 | 0.0 | 8.0 | 42.7 | 2.1 | 1: 0, 2: 0, 3: 0 |
| cpsat-k1-0-1 | 3 | 0.0 | 0.0 | 1161 | 0.0 | 0.0 | 8.0 | 42.7 | 2.4 | 1: 0, 2: 0, 3: 0 |
| cpsat-k5-0-1 | 3 | 0.0 | 0.0 | 749 | 0.0 | 0.0 | 8.0 | 42.7 | 2.7 | 1: 0, 2: 0, 3: 0 |
| cpsat-k5-2-1 | 3 | 0.0 | 0.0 | 553 | 0.0 | 0.0 | 8.0 | 42.7 | 3.4 | 1: 0, 2: 0, 3: 0 |

## tardy days over both loads (decision rule of protocol (153))

Candidates are the CP-SAT objectives; `rule` (dispatching) is the reference, not a candidate (reading of (153)). Mean of the two per-load means; only complete policies (6 runs) are ranked against each other.

| policy | runs | mean tardy days | complete |
|---|---|---|---|
| rule (reference) | 6 | 17.0 | yes |
| cpsat-k1-0-1 | 6 | 17.7 | yes |
| cpsat-k5-0-1 | 6 | 17.7 | yes |
| cpsat-k5-2-1 | 6 | 18.8 | yes |
| cpsat-k1-2-1 | 6 | 19.0 | yes |
| cpsat-k25-2-1 | 6 | 20.3 | yes |
| cpsat-k5-2-0 | 6 | 24.0 | yes |
| cpsat-k25-0-1 | 6 | 24.2 | yes |
| cpsat-k1-2-0 | 6 | 24.8 | yes |
| cpsat-k25-2-0 | 6 | 27.2 | yes |
| cpsat | 6 | 31.8 | yes |

## decision

Criterion of protocol (153), refined after 58 of 66 rows had been seen; see protocol (158).

Leader `cpsat-k5-0-1`: mean tardy days 17.67 against rule 17.00, lower in 3 of 6 (load, seed) pairs. Clearly ahead: no. CP-SAT objective of the main experiments: lex(sum C_k, overtime) of (149).

# References

- Aristotelous, M., & Nearchou, A. C. (2024). An empirical analysis of a set of hybrid heuristics for the solution of the resource leveling problem. *Operations Research Forum*, 5(1), 6. https://doi.org/10.1007/s43069-023-00283-8 (Zotero `EUS4ZZVJ`)
  Used for: leveling objectives, priority rules in commercial software, exact methods do not scale (p. 2) ([32](32_target-data-model.md)).

- Aytug, H., Lawley, M. A., McKay, K., Mohan, S., & Uzsoy, R. (2005). Executing production schedules in the face of uncertainties: A review and some future directions. *European Journal of Operational Research*, 161(1), 86–110. https://doi.org/10.1016/j.ejor.2003.08.027 (Zotero `DPAZ3QNT`)
  Used for: number of rescheduling activities as surrogate for shop-floor disruption (p. 97) ([23](23_metrics.md)); continuous, periodic and event-driven rescheduling.

- Bean, J. C. (1994). Genetic algorithms and random keys for sequencing and optimization. *ORSA Journal on Computing*, 6(2), 154–160. https://doi.org/10.1287/ijoc.6.2.154 (Zotero `3QNVQB42`; OCR text)
  Used for: random keys, feasibility of all offspring without overhead (p. 154) ([14](14_genetic-algorithm.md)).

- Berti, N., Finco, S., Battaïa, O., & Delorme, X. (2021). Ageing workforce effects in dual-resource constrained job-shop scheduling. *International Journal of Production Economics*, 237, 108151. https://doi.org/10.1016/j.ijpe.2021.108151 (Zotero `8F7AYGYK`)
  Used for: rest allowance and ergonomics of workers in DRC job shops (p. 1) ([32](32_target-data-model.md)); notation: worker set $W$, worker index $z$, candidate workers $W_k$ of machine $k$ (PDF p. 5, notation table) ([notation.md](notation.md)).

- Brandimarte, P. (1993). Routing and scheduling in a flexible job shop by tabu search. *Annals of Operations Research*, 41, 157–183. https://doi.org/10.1007/BF02023073
  Used for: the name FJSP, origin of the MK benchmark instances (mk01–mk10) and the `.fjs` format. Cited in [01](01_basic-fjsp.md), [05](05_rescheduling-frozen-part.md), [06](06_due-dates.md), [11](11_dispatching-rules.md), [12](12_cp-sat.md), [21](21_instance-generator.md).

- Brucker, P. (2007). *Scheduling Algorithms* **[uncertain: edition]**. Springer. https://doi.org/10.1007/978-3-540-69516-5 (Zotero `EQ3R97Y2`; bib key `SchedulingAlgorithms2007`, where the author is missing; the Zotero item lists Brucker, Peter)
  Used for: the labels p-batch / s-batch (β6: batch length = max / sum of the processing times, p. 4) ([terminology.md](terminology.md)).

- Dauzère-Pérès, S., Ding, J., Shen, L., & Tamssaouet, K. (2024). The flexible job shop scheduling problem: A review. *European Journal of Operational Research*, 314(2), 409–432. https://doi.org/10.1016/j.ejor.2023.05.017 (Zotero `ZSNHKWD6`)
  Used for: problem definition and assumptions of the classical FJSP (§2, p. 410), MILP (1)–(8) (§2.1, p. 410), three-field notation incl. release dates $\beta = r_j$ (Table 1, p. 412), non-linear routes $\beta = bom$ (§6.1, p. 421); blocking constraints (§5.5, p. 420; job blocking in a limited buffer, not the blocking of a machine by a run); basic notation $d_j$, $w_j$, $C_j$, $L_j, E_j, T_j, U_j$ (Table 1, p. 412); batch capacity $b$, batch $B$ (p. 422). Cited in [01](01_basic-fjsp.md), [03](03_carriers.md), [04](04_workers.md), [05](05_rescheduling-frozen-part.md), [06](06_due-dates.md), [11](11_dispatching-rules.md), [12](12_cp-sat.md), [23](23_metrics.md), [notation.md](notation.md) and [terminology.md](terminology.md).

- Deb, K., Pratap, A., Agarwal, S., & Meyarivan, T. (2002). A fast and elitist multiobjective genetic algorithm: NSGA-II. *IEEE Transactions on Evolutionary Computation*, 6(2), 182–197. https://doi.org/10.1109/4235.996017 (Zotero `F89DBIE7`)
  Used for: NSGA-II, fast non-dominated sorting (pp. 183–184), crowding distance and crowded comparison (p. 185), main loop with parents and children combined (pp. 185–186); constraint domination (p. 192) ([14](14_genetic-algorithm.md) §3a, §3b).

- Defersha, F. M., & Rooyani, D. (2020). An efficient two-stage genetic algorithm for a flexible job-shop scheduling problem with sequence dependent attached/detached setup, machine release date and lag-time. *Computers & Industrial Engineering*, 147, 106605. https://doi.org/10.1016/j.cie.2020.106605 (Zotero `3YCCVJP7`)
  Used for: encoding with the sequence only, the machine that completes the operation soonest (p. 2) ([14](14_genetic-algorithm.md)).

- Davenport, A. J., Gefflot, C., & Beck, J. C. (2001). Slack-based techniques for robust schedules. *Proceedings of the Sixth European Conference on Planning (ECP-2001)* (Zotero `T67B96FW`: venue in the publication field, item typed journalArticle, no pages, no DOI; the PDF suggests pp. 43–49 **[uncertain]**; correcting the item in Zotero is the user's)
  Used for: robust schedules absorb unexpected events without rescheduling; temporal slack (p. 1) ([04](04_workers.md), [14](14_genetic-algorithm.md), [32](32_target-data-model.md)).

- Allahverdi, A., Ng, C. T., Cheng, T. C. E., & Kovalyov, M. Y. (2008). A survey of scheduling problems with setup times or costs. *European Journal of Operational Research*, 187(3), 985–1032. https://doi.org/10.1016/j.ejor.2006.06.060 (Zotero `WVMP38QA`)
  Used for: batch sequence-independent setup times (§3.3, PDF p. 9), anticipatory vs. non-anticipatory setups (PDF p. 4), separate removal times: notation $R_{si}$ (p. 988), studies with setup and removal times (pp. 1005–1006) ([08](08_serial-batches.md) §7); listed as source for setup times in [03](03_carriers.md) §7.
- Eguchi, T., Ohama, K., Daido, T., & Murayama, T. (2017). Job shop scheduling for meeting due dates and minimizing overtime with the constraint of the number of operators. *Proceedings of International Conference on Leading Edge Manufacturing in 21st century: LEM21*, 2017.9, 134. https://doi.org/10.1299/jsmelem.2017.9.134 (Zotero `AG5JHRHS`, no printed pages; read by Claude 2026-12-18; used in [03](03_carriers.md) §7 and [04](04_workers.md) §7)
- Xiong, F., Chen, X., Liu, H., Xiong, M., & Wu, M. (2025). The flow shop batch scheduling problem in a prefabricated component manufacturing system with two-dimensional bin packing constraints. *International Journal of Production Research*, 63(19), 7196–7237. https://doi.org/10.1080/00207543.2025.2496970 (Zotero `X4PX28AP`; pp. 7203–7206 read by Claude 2026-12-19; used in [03](03_carriers.md) §7)

- Huertas, J. A., & Van Hentenryck, P. (2025). Constraint programming models for serial batch scheduling with minimum batch size. *Operations Research Perspectives*, 15, 100352. https://doi.org/10.1016/j.orp.2025.100352 (Zotero `V2UY34XA`)
  Used for: s-batch (jobs grouped in batches, processed sequentially within their batch, PDF p. 1); CP models with interval variables, the basis of the CP-SAT slots of the s-batches ([08](08_serial-batches.md) §7).

- Flores-Gómez, M., Borodin, V., & Dauzère-Pérès, S. (2023). Maximizing the service level on the makespan in the stochastic flexible job-shop scheduling problem. *Computers & Operations Research*, 157, 106237. https://doi.org/10.1016/j.cor.2023.106237 (Zotero `5LQ7XIL8`)
  Used for: stochastic FJSP, Monte Carlo scenarios inside a tabu search, service level $P(f \le T)$ (PDF pp. 1, 4, 7, 8), error of the Monte Carlo approximation $O(1/\sqrt{N^{\mathrm{sc}}})$ (PDF p. 13) ([14](14_genetic-algorithm.md) §4a, §6, §7).

- Fowler, J. W., & Mönch, L. (2022). A survey of scheduling with parallel batch (p-batch) processing. *European Journal of Operational Research*, 298(1), 1–24. https://doi.org/10.1016/j.ejor.2021.06.012 (Zotero `H6SPCTKI`)
  Used for: primary / secondary criterion (lexicographic order) $\gamma_1/\gamma_2$ (p. 7) ([06](06_due-dates.md)); notation $r_j$ release (or ready time), $p_j$, $d_j$, $w_j$, maximum batch size $B$ (p. 4) ([notation.md](notation.md)); p-batch vs. s-batch distinction (p. 1, p. 4) ([03](03_carriers.md), [08](08_serial-batches.md), [terminology.md](terminology.md)).

- Garey, M. R., Johnson, D. S., & Sethi, R. (1976). The complexity of flowshop and jobshop scheduling. *Mathematics of Operations Research*, 1(2), 117–129. https://www.jstor.org/stable/3689278 (Zotero `ASBBUXDY`; DOI 10.1287/moor.1.2.117 **[uncertain]**: not printed in the PDF, none in Zotero)
  Used for: the decision version (schedule length $\le D$) of the 2-machine job shop is NP-complete, so makespan minimization is NP-hard, even if input length is measured by the sum of task lengths (Theorem 3, p. 128). Cited in [01](01_basic-fjsp.md).

- Gonçalves, J. F., Mendes, J. J. M., & Resende, M. G. C. (2005). A hybrid genetic algorithm for the job shop scheduling problem. *European Journal of Operational Research*, 167(1), 77–95. https://doi.org/10.1016/j.ejor.2004.03.012 (Zotero `I7ICA4HK`)
  Used for: parameterized active schedules, the optimum among the active schedules (p. 79); priorities and delays as genes, $\mathrm{Delay}_g = \mathrm{gene}_g \cdot 1.5 \cdot \mathrm{MaxDur}$ per scheduling iteration (p. 81) ([14](14_genetic-algorithm.md)).

- Gonçalves, J. F., Resende, M. G. C., & Mendes, J. J. M. (2011). A biased random-key genetic algorithm with forward-backward improvement for the resource constrained project scheduling problem. *Journal of Heuristics*, 17(5), 467–486. https://doi.org/10.1007/s10732-010-9142-2 (Zotero `BSJHV2T8`)
  Used for: BRKGA generation scheme (elite copy, mutants, parametrized uniform crossover, pp. 472–473); TOP 10 %, BOT 20 %, CProb 0.7 (p. 478) ([14](14_genetic-algorithm.md)).

- Herroelen, W. S. (1972). Resource-constrained project scheduling — the state of the art. *Journal of the Operational Research Society*, 23(3), 261–275. https://doi.org/10.1057/jors.1972.48 (Zotero `ZPNJK6M2`)
  Used for: resource leveling as one of three classes of resource problems, for sufficient resources (pp. 4–5 of the PDF) ([32](32_target-data-model.md)).

- Kasapidis, G. A., Dauzère-Pérès, S., Paraskevopoulos, D. C., Repoussis, P. P., & Tarantilis, C. D. (2023). On the multiresource flexible job-shop scheduling problem with arbitrary precedence graphs. *Production and Operations Management*, 32(7), 2322–2330. https://doi.org/10.1111/poms.13977 (Zotero `E58NU6WE`)
  Used for: multiple necessary resources per operation, each chosen from its own set, all occupied for the whole duration (PDF p. 2 = p. 2323) ([04](04_workers.md) §7).

- Kasapidis, G. A., Paraskevopoulos, D. C., Repoussis, P. P., & Tarantilis, C. D. (2021). Flexible job shop scheduling problems with arbitrary precedence graphs. *Production and Operations Management*, 30(11), 4044–4068. https://doi.org/10.1111/poms.13501 (Zotero `P4RB4AU8`)
  Used for: problem definition of the FJSP with arbitrary precedence graphs (§2.1, pp. 4045–4046), MIP (9)–(17) (§2.2, p. 4048), CP model (18)–(22) (§2.3, p. 4049). Cited in [01](01_basic-fjsp.md), [12](12_cp-sat.md) and [notation.md](notation.md).

- Klimek, M., & Łebkowski, P. (2009). Robust buffer allocation for scheduling of a project with predefined milestones. *Decision Making in Manufacturing and Services*, 3, 49–72. https://doi.org/10.7494/dmms.2009.3.2.49 (Zotero `8SPWPQ6M`)
  Used for: predictive-reactive scheduling in two phases, buffer allocation (p. 2) ([32](32_target-data-model.md)).

- Lambrechts, O., Demeulemeester, E., & Herroelen, W. (2011). Time slack-based techniques for robust project scheduling subject to resource uncertainty. *Annals of Operations Research*, 186(1), 443–464. https://doi.org/10.1007/s10479-010-0777-z (Zotero `LQFDQ743`)
  Used for: explicit idle time against resource breakdowns (p. 1) ([32](32_target-data-model.md)).

- Li, H., Zheng, L., & Zhu, H. (2023). Resource leveling in projects with flexible structures. *Annals of Operations Research*, 321(1), 311–342. https://doi.org/10.1007/s10479-022-04797-y (Zotero `5BX85M6T`)
  Used for: leveling minimizes fluctuations of resource usage; heuristics shift activities within their slacks (pp. 1–2) ([32](32_target-data-model.md)).

- Lee, D.-K., Shin, J.-H., & Lee, D.-H. (2020). Operations scheduling for an advanced flexible manufacturing system with multi-fixturing pallets. *Computers & Industrial Engineering*, 144, 106496. https://doi.org/10.1016/j.cie.2020.106496 (Zotero `AUGM8B83`)
  Used for: pallet index $l$ (PDF p. 4, notation table): no common symbol for carriers ([notation.md](notation.md)); pallets that load several parts, PDF pp. 1, 3, 4 ([03](03_carriers.md) §7).

- Sim, D.-G., & Lee, D.-H. (2025). A two-stage solution approach for scheduling flexible manufacturing systems with multi-fixturing pallets. *Flexible Services and Manufacturing Journal*, 37, 1251–1275. https://doi.org/10.1007/s10696-024-09567-5 (Zotero `R92L284I`)
  Used for: pallets with several parts, extended disjunctive graph with loading and unloading nodes per pallet, pp. 1251, 1260 ([03](03_carriers.md) §7).

- Li, Q., Kucukkoc, I., & Zhang, D. Z. (2017). Production planning in additive manufacturing and 3D printing. *Computers & Operations Research*, 83, 157–172. https://doi.org/10.1016/j.cor.2017.01.013 (Zotero `R9F79A5C`)
  Used for: parts from distributed customers regrouped into AM jobs, p. 159 ([03](03_carriers.md) §7).

- Lan, L., & Berkhout, J. (2025). PyJobShop: Solving scheduling problems with constraint programming in Python. arXiv:2502.13483. https://doi.org/10.48550/arXiv.2502.13483 (Zotero `HAER27HH`)
  Used for: blocking (a task occupies a resource longer than its processing duration), PDF p. 10 ([03](03_carriers.md) §7).

- Liu, M., Lv, J., Du, S., Deng, Y., Shen, X., & Zhou, Y. (2024). Multi-resource constrained flexible job shop scheduling problem with fixture-pallet combinatorial optimisation. *Computers & Industrial Engineering*, 188, 109903. https://doi.org/10.1016/j.cie.2024.109903 (Zotero `5YDNRDES`)
  Used for: fixture set $F$, index $f$, eligible fixtures $F_{i,j}$ (PDF p. 4, notation table) ([notation.md](notation.md)).

- Lv, L., Zhang, C., Fan, J., & Shen, W. (2025). Deep reinforcement learning for job shop scheduling problems: A comprehensive literature review. *Knowledge-Based Systems*, 321, 113633. https://doi.org/10.1016/j.knosys.2025.113633 (Zotero `QACURDAW`)
  Used for: JSP and FJSP as a Markov decision process, p. 1, p. 3 ([15](15_mcts.md), [16](16_rl.md)); instance-by-instance, instance-class and size-agnostic training, p. 2, p. 13 ([16](16_rl.md)).

- Lunardi, W. T., Birgin, E. G., Laborie, P., Ronconi, D. P., & Voos, H. (2020). Mixed integer linear programming and constraint programming models for the online printing shop scheduling problem. *Computers and Operations Research*, 123, 105020. https://doi.org/10.1016/j.cor.2020.105020 (Zotero `8Z7BQGIF`)
  Used for: DAG precedence per job and release times per operation, MILP (1)–(9) (§2, pp. 4–5), CP model (33)–(40) (§3, p. 8), example job DAGs (Fig. 1, p. 2); machine unavailability periods and non-interruptible setups (PDF p. 2) ([04](04_workers.md) §7). Cited in [01](01_basic-fjsp.md), [03](03_carriers.md), [04](04_workers.md), [11](11_dispatching-rules.md), [12](12_cp-sat.md) and [notation.md](notation.md).

- Lunardi, W. T., Birgin, E. G., Ronconi, D. P., & Voos, H. (2021). Metaheuristics for the online printing shop scheduling problem. *European Journal of Operational Research*, 293(2), 419–441. https://doi.org/10.1016/j.ejor.2020.12.021 (Zotero `XUYALNSU`)
  Used for: integer data assumption and random-key representation of assignment and sequencing with DAG precedence (§4, p. 423); two real arrays for assignment and sequencing decoded into a feasible schedule (p. 420). Cited in [01](01_basic-fjsp.md) and [14](14_genetic-algorithm.md).

- Naderi, B., & Roshanaei, V. (2022). Critical-path-search logic-based Benders decomposition approaches for flexible job shop scheduling. *INFORMS Journal on Optimization*, 4(1), 1–28. https://doi.org/10.1287/ijoo.2021.0056 (Zotero `PSPZIAJ6`)
  Used for: CP model of the classical FJSP (8)–(12) (§2.2, p. 5); finding that the CP model outperforms the MIP model on existing benchmarks (p. 20). Cited in [01](01_basic-fjsp.md) and [12](12_cp-sat.md).

- Google OR-Tools (version 9.15). CP-SAT solver and example `flexible_job_shop_sat`. https://github.com/google/or-tools/blob/stable/examples/notebook/examples/flexible_job_shop_sat.ipynb
  Used for: CP-SAT API (optional fixed-size intervals, `add_no_overlap`, `add_exactly_one`) and the alternative FJSP formulation with `only_enforce_if` linking. Cited in [12](12_cp-sat.md).

- Google OR-Tools (version 9.15). CP-SAT model documentation, section "Solution hinting". https://github.com/google/or-tools/blob/stable/ortools/sat/docs/model.md
  Used for: semantics of solution hints (not a hard constraint; partial and infeasible hints allowed). Cited in [12](12_cp-sat.md).

- Li, K., Deng, Q., Zhang, L., Fan, Q., Gong, G., & Ding, S. (2021). An effective MCTS-based algorithm for minimizing makespan in dynamic flexible job shop scheduling problem. *Computers & Industrial Engineering*, 155, 107211. https://doi.org/10.1016/j.cie.2021.107211 (Zotero `7VCTD9GM`)
  Used for: completely reactive / predictive-reactive / robust pro-active scheduling, continuous (event-driven) vs. periodic rescheduling (PDF p. 5), response time (PDF p. 2). Cited in [05](05_rescheduling-frozen-part.md). Root commitment with reuse of the subtree in MCTS, p. 4 ([15](15_mcts.md)). New job arrival as a dynamic event, p. 1, p. 3 ([07](07_order-arrivals.md)).

- Li, K., Zheng, B., Xu, L., Xie, F., & Wang, Z. (2026). Multi-objective dynamic flexible job shop scheduling using multi-head network-based deep reinforcement learning. *Expert Systems with Applications*, 298, 129542. https://doi.org/10.1016/j.eswa.2025.129542 (Zotero `6GGUPZNL`)
  Used for: due date from work content and tightness factor $D_i = A_i + (\sum_j t_{i,j}) \cdot DDT$, $DDT \in \{0.5, 1, 1.5\}$ (p. 11) ([06](06_due-dates.md)); arrival notation $A_i$ ([07](07_order-arrivals.md), [notation.md](notation.md)); 10,000 training instances (p. 11) ([16](16_rl.md)).

- Song, J., Shen, Y., Wang, L., Liu, C., Tang, D., & Nie, Q. (2025). An efficient job insertion algorithm for hybrid human–machine collaborative flexible job shop scheduling with random job arrivals. *Electronics*, 14(17), 3397. https://doi.org/10.3390/electronics14173397 (Zotero `999TFMAJ`)
  Used for: new job arrival as a dynamic event; event-driven rescheduling at every arrival (PDF p. 14) ([05](05_rescheduling-frozen-part.md), [07](07_order-arrivals.md)).

- Ouelhadj, D., & Petrovic, S. (2009). A survey of dynamic scheduling in manufacturing systems. *Journal of Scheduling*, 12(4), 417–431. https://doi.org/10.1007/s10951-008-0090-8 (Zotero `DG38JM6L`)
  Used for: schedule repair vs. complete rescheduling, policies periodic/event-driven/hybrid (p. 419), repair heuristics incl. right-shift (p. 420). Cited in [05](05_rescheduling-frozen-part.md).

- Pinedo, M. L. (2022). *Scheduling: Theory, Algorithms, and Systems* (6th ed.) **[uncertain: edition]**. Springer. https://doi.org/10.1007/978-3-031-05921-6 (Zotero `5Y6PACF8`)
  Used for: §18.1 Robustness and Reactive Decision Making, pp. 494–498 (confusion caused by regenerated plans, robustness measure with unchanged sequences, idle-time rule). Cited in [05](05_rescheduling-frozen-part.md). Notation: weights $\theta_1, \theta_2$ of objectives $\gamma_1, \gamma_2$ and $\mathrm{Lex}(\gamma_1, \gamma_2)$ (PDF p. 95; printed page not checked) ([06](06_due-dates.md), [notation.md](notation.md)).

- Potts, C. N., & Kovalyov, M. Y. (2000). Scheduling with batching: A review. *European Journal of Operational Research*, 120(2), 228–249. https://doi.org/10.1016/S0377-2217(99)00153-8 (Zotero `26Z9YF55`)
  Used for: batching machine (p-batch: several jobs at once, capacity, batch time = longest job; ovens; p. 229) and serial batching (batch time = sum; p. 238) ([03](03_carriers.md)); maximum batch size $b$ (p. 230) ([notation.md](notation.md)).

- Shiau, J.-Y., Chen, P.-Y., & Fan, C.-Y. (2026). A stability-aware event-triggered rescheduling framework with bounded LLM judgment for production scheduling. Preprint, Research Square. https://doi.org/10.21203/rs.3.rs-11277628/v1 (Zotero `F5VQRD7Z`; not peer-reviewed)
  Used for: frozen horizon (machine and start kept; affected operations released), anti-thrashing ([05](05_rescheduling-frozen-part.md) §6); five stability measures incl. Kendall concordance of machine sequences ([23](23_metrics.md) §6).

- Land, M., & Gaalman, G. (1996). Workload control concepts in job shops: A critical assessment. *International Journal of Production Economics*, 46–47, 535–548. https://doi.org/10.1016/S0925-5273(96)00088-6 (Zotero `ZNV6S3HF`)
  Used for: pool of unreleased jobs, workload norms and stationary queues (p. 535); release rules with limited balancing can worsen lead times (p. 538) ([33](33_order-release-interface.md)).

- Oh, Y., Witherell, P., Lu, Y., & Sprock, T. (2020). Nesting and scheduling problems for additive manufacturing: A taxonomy and review. *Additive Manufacturing*, 36, 101492. https://doi.org/10.1016/j.addma.2020.101492 (Zotero `V72H58FM`)
  Used for: few studies treat nesting and scheduling simultaneously (PDF p. 2) ([33](33_order-release-interface.md)).

- Pinto, M., Silva, C., Thürer, M., & Moniz, S. (2024). Nesting and scheduling optimization of additive manufacturing systems: Mapping the territory. *Computers & Operations Research*, 165, 106592. https://doi.org/10.1016/j.cor.2024.106592 (Zotero `UWF679PX`)
  Used for: nesting and scheduling decisions traditionally separate or loosely integrated (PDF p. 2); pointer to Thürer et al. (2021), workload control for the AM post-processing shop (PDF p. 5; that paper not read) ([33](33_order-release-interface.md)).

- Stevenson, M., Hendry, L. C., & Kingsman, B. G. (2005). A review of production planning and control: The applicability of key concepts to the make-to-order industry. *International Journal of Production Research*, 43(5), 869–898. https://doi.org/10.1080/0020754042000298520 (Zotero `KGNSGYS8`)
  Used for: pre-shop pool in make-to-order; Kanet's objection that the pool only relocates waiting (PDF pp. 10, 13; printed pages not verified **[uncertain]**) ([33](33_order-release-interface.md)).

- Van der Zee, D.-J. (2003). Look-ahead strategies for controlling batch operations in industry: An overview. Conference paper, pp. 1480–1487. https://doi.org/10.1109/WSC.2003.1261592 (Zotero `CWYKJI6K`) **[uncertain: Zotero names the proceedings "International Conference on Machine Learning and Cybernetics", the DOI points to the Winter Simulation Conference]**
  Used for: batch decisions based on forecast data on a few near-future arrivals (p. 1480) ([33](33_order-release-interface.md)).

- Vieira, G. E., Herrmann, J. W., & Lin, E. (2003). Rescheduling manufacturing systems: A framework of strategies, policies, and methods. *Journal of Scheduling*, 6(1), 39–62. https://doi.org/10.1023/A:1022235519958 (Zotero `H76SDH6L`)
  Used for: rescheduling policies periodic/event-driven/hybrid (pp. 51–52 **[uncertain: page]**), nervousness and "permanent state of rescheduling" (p. 52), right-shift, regeneration, partial rescheduling (pp. 54–55). Cited in [05](05_rescheduling-frozen-part.md).

- Wang, C., Fan, D., Liu, Y., Ren, S., & Wang, J. (2025). Dual-resource flexible job shop scheduling considering worker proficiency differences. *Computers & Operations Research*, 184, 107216. https://doi.org/10.1016/j.cor.2025.107216 (Zotero `QJHCEX6V`)
  Used for: worker set $W = \{1, \dots, w\}$, worker index $s$, total working time $F_s$ of a worker and $F_k$ of a machine (PDF p. 7, Table 2) ([notation.md](notation.md)).

- Wu, S. D., Storer, R. H., & Chang, P.-C. (1993). One-machine rescheduling heuristics with efficiency and stability as criteria. *Computers & Operations Research*, 20(1), 1–14. https://doi.org/10.1016/0305-0548(93)90091-V (Zotero `TLCUQTJ9`)
  Used for: start-time deviation and sequence deviation (against the right-shift schedule) as stability measures (p. 4) ([23](23_metrics.md)); efficient frontier of makespan against deviation (p. 4), weighted-sum, bicriterion descent and GA heuristics (pp. 5–7), stability gained at little makespan cost (abstract) ([14](14_genetic-algorithm.md) §3a).

- Zhou, Y., Tan, H., & Li, J. (2026). Adaptive Lagrangian penalty-enhanced proximal policy optimization for flexible job shop rescheduling with worker workload constraints under concurrent dynamic disturbances. *Processes*, 14(15), 2519. https://doi.org/10.3390/pr14152519 (Zotero `EA8QC55F`)
  Used for: workload balance and fatigue as explicit constraints in dynamic FJSP; event trigger between right shift and full rescheduling (p. 1) ([32](32_target-data-model.md)).

- Huang, Z., Huang, L., & Li, D. (2024). Co-evolutionary algorithm for two-stage hybrid flow shop scheduling problem with suspension shifts. *Mathematics*, 12(16), 2575. https://doi.org/10.3390/math12162575 (Zotero `LD25WQL3`)
  Used for: BRKGA with co-evolving solution and scenario populations (PDF pp. 3, 9); average and pessimistic fitness (abstract, PDF p. 1) ([14](14_genetic-algorithm.md) §4a, §7).

- Leon, V. J., Wu, S. D., & Storer, R. H. (1994). Robustness measures and robust scheduling for job shops. *IIE Transactions*, 26(5), 32–43. https://doi.org/10.1080/07408179408966626 (Zotero `7T6HU5N6`)
  Used for: robust schedules for a right-shift control policy, a surrogate robustness measure in a GA (PDF p. 1) ([14](14_genetic-algorithm.md) §7).

- Sankary, N., & Ostfeld, A. (2018). Stochastic scenario evaluation in evolutionary algorithms used for robust scenario-based optimization. *Water Resources Research*, 54(4), 2813–2833. https://doi.org/10.1002/2017WR022068 (Zotero `8M4VZ6UA`)
  Used for: resampling a small scenario suite in each generation (PDF p. 4) ([14](14_genetic-algorithm.md) §6).

- Usman, S., Ye, T., Ahmed, F., Huang, S., Haider, M. H., Qin, W., Zhang, P., Gao, C., & Gong, Y. (2026). Job-shop scheduling with resource flexibility: A systematic review from traditional to AI-integrated approaches. *Journal of Industrial Information Integration*, 51, 101093. https://doi.org/10.1016/j.jii.2026.101093 (Zotero `XUBLNB8X`)
  Used for: review of resource-flexible JSP incl. ergonomics as a trend (p. 2) ([32](32_target-data-model.md) §3); only listed there, not used in the body of 32.

- Xu, J., Xu, X., & Xie, S. Q. (2011). Recent developments in Dual Resource Constrained (DRC) system research. *European Journal of Operational Research*, 215(2), 309–318. https://doi.org/10.1016/j.ejor.2011.03.004 (Zotero `K82ZAAIS`)
  Used for: DRC definition (p. 309), load smoothing (p. 310; printed pages) ([32](32_target-data-model.md) §3).

- Lenstra, J. K., & Rinnooy Kan, A. H. G. (1979). Computational complexity of discrete optimization problems. In *Discrete Optimization I* (Annals of Discrete Mathematics, 4), 121–140. https://doi.org/10.1016/S0167-5060(08)70821-5
  Used for: three-machine job shop with unit processing times NP-complete, Sec. 3.6, pp. 134–135 ([01](01_basic-fjsp.md)).

- Yang, B., & Geunes, J. (2008). Predictive–reactive scheduling on a single resource with uncertain future jobs. *European Journal of Operational Research*, 189(3), 1267–1283. https://doi.org/10.1016/j.ejor.2006.06.077 (Zotero `E4JW2F97`)
  Used for: left-shift rescheduling, p. 1272 ([05](05_rescheduling-frozen-part.md) §1, §7; [terminology](terminology.md)).

- Liang, Z., Zhong, P., Zhang, C., Yang, W., Xiong, W., Yang, S., & Meng, J. (2023). A genetic algorithm-based approach for flexible job shop rescheduling problem with machine failure interference. *Eksploatacja i Niezawodność – Maintenance and Reliability*, 25(4). https://doi.org/10.17531/ein/171784 (Zotero `PIRJYLQQ`, no printed pages)
  Used for: started operations keep their schedule in a complete rescheduling, PDF p. 6 ([05](05_rescheduling-frozen-part.md) (C7), §7).

- Wu, Z., Sun, S., & Yu, S. (2020). Optimizing makespan and stability risks in job shop scheduling. *Computers & Operations Research*, 122, 104963. https://doi.org/10.1016/j.cor.2020.104963 (Zotero `R5U9MZI5`)
  Used for: shipping commitments made on the released schedule, PDF pp. 1, 3 ([05](05_rescheduling-frozen-part.md) §3, §7).

- Suwa, H. (2007). A new when-to-schedule policy in online scheduling based on cumulative task delays. *International Journal of Production Economics*, 110(1), 175–186. https://doi.org/10.1016/j.ijpe.2007.02.015 (Zotero `W6LX22FK`)
  Used for: delays accumulated since the last rescheduling, pp. 177–178 ([05](05_rescheduling-frozen-part.md) §7).

- Morinaga, E., Yasuda, D., & Wakamatsu, H. (2023). Method for supporting decision-making in rescheduling for lean flexible manufacturing. *Transactions of the Institute of Systems, Control and Information Engineers*, 36(8), 271–278. https://doi.org/10.5687/iscie.36.271 (Zotero `IDBVMUBU`)
  Used for: the decision on rescheduling taken from the repaired schedule, pp. 273–274 ([05](05_rescheduling-frozen-part.md) §7).

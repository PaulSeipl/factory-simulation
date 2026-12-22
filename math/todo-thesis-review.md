# Todo: math/ fixes from the thesis review of section 4.2

Collected 2026-12-08 by the thesis session (seipl27, chapter 4) from seven read-only reviews of thesis section 4.2 against math/, the code and the papers. The thesis text already has these fixes; math/ (and some code docs) do not. Work through the list, tick items off, and log the pass in protocol.md. Line numbers refer to the state of 2026-12-08 (after df2d85a) and may have moved. Items are findings, not decisions: where one conflicts with code, report it (CLAUDE.md), do not silently change either side.

2026-12-09: rechecked and applied, protocol (189). Open boxes need the user or the thesis repo; the Zotero box: math/ texts fixed, the Zotero item is still to be corrected.

Also open in the thesis repo (not math/): tick D2 in `../seipl27/Timeplan.md` (decided by (176)); confirm the labels C14^b/C15^b (175) so the thesis appendix can add them.

## From 4.2.1

- [x] math/01_basic-fjsp.md:14: Garey Theorem 3 reduction has tasks of length 0 (tau(C_j[1]) = 0, p. 128), the model needs p > 0, so "special case" does not follow as written. State that zero-length tasks are deleted (need not be processed, p. 118; own argument); user checks p. 128.
- [x] math/01_basic-fjsp.md:14: "minimizing the makespan ... is NP-complete" mixes optimization and decision. Say the decision version (length <= D) is NP-complete, minimization NP-hard.
- [x] math/01_basic-fjsp.md:14: "the present model is NP-hard" has no objective (C1-C5 alone are always satisfiable). Say "minimizing the makespan over C1-C5"; for (O11) add the common-due-date argument (own). Same shorthand in 12_cp-sat.md:7.
- [x] math/01_basic-fjsp.md:43: C5 disjunction "is what the CP model uses directly" contradicts section 5 and planners/cpsat.py:105, which use add_no_overlap per machine. Reword.
- [x] math/01_basic-fjsp.md:34: C2 is stated for all o, but 04 C1' gives o without machine M_o empty, so C2 would force C_o = S_o. Restrict C2 (as C1) to operations with a machine.
- [x] math/01_basic-fjsp.md:105: "C1-C4 apply unchanged" holds for the compiled graph only; also name that C1' replaces C1/C2 and C15 replaces C2 and the C5 intervals for s-batch members.

## From 4.2.2

- [x] math/14_genetic-algorithm.md:23: "|M_o| = 1, as on the Fidentis case" holds only for data/generator/fidentis.json; fidentis-schoene-welt (main experiments) has 2 mills. Name the configuration.
- [x] math/21_instance-generator.md:161: two rework rounds still marked "to confirm with the user", but Timeplan.md D5 records the decision (user, 2026-11-30). Mark as confirmed.
- [x] math/22_scenarios.md §5 / math/05_rescheduling-frozen-part.md:304: if a different number of rework rounds is ever modeled, record the limits of the DES route (reported by a subagent, toy instance only, not checked by me): a round applies to every carrier of every order on the plate (route is per order) and only before the separating operation starts; frozen horizon, promises, workers, calendar and the case instance untested.
- [ ] ../seipl27/Timeplan.md:87 (D5): "per carrier" should be "per plate" (blanks have no rework); "deviations are handled by rescheduling" is not implemented or evaluated.
- [ ] ../seipl27/Thesis Outline - Critique and Proposal.md:83: "problem-specific GA that exploits the template" is not implemented (math/14 keys are per operation); "Graves et al., 1983, not in Zotero" is stale (ZJPS998M).

## From 4.2.3

- [x] math/03_carriers.md:15: "Both are nesting output" is wrong for blanks. Say: plates and print runs from nesting; blanks composed by a worker; both given in the instance.
- [x] math/03_carriers.md §6 first bullet: "Load composition (carriers) and print runs are given (nesting)" has the same error; "load composition" also mixes load and carrier. Same fix.
- [x] math/03_carriers.md:16: "Carrier operations take their durations from a step table" omits the load: per-carrier and print runs estimate from part times. Say "from the step and the carrier's parts".
- [x] math/03_carriers.md:21,43: "setup, main operation, removal" without the oven exception of terminology.md; say that R holds print and per-carrier runs, oven runs (main only) are not in R.
- [x] math/03_carriers.md:30: table row "an order continues after all its carriers are separated" holds only if the predecessor is the separating operation (finish_pri follows recheck2). Qualify; same for the label "(sync out)" at line 56.
- [x] math/03_carriers.md:64: "C1, C2, C4 apply unchanged to all compiled operations" is wrong for operations without a machine (they satisfy C1' instead of C1, C2).
- [x] math/01_basic-fjsp.md:35: C2 quantifies over all o and contradicts C1' for O^emptyset. Exempt them.
- [x] math/03_carriers.md:83: C10 formula: count set lacks "step s", S is unbound. Use |{o : s(o)=s, x_{o,m}=1, S_o=t}| <= c_s for all s, m, t.
- [x] math/03_carriers.md:85: acyclicity claim is false. Counterexample without any run: orders A, B share blank K1 and plate L1; A routes saw -> mill, B routes separate -> print; validation gives [V2] cycle ('K1','mill') -> ('K1','separate') -> ('L1','print') -> ('L1','saw') -> ('K1','mill'). Also add this as a negative test.
- [x] math/03_carriers.md:80: "An oven run holds up to 3 carriers" is the toy/dental value; data/generator/fidentis.json uses 2. State c_s as a parameter.
- [x] math/03_carriers.md:66: "R^given and R_{b,s} are local to this file" but notation.md registers them.
- [x] math/03_carriers.md §7: Potts pages still marked [uncertain]; p.229 verified (PDF p.2). Add Allahverdi 2008 p.1005 (removal times) and Dauzère-Pérès 2024 p.420 (blocking) as related work.
- [x] math/terminology.md "Carrier": separating operation given as "(sawing)" only; add "separation from the blank".

## From 4.2.4

- [x] math/01_basic-fjsp.md:35: C2 is over all o in O, so machine-less operations get C_o = S_o, contradicting math/04 C1' (C_o - S_o = p_o). Exempt O^emptyset from C2 (and say so at line 32, which only exempts C1).
- [x] math/04_workers.md:70: (C1') sums over M_o, which is empty for o in O^emptyset (math/01, notation.md), so the equation is vacuous. Write M_o = emptyset and C_o - S_o = p_o (thesis form) and say it replaces C1 and C2.
- [x] math/04_workers.md:12: "parts of an operation (setup, loading, removal)": setup and removal of a run are operations of their own (math/03); only oven loading and removal are parts of one operation.
- [x] math/04_workers.md:17: "daily shipping cutoff": the cutoff exists on working days only (§2, §6).
- [x] math/04_workers.md:92: "up to him": use a gender-neutral wording.
- [x] math/04_workers.md:95: the C14 formula has no quantifiers and does not express "break owed" or "at most one a day". State: br_{z,nu} exists if owed, day(br_{z,nu}) = nu, overlap condition over the shares of z that start on day nu (thesis C12).
- [x] math/04_workers.md:17,145 and math/README.md:12: "common break" as a soft goal holds for (O4)-(O6) only; (O11), the objective of the Fidentis experiments, has no break level. Say so.
- [x] math/04_workers.md:358 (§6 Assumptions): state that a share is never interrupted by a break, so a share must fit before or after it (calendar.next_start raises otherwise).
- [x] math/references.md:157: Xu et al. 2011 is tagged [uncertain]; the DRC definition is now checked in the full text, p. 309 (add this use; the load-smoothing use on p. 310 is still unchecked).
- [x] src/simulation/check/feasibility.py:262: docstring says W_eta; the symbol is W_o (notation.md).
- [x] src/simulation/model/instance.py:665: shares of attended run setup/removal are created without `qualified`, so W_o cannot be restricted for them; document the limit or pass the set through.
- [x] data/routes/fidentis.json: mill_flipped and rework have an attended setup but no removal (user 2026-12-08: removals will be added; durations from the company). Update route, math/04 kinds table and math/03 when done.
- [ ] math/notation.md:114: `mod(t)` (minute of the day) is used next to the operator `mod` in `day(t) mod 7`; user to decide on a rename (also notation.tex \modday).

## From 4.2.5

- [x] math/notation.md:68: $\mathcal{O}_j$ (batch members) differs from $\mathcal{O}_k$ (operations of order $k$) only by the index letter. Fix: rename to $\mathcal{O}^{\mathrm{sb}}_j$ (thesis macro \Members), also in math/08_serial-batches.md §2, §3 (lines 18-31); note that 03 uses the same slots for p-batches.
- [x] math/notation.md:67: $c_s$ says "members per s-batch (a carrier counts 1)", but code and row $n_o$ count units (parts for a part operation). Fix: "units per s-batch ($\sum n_o$)".
- [x] math/terminology.md:13 and math/08_serial-batches.md:31: "same worker(s)" / "each of its workers", but V23 allows at most one whole worker share. Fix: "the same worker".
- [x] math/terminology.md:13: says the Brucker author is missing in the bib export; seipl27/Bib/stud77.bib has author = {Brucker, Peter}. Fix: drop the remark.
- [x] math/08_serial-batches.md:7: cites Potts & Kovalyov p. 230 for the s-batch definition; sequential processing and batch length are p. 238, "one worker" is own modeling. Fix: cite p. 238, mark the worker as own.
- [x] math/08_serial-batches.md:89: attributes the labels "s-batch and p-batch pp. 228-230" to Potts & Kovalyov, who use neither. Fix: "family scheduling model p. 228, non-anticipatory setups p. 230, batch availability p. 238".
- [x] math/08_serial-batches.md:28-31: C15 writes only $p_{o,m}$ and does not say it replaces C1' for machine-less members (all Fidentis s-batch steps). Fix: "$p_o$ without machine; replaces the duration of C1' and C2".
- [x] src/simulation/planners/cpsat.py:756 (_s_batch_slots): batches only among operations with identical share definitions, narrower than C15 (same worker). Fix: document in math/12 (no effect while all workers are qualified).

## From 4.2.6

- [x] math/terminology.md (Repair, Complete rescheduling): "schedule repair" is attributed to Vieira et al. 2003, but Vieira (H76SDH6L) p.54 counts regeneration among the methods to "update (repair)" a schedule (also p.58). Fix: attribute the split schedule repair / complete rescheduling to Ouelhadj & Petrovic 2009 (DG38JM6L) p.419; keep "regeneration" for Vieira p.55; say the left shift is own (Vieira's right shift only postpones, p.54).
- [x] math/05_rescheduling-frozen-part.md:14 and §7: same attribution as above. Fix likewise.
- [x] math/05_rescheduling-frozen-part.md:16: "Started machine runs (loads) belong to [the frozen part] as well" but sim/snapshot.py freezes only started operations. Fix: the remaining operations of a started run are bound to its machine (C8, C9), not fixed in time.
- [x] math/05_rescheduling-frozen-part.md §3 (C7): formula fixes only machine and start; checker (check/feasibility.py frozen_changed) also fixes end, s-batch id and workers of started shares. Fix: add them, restrict the machine equation to operations with a machine, state the C2 exemption at C7 (now only under "Complete rescheduling").
- [x] math/05_rescheduling-frozen-part.md:44 (expected end of a running operation): max(S + p, t+1) omits that with a removal not started the end is at least t + removal length, and with a late-started removal its start + length (sim/snapshot.py). Fix: add both cases.
- [x] math/05_rescheduling-frozen-part.md C7^h (~l.173): "from the repaired plan" contradicts the same section (no repair at an arrival; rescheduling.py:200-201). Fix: "base plan = repaired plan, at an arrival the current plan"; adjust the \bar S' definition in notation.md.
- [x] math/05_rescheduling-frozen-part.md:178-180 (Promises): "first plan that holds order k" but the start plan gives no promise (experiment.py:336, stability.py:142-145). Fix: "first complete rescheduling whose plan contains k"; backlog orders belong to the warm-up.
- [x] math/05_rescheduling-frozen-part.md:179: cutoff element written c; notation.md says \gamma^{c} (c = batch capacity). Fix: use \gamma^{c}; C_k instead of \bar C_k (the bar means the current plan).
- [x] math/07_order-arrivals.md (Packages): "A carrier and a run never mix orders of different arrivals" is false for oven p-batch runs; V21 covers given runs only. Fix: "a carrier and a given run"; planner-formed oven runs and s-batches may mix packages.
- [ ] math/README.md ("Constraint labels in the thesis"): C14^b/C15^b rows await user confirmation; C12^f/C15^o have no equation in the thesis. Update after the decision.
- [x] src/simulation/control/stability.py:10 docstring: "the first plan that holds an order promises it" is not true for the start plan. Fix wording (code behaviour stays, user decision 2026-12-08).

## From 4.2.7

- [ ] seipl27/Timeplan.md (D2 line ~59): D2 still unchecked and describes the 2026-11-24 provisional Lex(T + theta_O*ot, slack, breaks) and the 2026-12-01 kappa sweep. Tick D2 with "Decided (user 2026-12-08): (O11), math/06, protocol (176)"; note the (O12) local sweep (protocol (179)) as open if it can still change D2. Thesis-repo file.
- [x] seipl27/CLAUDE.md "Contribution": "problem-specific NSGA-II" contradicts Timeplan D1 (BRKGA = contribution, NSGA-II offline analysis). Thesis-repo file, user decides. (2026-12-17: done in seipl27/CLAUDE.md, BRKGA, NSGA-II dropped.)
- [x] math/05_rescheduling-frozen-part.md §4 (O8): the level order "lex(T, T^pr, [T^ph], OT, slack)" is shown first and only later corrected to (O11). Show (O11) as the order of the experiments first.
- [x] math/06_due-dates.md (O1'): "by the next working day's cutoff 1 day late" is also true for on-time orders. Say "after the due cutoff but not after the next working day's cutoff".
- [x] math/06_due-dates.md (O11): no stated reason for tardiness strictly above overtime, although the user said on 2026-11-23 that the two need a balance (Timeplan D2). Record the reason or the supersession.
- [x] math/notation.md: K^r is registered only in the (O9) row; mention (O11), which uses it too.
- [ ] Zotero T67B96FW (Davenport et al.): conference paper typed as journalArticle, no pages. Fix in Zotero; math/04 (O7) still says "venue not in Zotero", but the bib export has the venue (ECP-2001).

## From 4.1 (2026-12-09)

- [x] Code + math/12 §6 (user 2026-12-14: quick fix): `planners/cpsat.py:835-840` falls back to the rule plan (SPT + ECT) only when the instance has a calendar and workers; otherwise it keeps the current plan, which lacks orders that arrived since. Extend the fallback to every instance so that R1 (always a feasible plan) holds; also check `control/rescheduling.py:379` (`PlanNotExecutable` instead of a fallback). Then update R1 in seipl27 4.1.2 (todo there).
- [x] math/12_cp-sat.md:151 states "One worker by default, so that a run with the same seed is reproducible" as a fact, while :97 marks single-worker reproducibility **[uncertain: not tested]**. Either mark :151 as untested too, or run one CP-SAT call twice with `workers=1` and the same seed and remove the marker on both lines (user 2026-12-09: todo).
- [x] math/21_instance-generator.md §4a: say that the main-experiment route (`data/routes/fidentis-schoene-welt.json`) has no setup on `rework1`, `rework2` and `mill_flipped` (setup 0, attended removal only; protocol (180)). (2026-12-17: premise outdated since ee2dac6, setup 3 + removal 2; written as the data stands, protocol (218b).)
- [x] seipl27/CLAUDE.md "Contribution" still names a "problem-specific NSGA-II"; the user confirmed on 2026-12-09 that Timeplan D1 holds (BRKGA is the contribution, NSGA-II only the offline analysis). Thesis-repo file, user edits it. (2026-12-17: done, see above.)

## From the own-claim reviews of chapter 4 (2026-12-17)

Nine read-only reviews of every "own" claim in chapter 4 (overview: `../seipl27/review-own-claims-ch4.md`; reports in the side notes listed there). The thesis gets the fixes in this pass; math/ does not yet. 2026-12-17: applied in math/, protocol (218b).

- [x] terminology.md (Repair) and 05_rescheduling-frozen-part.md l.9: "the left shift is own" is too broad. Yang & Geunes 2008 (`E4JW2F97`, PDF p.6) describe left-shift rescheduling (LSH) on a single resource; only the tight rule of `planners/repair.py:110-121` may be own.
- [x] 03_carriers.md §7: persistent binding listed as own modeling. Precedents: ganging (Lunardi 2021 p.419), multi-fixturing pallets (Lee 2020; Sim & Lee 2025 pp.1251, 1260), AM builds (Li 2017 p.159). Only the exact form (binding from forming to separating, processing once per carrier, separate routes) is own.
- [x] 03_carriers.md §7: the compilation rule (derivation of the operation graph) as own: batch nodes (Dauzère-Pérès 2024 p.418) and pallet nodes (Sim & Lee p.1260) exist; only the exact form is own.
- [x] 03_carriers.md (C8, C9 = thesis C6, C7): sources for removal times and blocking (Allahverdi 2008 p.1005; Dauzère-Pérès 2024 p.420); own is the span over a run caused by a removal waiting for a worker.
- [x] 03_carriers.md (C10 = thesis C8): MILP/CP p-batch models in the FJSP exist (Ham & Cakici 2016, Mason 2005, Yugma 2012, reported by Dauzère-Pérès pp.418-419; not in the library); only the exact form is own.
- [x] 08_serial-batches.md: C15 (= thesis C13) sources: Brucker pp.4, 33-34; Potts & Kovalyov pp.230, 238; Huertas & Van Hentenryck 2025 (CP model for s-batches). Own: batch availability in an FJSP with precedence graphs, s-batch without a machine as one worker share, exact form.
- [x] 05_rescheduling-frozen-part.md: the rule that started operations keep their schedule has precedents (Liang 2023 PDF p.6; Shiau 2026 p.10, preprint); the frozen horizon has Shiau 2026 pp.10, 17 and, at planning level, Sridharan et al. 1987 (not yet in Zotero). Own: horizon to the same minute of the next working day, fixed shares and breaks.
- [x] 05_rescheduling-frozen-part.md l.194: "promise a cutoff instead of start times: own modeling" overclaims; shipping commitments on the released schedule are in Wu et al. 2020 (PDF pp.1, 3). Own: the promise rule and keeping it fixed.
- [x] 05 / 06: promises go to every real order in the plan, also one without a due date (`control/stability.py:144-145`; user decision 2026-12-17: the text changes, not the code). Check that $\mathcal{K}^{pr}$ is not defined as a subset of the orders with a due date.
- [x] 01_basic-fjsp.md: the hardness of tardiness rests on Brucker 2007 p.48 (Cmax to Lmax by d_j = 0, Lmax <= k iff sum T_j = 0 for d_j + k), not on own reasoning; scope: tardiness in minutes without a calendar (user 2026-12-17).
- [x] 06 (objectives): Pinedo p.14 defines the due date as the committed shipping date; slack precedents Klimek pp.61-62, Lambrechts p.445. Own: counting tardiness in missed cutoffs; the buffer shortfall before a cutoff.

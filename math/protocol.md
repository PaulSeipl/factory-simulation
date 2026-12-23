# Protocol

Working protocol of the thesis implementation: one entry per working pass, newest first. Each entry records what
was **decided** (and by whom), what was **done**, what was **found**, and what stays **open**, with references to
the component files of `math/`, to code and notebooks, and to the commit. The formal details live in the component
files; this protocol is the chronological index to them. Earlier passes (before 2026-10-29) are reconstructed from
the commits and the change logs of the component files and are therefore shorter.

---

## 2026-12-23 (343) — main3: figures ranked, five added after a comparison with the gallery — uncommitted
- **Decided** (user 2026-12-23): compare the figures of (337) with the gallery of (338), use it as inspiration and say which fit best; show the start times of the prints and the time in which finished prints and millings wait for removal, without night and weekend.
- **Done:** `results-krater/figures/`: new 33 (every measured order as a cell), 34 (mills around the clock), 35 (sets of triggers), 36 (start times of the printings), 37 (finished loads that wait for removal in the shift); 02 joins the pairs with and without phantom orders, 07 shows the print starts of `math/25` instead of the days after the promise. `extract.py` writes `machine_intervals.csv`, all other tables unchanged (compared by checksum); `tables.py` adds two sections and `tables/print_times.csv`, `tables/removal_waits.csv`. `README.md` holds the proposed set for chapter 7: one table and 02, 33, 34, 07, 22. The proposal of (337) to use 10 and 13 in chapter 4 is withdrawn, since chapter 4 already shows carriers, runs and workers. No change in `src/`, no pytest run.
- **Found** (exploratory): the mills run alike in the shift (74 to 78 % of the time with a program for EDD, CP-SAT, BRKGA and Mixed) and differ after it (17:30 to 20:00: EDD 47 to 49 %, CP-SAT 67 %, BRKGA and Mixed 80 to 86 %). Of the about 115 more calls per run of CP-SAT than BRKGA at daily arrivals, 82 have the trigger set start shift, night loss and more tardiness without buffer loss. In CP-SAT runs the program of a mill run can start hours after its setup: 44 h per run at daily and 67 h at peak arrivals against 2 h for BRKGA and the rules, in these settings nearly all outside the shift; without disturbances 10 to 13 h of shift time per run. Finished millings occupy the mills for 7 to 12 % of the shift in every variant, finished prints the printer for 5 to 7 % at CP-SAT and CP-SAT-P and 0 to 4 % otherwise.
- **Corrected:** 15 and its text called all time without program and worker "waits for a worker"; for CP-SAT part of it is a program that has not started yet.
- **Open:** choice of the figures (user); why CP-SAT starts programs late (not examined); clearance of case numbers for the thesis.

## 2026-12-23 (342) — main3: load78 runs on Krater prepared, not submitted — uncommitted
- **Decided** (user 2026-12-23): prepare the load78 runs of (339) on Krater already. They are submitted after the 19 repeated runs.
- **Done:** `scripts/slurm-krater.sh` has a switch `SET=load78` for the 40 runs; without it only the expected number of runs became a variable. The three configuration files are copied into the cluster worktree `main3-krater`, which stays at `0792dcf` (`src/` differs from the current state only in a docstring). The repeated runs are piped from the reviewed script version `55b4dc2`.
- **Found:** review by a second model: clean. Submission: 13 array tasks, 12 h, krater01-15 excluded, only with at least 6 nodes of krater16-40 below load 1. The same runs at load95 took 59 h in total. The run numbers 0 to 39 also exist in main3, so logs are matched by job id and run number. The rule for repeating runs disturbed by other users applies to these runs as well.
- **Open:** the submission; no node was quiet at 13:45. One EDD run (seed 101) finished on the laptop as a test of the configuration; its row is not used.

## 2026-12-23 (341) — [thesis] 4.2.4: share carried by a batch no longer claimed as own — uncommitted
- **Decided** (user 2026-12-23): replace the claim on a share carried by a batch in 4.2.4 by the proposed wording (C2-6).
- **Done:** `seipl27/Text/kapitel4.tex` 4.2.4: Shahvari & Logendran 2017 (pp. 177-178) cited, "resemble", hedge and own claim for C12 only, a `\todo{verify}` and a `\todo{decision: C2-8}`; search records in 4.2.2 and 4.2.4. [04](04_workers.md) §7 and [references.md](references.md) updated in the same step. Hedge removed: "We found no source in the literature we checked for a share carried by a batch". Backlog, claims file, `decisions.md`, `ai-log.md` updated. No change of the model or the code.
- **Found (read by Claude):** the approved wording also claimed C11 (here (C13)) as own. The search made before the edit contradicts this: Eguchi et al. 2017 (`AG5JHRHS`) PDF pp. 3-4, (19)-(21), bound every manual operation by one shift and its maximum overtime. C11 was therefore left out of the claim. For C12 (here (C14)) no source found; two papers with breaks as decisions are known from abstracts only (Andriani et al. 2026, Sun et al. 2019). Lee & Lee 2008 (`HTC6MVYE`, p. 2286) is a re-entrant hybrid flow shop without component routes that join, so the sentence in 4.2.2 holds.
- **Open:** the credit to Eguchi at C11 in 4.2.4 (C2-8), the sentence on Gomes in 4.2.2 (C2-7), the claim list for 2.1, all need the user's yes; the two papers on breaks to read. In Zotero the second Gomes entry without authors is still there.

## 2026-12-23 (340) — [thesis] 4.2.3 carrier sentence replaced; three new papers read — uncommitted
- **Decided** (user 2026-12-23): 4.2.3 gets the proposed wording (C2-4): Kamali et al. 2022 are cited, and the hedge is narrowed from "no source" to "no scheduling model". Karouma et al. 2026 is not accessible and is not used.
- **Done:** `seipl27/Text/kapitel4.tex` 4.2.3: the sentence, with a `lit` comment and a `\todo{verify}`; search records of 2026-12-23 as comments in 4.2.2 and 4.2.4, and a `\todo{decision: C2-6}` in 4.2.4. `seipl27/Chapter2-backlog.md`, `kapitel2-claims.md`, `decisions.md`, `ai-log.md` updated. No qualifier removed. No change of the model or the code.
- **Found (read by Claude in the Zotero full text):** Shahvari & Logendran 2017 (`HSZKGZL4`) pp. 177-179 assign the setup and the run of a p-batch each to one operator, so "We found no source ... for a share carried by a batch" in 4.2.4 no longer holds. Gomes et al. 2013 (`6XC98HEA`) have a flexible job shop with re-entrance and a final assembly, without a split; the sentence in 4.2.2 holds against it. They report a re-entrant hybrid flow shop for chip package assembly by Lee & Lee 2008 (p. 5124), which is not in the library and could overturn the part on re-entrance. Uribe et al. 2026 (`NSVEH9Y5`, preprint) compare a MILP model, a memetic algorithm and a dispatching rule in a dynamic simulation, without carriers, batches or workers; the sentence in 5.1.1 holds.
- **Open:** new wording in 4.2.4 (C2-6) and one sentence on Gomes in 4.2.2 (C2-7), both need the user's yes; with C2-6 also the own-modeling line in [04](04_workers.md) §7. In Zotero: a second entry for Gomes without authors (`T5XGUMK2`), and the first one (`6XC98HEA`) lacks volume, issue and pages and has a sci-hub URL, which the bibliography style would print. Lee & Lee 2008 to read. The claim list for 2.1 is not approved yet.

## 2026-12-23 (339) — main3: configurations for daily arrivals, disturbed at the undisturbed mean load — uncommitted
- **Decided** (user 2026-12-23): add a variant with daily arrivals and varying durations, but the same mean load as the undisturbed runs. The idea came from a closer look at the configurations, not from the main3 results (user); the confounding of mean duration and variation was already noted in `math/25` §6 on 2026-12-22. Draft results of main3 existed at that time.
- **Done:** `scripts/make_main_experiments.py` writes `main3-daily-load78`, `main3-rule-daily-load78` and `main3-edd-daily-load78`: the load95 files without `load_target`, so the mean factor is 1 and the utilization stays at `base_load` 0.78 in expectation ([22](22_scenarios.md) §3). 40 runs: 6 solver variants, SPT and EDD, seeds 101 to 105. The 15 older main3 files are unchanged. No change of the model or of `src/`.
- **Found:** same arrivals, seeds and variants as load95; the random draws are keyed by seed and operation, so an operation has the same draw in both, scaled by 0.95/0.78. Against load95 only the mean duration differs. Against undisturbed the disturbances differ, and with them the triggers and the calls after a disturbance, which exist only under disturbance.
- **Open:** nothing submitted. The 19 repeated runs come first. `scripts/slurm-krater.sh` knows only the 15 older files (170 runs), and the cluster worktree at `0792dcf` does not have the new ones; both need a change and a review by a second model before a submission.

## 2026-12-23 (338) — main3: interactive gallery with 32 figures — uncommitted
- **Decided** (user 2026-12-23): build many different figures from the metrics, plans and logs of main3; the user judges afterwards which are useful. Exploratory: made after the results were seen, no tests.
- **Done:** `results/main3-gallery/` (new, no change in `src/`): `extract.py` (one JSON per simulation in `cache/`), `mine.py` (patterns as text), `build.py` with `template.html` (writes `gallery.html`, one file that works offline). Selectable setting, seed and two planner variants to compare, a table behind every figure. All 168 simulations of the draft set, the 17 disturbed ones marked. Step name "Gegenbetten" shown as "Turn blank". Dark red = most days late, in light and dark mode (user 2026-12-23). Added on the user's request: speed and day buttons for the replay (figure 7) and a second replay by machine and worker (figure 7b) on the same clock; its overtime table equals the stored metric for all 168 simulations. Also on the user's request: figure 0 at the top shows the arrivals of every seed per day with the primary parts of each order, coloured by days late under variant A; it follows the selected setting.
- **Found (checks):** for all 168 simulations the recomputed tardy days (all and measured), measured orders, overtime and broken promises equal the stored row, and the replayed plan history ends at the realized starts. Compared with the independently written tables of (337): completion, due date, days late, promise and measurement window of 13785 orders, the overtime per worker and day, and the starts of 3458 print runs are identical. The other tables and findings of (337) were not compared.
- **Found (results, draft data, 4 or 5 seeds, descriptive):** at daily arrivals and load 95: CP-SAT reschedules about 267 times per simulation, BRKGA about 152 times; the realized schedules of the BRKGA and mixed variants differ from each other by about 4 shift hours per operation, from CP-SAT by about 7 and from EDD by about 17; the start of an operation is moved about 65 to 80 times before it begins, mostly by repairs; in seed 101, hours with about 60 repairs, one per minute, are frequent. Over all settings no complete rescheduling returned a plan with a worse objective than the repaired one; at 209 arrivals the repaired plan was infeasible and there is no comparison.
- **Open:** choice of the figures (user), from this gallery and from (337); a figure for the thesis still has to be exported as PDF. "Print start" is not defined in `math/`: the gallery counts the start of the printing, (337) the start of its setup, which fall on different days in 25 of 3458 print runs. `cache/` (122 MB) is neither tracked nor ignored by Git.

## 2026-12-23 (337) — main3: logs mapped, 32 figures and tables from the stored runs — uncommitted
- **Decided** (user 2026-12-23): visualize the main3 results beyond plain tables, stored in the Krater results folder; the user decides afterwards which figures are useful. Exploratory: made after the results were seen.
- **Done:** status lines in `math/25` (§2, §4) updated; `results-krater/figures/` (new, no change in `src/`): `extract.py` (derived tables in `data/`), `plots.py` with `plots_*.py` and `common.py` (32 figures as PDF and PNG), `tables.py` (`TABLES.md`, `tables/*.csv`), `README.md` (what is logged, derivable, only available by a rerun, or lost; checks; question, reading, caution and proposed use of each figure). 168 of 170 runs; the 17 runs disturbed by other users are used only in the undisturbed settings. Example runs: seed 105, chosen by a rule (median of the measured tardy days averaged over the variants).
- **Found (checks):** all 168 runs reproduce their stored row from configuration, plan history and realized schedule. The feasibility checker on all realized schedules finds only C2 (disturbed durations), C13 (93, equal to `overruns`) and C14 (37 breaks that start after 13:00, which C14$^f$ allows after a disturbance; not checked case by case). CP-SAT: No call was ended by the deterministic time limit alone. The stored flag holds for a whole call, not per level: in 1,958 calls exactly one level is unproven, so the wall clock stopped that level; in 3,819 calls several are, and only one of them is certain. The limit of 300 is far away: calls of 30 to 60 s used 6 to 23 units on the laptop (`results/dtime-limits/README.md`). The 70 start plans are OPTIMAL or stopped by the wall clock as well.
- **Found (results, draft data, 4 or 5 seeds, descriptive):** measured tardy days at daily arrivals SPT 156, EDD 113, CP-SAT 44, BRKGA 19, Mixed 20; Mixed and BRKGA about even; less tardiness goes with more overtime. (M12) and the print starts per working day are now computed for main3 (`math/25` §2): phantom orders do not lower the tardy days, broken promises fall for Mixed-P and for CP-SAT-P at the peak and mostly rise for BRKGA-P, and the print starts hardly change. Predicted completions of the measured orders are too early in 88 to 98 % of the cases, consistent with planning on planned durations (mean factor 1.218); other causes were not separated. Where phantom orders were planned is not stored.
- **Open:** choice of the figures (user); rerun the three scripts when the repeated runs arrive; the todo in `seipl27/Text/kapitel6.tex` `sec:val-setup` on the deterministic limit: supported, but not proven per level, so the wording is the user's choice; `results-krater/` (2.3 GB) is neither tracked nor ignored by Git, so the figure code is not versioned yet; `results/main3-gallery/` shows the same runs, compared in (338).

## 2026-12-23 (336) — [thesis] Chapter 2: structure approved, 2.2 cut, claim list 2.1 proposed — uncommitted
- **Decided** (user 2026-12-23): structure of chapter 2 approved, with the merge of the old 2.1 and 2.2, the gap in 3.1 and the two dropped backlog topics; no comparison of flow shop and FJSP in chapter 2, since 4.2.2 makes it (`seipl27/decisions.md` C2-1, C2-2, C2-3, C2-5).
- **Done:** `seipl27/kapitel2-claims.md`: 2.2 without subsections (1 page, chapter 6.5 pages; shape proposed by Claude), claim list for 2.1 (P1-P13, N1-N7 with N5b), every cited page read by Claude in the full text; `Chapter2-backlog.md` and the outline updated. No thesis text changed.
- **Found:** Li et al. 2017 contradicts the "joint formulation of nesting and scheduling" of the old draft: it adds a tolerance to the part areas to avoid the nesting problem (p. 160). Kamali et al. 2022 name a mathematical model for the production schedule of the printers as a topic for further study (p. 2977), which supports narrowing the carrier sentence of 4.2.3 to scheduling models. New lead: Uribe et al. 2026 (preprint, abstract only), a dynamic FJSP with assembly precedence, predictive-reactive, comparing MILP, a memetic algorithm and dispatching rules. By its abstract, Shahvari & Logendran 2017 put the sentence on batch shares in 4.2.4 at risk.
- **Open:** approval of the claim list for 2.1; whether pre-production can start without a customer order (P7); a source for "hybrid flow shop" (2.2); wording of the carrier sentence in 4.2.3 (C2-4, not changed); full texts of Shahvari & Logendran 2017, Gomes et al. 2013, Karouma et al. 2026, Uribe et al. 2026.

## 2026-12-23 (335) — [thesis] 6.2: computers of the experiments accepted — uncommitted
- **Decided** (user 2026-12-23): "6.2 is fine, remove the draft marker".
- **Done:** `% DRAFT(claude)` marker removed in `seipl27/Text/kapitel6.tex` `sec:val-setup`; its missing todo and the source comments kept.

## 2026-12-23 (334) — [thesis] Limitation on other users of the cluster nodes goes to chapter 7 — uncommitted
- **Decided** (user 2026-12-23, "Chapter 7 instead"): not in 6.2. Closes the open point of (333).
- **Done:** row in `seipl27/Chapter5-8-backlog.md` with the 17 disturbed and the two missing simulations of the draft results (331).

## 2026-12-23 (333) — [thesis] 6.2: computers of the experiments — uncommitted
- **Decided** (user 2026-12-23): "List only the stuff which is actually needed to know", from `experiments/environment.md`.
- **Done:** `seipl27/Text/kapitel6.tex` `sec:val-setup`: the todo on hardware is replaced by the processors, the available cores, Linux and Python 3.14, marked DRAFT; claim E12. Left out: distributions and kernels, RAM and clock speed (cluster: not recorded), Slurm, uv, the other packages. OR-Tools 9.15 is already in 5.4.
- **Open:** the text does not say that other users computed on some nodes during the runs (331); this limitation still needs a place in chapter 6 or 7.

## 2026-12-23 (332) — Computing environment of main3 and ablation2 recorded — this commit
- **Decided** (user 2026-12-23): store the environment data only; the thesis text is not changed.
- **Done:** `experiments/environment.md`: CPU, cores, threads, operating system, Python, package versions with the source of each value. The older runs of the series `main` (378 files) and old job logs copied from the cluster to `results-abaki/`; every result file on the cluster now exists here (compared by name and size).
- **Found:** the ablation ran on the home PC with 4 physical cores (i7-6700K), the main study on nodes with 7 (Ryzen 7 PRO 5750G), both with 8 threads: no comparison across the two.
- **Open:** clock speed and RAM of the Krater nodes (read them in a job with the repeats); the todo on hardware in thesis 6.2.

## 2026-12-23 (331) — main3 on Krater: 151 of 170 runs clean, 19 to repeat, nodes occupied — this commit
- **Decided** (Claude, before any result was read; list recomputed by a second model): a solver run is repeated if, during the attempt that wrote its row, other users took at least 100 % of one CPU in a sample or the 1-minute load went above 8.9. SPT and EDD runs have no time limit and are not repeated.
- **Done:** task on krater16 cancelled at 02:54 (run 44 disturbed). Outside use logged every 2 minutes from 03:05 to 05:42 (`results-krater/foreign-load.log`). Runs 44 and 139 stopped, 17 disturbed rows and their plans moved to `disturbed/` in the cluster worktree (not deleted). Repeat job reviewed (clean), not submitted.
- **Found:** all nodes failed at about 04:37 (`NODE_FAIL`); job 259579 started at 04:40 and repeated the interrupted runs. Clean: daily load 95 complete (30 solver runs), peak load 95 without `ga` seed 105, all 50 rule runs, 42 of 60 undisturbed solver runs. To repeat: 44 83 85 88 89 94 95 96 104 109 110 111 114 119 120 124 129 132 139. Undisturbed seeds clean for all four variants: daily 103, peak 103, constant 102 and 104. From 05:45 to 06:47 no Krater node had a load below 1 although Slurm lists them as idle.
- **Limits:** 52 solver rows were written before the logging began and are judged by their load and spot checks only; this is weak for GA runs, whose own load is about 7. Runs 16, 25 and 131 had short load peaks (8.2 to 8.9) and are kept.
- **Decided** (user 2026-12-23): the draft submission uses all available undisturbed seeds, the 17 disturbed runs included, and names the limitation; the thesis can still change afterwards. Rows and CSVs for it: `results-krater/draft/` (168 runs, `README.md` lists the disturbed ones).
- **Open:** submit the repeats when nodes are quiet, then replace the draft numbers; limitation in the text of chapter 6 or 7; hardware (AMD Ryzen 7 PRO 5750G, 7 cores per run) in chapter 6.

## 2026-12-23 (330) — [thesis] 6.2: table of the planner variants — uncommitted
- **Decided** (user 2026-12-23): "now draft the planner variant table for 6.2".
- **Done:** `seipl27/Text/kapitel6.tex` `sec:val-setup`: `tab:variants` with the eight planner variants (planner at arrivals and after a trigger, phantom orders, start plan, settings), read from the policies of all 15 `experiments/main3-*.json`, and one sentence that points to it, both marked DRAFT. Build clean.
- **Found:** eight variants over the five settings give the 34 combinations and 170 simulations of claim F7. The text of 6.2 now states several things that the table shows as well (which variants run where, the start plans, how the mixed variants differ).
- **Accepted** (user 2026-12-23, "Accepted"): table, sentence and the short names `CP-SAT-P`, `BRKGA-P`, `Mixed`, `Mixed-P`, which chapter 7 uses; both DRAFT markers removed.
- **Cut** (user 2026-12-23, "Cut it"): the sentence in `sec:val-setup` that the mixed variants differ from the CP-SAT variants only in the planner after a trigger and from the BRKGA variants only in the planner at arrivals, since `tab:variants` shows it. No qualifier lost; its `% src` comment stays.
- **Open:** nothing.

## 2026-12-23 (329) — [thesis] 6.1.2: figure of the arrivals per working day — uncommitted
- **Decided** (user 2026-12-23): "Sentence is fine" (reference to `fig:policy` in 5.1, DRAFT marker removed); "now draft the arrival timeline for 6.1.2".
- **Done:** `diagrams/arrival_timeline.py` (new) writes `seipl27/Bilder/arrival-timeline.pdf` from `Days.schedule` of all 15 `experiments/main3-*.json` (input data, no results read) and stops if two configurations of a pattern differ. `seipl27/Text/kapitel6.tex` `sec:val-arrivals`: `fig:arrivals` with caption, and one sentence that points to it before the explanation, both marked DRAFT. Build clean.
- **Found:** the daily pattern differs widely between the seeds (0 to 10 orders on a measured day, always 40 orders and 200 primary parts over the ten days), so the figure shows all five seeds instead of one example. Two days have no order (seed 101 day 10, seed 105 day 3).
- **Accepted** (user 2026-12-23, "They are great"): both DRAFT markers removed.
- **Found (user question: is the peak harder than the daily pattern?):** the disturbances are the same in both: mean factor 1.218, sigma 0.2, and for each seed all operations that both patterns share (about 1810 to 1890 of 2000) have equal draws. The peak has 45 orders and 225 primary parts on the measured days, the daily pattern 40 and 200. Its largest five-day sum is 125 primary parts, that of the daily seeds 101 to 105 is 134, 132, 100, 115 and 140, so three of five seeds have the larger short-term load. Primary parts are only a rough measure of the mill load; computed from the configurations, no main3 results read.
- **Added** (user 2026-12-23, "Add them"): two sentences in 6.1.2 that the peak is not the largest short-term load and that no lighter measured days compensate for its additional orders; text read by the user in the chat, no DRAFT marker.
- **Open:** Chapter 6 now ends on its fifth page (budget of S5: 5). The table of planner variants (6.2) stays proposed.

## 2026-12-23 (328) — [thesis] 5.1: flowchart of the rescheduling policy — uncommitted
- **Decided** (user 2026-12-23, "Yes, draft it"): a flowchart of the policy in 5.1. The arrival timeline (6.1.2) and the table of planner variants (6.2) are proposed, not decided.
- **Done:** `diagrams/policy_flowchart.py` (new) writes `seipl27/Bilder/rescheduling-policy.pdf`, drawn by hand after `control/rescheduling.py` (`execute`, `adapt_plan`, `_reschedule`), not generated from it. `seipl27/Text/kapitel5.tex` `sec:policy`: `fig:policy` with caption and one sentence that points to it, both marked DRAFT. Left out of the figure: the period trigger and the thresholds that main3 does not set, the frozen horizon, promises and phantom orders (the caption says that the limits on the changes are not drawn). Build clean.
- **Found:** the early finish needs no branch of its own, since an operation that ends early always makes the repair run first (`_unaffected`).
- **Accepted** (user 2026-12-23, "The fig is accepted"): DRAFT marker of the figure removed. On the user's request the reference now comes before the verbal explanation; its sentence was reworded ("shows how the policy reacts to an event") and stays marked DRAFT.
- **Open:** nothing in the text (sentence accepted, see (329)). Chapter 5 now ends on its ninth page (budget of S5: 8); chapter 6 stays below its 5.

## 2026-12-23 (327) — [thesis] Chapter 2: backlog consolidated, structure proposed — uncommitted
- **Decided:** nothing yet; the structure waits for the user.
- **Done:** `seipl27/Chapter2-backlog.md`: the table "Comparisons moved out of 4.2" folded into the topic rows (it repeated them), six topics from chapter 5 and the terminology added, line and row numbers replaced by labels and topic names, Sridharan 1987 moved from the leads (it is in Zotero). `seipl27/Text/kapitel4.tex`: six comments and one todo point to the new row names, no text changed. New `seipl27/kapitel2-claims.md` with the structure (four sections, 7 pages), a map of the user's notes and a check that every own claim has a counterpart. Build clean.
- **Found:** (1) Kamali et al. 2022 (`LWQJYR2V`, pp. 2956-2957, read by Claude) simulate printed crowns that stay in one batch over printing, brushing, drying and curing, are split and then matched with the fixture of the implant. This is close to the hedge of 4.2.3 on the carrier ("We found no source ..."); by Claude's reading a batch holds several patients. (2) Rocholl & Mönch 2025 (`PETFSQGM`, pp. 39-40) treat build platforms as s-batches in a two-stage flow shop, with new batches at the second stage. (3) The backlog still gave the removal that waits for a worker as a contrast, although Eguchi 2017 has it and 4.2.3 says so. (4) `$\alpha = FMRJ$` and the release rule are no longer used in chapters 4 to 6.
- **Open:** approval of the structure; whether 4.2.3 narrows its hedge and cites Kamali (C4-13, user); dropping the two unused topics; the unread leads that could overturn a hedge (Shahvari & Logendran 2017, Gomes et al. 2013, Karouma et al. 2026). The shared chat on flow shops was not read (login).

## 2026-12-23 (326) — main3 on Krater: daily load 95 complete, follow-up job and one more node — this commit
- **Decided** (user): commit `scripts/slurm-krater.sh` ("Yes, commit it"); queue a follow-up job for the runs missing at the 12 h limit ("Yes, queue it"); use the two job slots that Abaki left free ("Can't we use 15 nodes now?").
- **Done:** script committed (`55b4dc2`). Daily load 95 complete on 2026-12-22 at 23:18 (40 rows), copied to `results-krater/`, all rows parse. Job 259579 (13 tasks, 6 h, fresh claims) starts after 258247 and 258294. Job 259580 (4 tasks, 4.5 h, claims of 258247, deadline 05:33): krater17 runs, krater11-13 stopped at the check (508-786 % foreign CPU). Both submissions reviewed by a second model first.
- **Found:** in the 40 runs no gap above 5 s (one beat per second) and no foreign load in the checks every 10 minutes; load means 4.6-7.7 for solver runs, about 1.2 for rule runs. Nothing evaluated.
- **Open:** after the last job, check that all 170 rows parse (the row write is not atomic), and check gaps and load of the other 130 runs; repeat disturbed ones. How to judge the phantom variants (broken promises, print starts per working day) is to be decided before their results are read. ablation3 (313) waits for this check.

## 2026-12-23 (325) — [thesis] 6.5 (verification) cut to one paragraph — uncommitted
- **Decided** (user 2026-12-23): "Replace it but add a todo with 'drop it?'. No need for darft marker, read it." Whether 6.5 stays is open.
- **Done:** `seipl27/Text/kapitel6.tex` `sec:val-verification` replaced; one sentence on what is validated added to the chapter intro; in 5.4 the reference of "R10 is therefore met only in part" to 6.5 became a todo for the limitations in chapter 7. Claims H2 to H6, three new backlog rows (spread between repeats, early starts, recount of the main3 metrics).
- **Found:** the oven test with three plates per run is a toy instance (`tests/test_batches.py`, capacity set to 3; the case has 2). The new text uses the test on `data/generator/fidentis.json` instead (capacity 2, ten orders, unscaled; one mill and two workers, so not the instance of the study). The tests behind the new text passed again on 55b4dc2.
- **Removed:** the repeat of the dispatching rules on older code with its todo (5.4 states the repeatability).

## 2026-12-22 (324) — [thesis] Chapter 6: 6.4 accepted — uncommitted
- **Decided** (user 2026-12-22): "6.4 is fine too, remove draft comments".
- **Done:** 2 `% DRAFT(claude)` markers removed in `seipl27/Text/kapitel6.tex` `sec:val-ablation`; its missing todo and the source comments kept. 6.5 and the appendix stay drafts.

## 2026-12-22 (323) — [thesis] 6.4: noise rule dropped — uncommitted
- **Decided** (user 2026-12-22, "This is too much overengineering", on the replacement rule proposed after (322)): no decision rule in the text. The ablation reports the difference per seed, descriptively like the main study.
- **Done:** sentence deleted in `seipl27/Text/kapitel6.tex` `sec:val-ablation`, claim G4. The rule was fixed in (246) and is dropped after the results were seen; chapter 7 reports the six differences and the difference of the repeat.

## 2026-12-22 (322) — [thesis] 6.4: stale todo replaced; the noise rule does not work for tardy days — uncommitted
- **Done** (user 2026-12-22): `seipl27/Text/kapitel6.tex` `sec:val-ablation` points to chapter 7 for the results instead of the todo "running since 2026-12-21"; claim G7.
- **Found:** `full-repeat` minus `full` is 0 measured tardy days on seed 101 (both 0), so by the rule of (246) and claim G4 every mean difference other than 0 is above the noise. `no-stability` minus `full` (mean -0.7; 0, 0, -1, 0, -4, 1) would then count as an effect, whereas (308) reports no detectable effect, from the mixed signs and p 0.75. The rule as written contradicts the reading in (308).
- **Open:** which rule 6.4 states (user). Any change comes after the results were seen, and the text has to say so.

## 2026-12-22 (321) — [thesis] Chapter 6: 6.3 accepted — uncommitted
- **Decided** (user 2026-12-22): "6.3 is fine too, remove draft comments".
- **Done:** 2 `% DRAFT(claude)` markers removed in `seipl27/Text/kapitel6.tex` `sec:val-metrics`; its missing todo and the source comments kept. 6.4, 6.5 and the appendix stay drafts.

## 2026-12-22 (320) — [thesis] 6.3: tardy days of all orders next to overtime, scope of every metric — uncommitted
- **Decided** (user 2026-12-22, pasted proposal): `measured_tardy_days` stays the primary metric; `tardy_days` (all orders) is reported next to `overtime`, which has the same scope. Rejected: overtime on the measured days only (measured orders are still in production after the last measured day, warm-up orders on the first ones, so a variant that moves overtime out of the window would look cheaper) and overtime per order (it is counted per worker and day).
- **Post hoc:** yes. When `tardy_days` was added, the measured tardy days of three main3 simulations (seed 101, `cpsat`, `ga`, `rule`) were known from (307); that these are `measured_tardy_days` was checked against the main2 rows quoted there. The `tardy_days` values of main3 were not read in this pass. The text says that this metric was added after the first results.
- **Done:** `seipl27/Text/kapitel6.tex` `sec:val-metrics` (opening sentence, overtime sentence replaced by two, the list of further metrics split by scope); claims F2, F3, F6 changed, F2a new. No rerun: every row has the column.
- **Qualifiers removed:** "which limits the comparison of the two" (no longer true with the second metric).

## 2026-12-22 (319) — [thesis] Chapter 6: 6.2 accepted — uncommitted
- **Decided** (user 2026-12-22): "6.2 is fine too, remove draft comments. Keep the missing comments".
- **Done:** 3 `% DRAFT(claude)` markers removed in `seipl27/Text/kapitel6.tex` `sec:val-setup`; its 2 missing todos and the source comments kept. 6.3 to 6.5 and the appendix stay drafts.

## 2026-12-22 (318) — [thesis] Chapter 6: intro and 6.1 accepted — uncommitted
- **Decided** (user 2026-12-22): "6 intro and 6.1 is fine. Remove draft comments".
- **Done:** 8 `% DRAFT(claude)` markers removed in `seipl27/Text/kapitel6.tex` (chapter intro, `sec:val-setting`); source comments and todos kept. 6.2 to 6.5 and the appendix stay drafts.

## 2026-12-22 (317) — [thesis] 6.2: disturbed against undisturbed settings — uncommitted
- **Decided** (user 2026-12-22): point 4 of [25](25_research-questions-experiments.md) §6 is stated in chapter 6.
- **Done:** one sentence in `seipl27/Text/kapitel6.tex` `sec:val-setup`. Beyond the mean and the variation of the durations named in file 25, it also names the start offsets and the triggers, which change with the setting too.

## 2026-12-22 (316) — [thesis] 6.1.3: planners do not know the mean factor — uncommitted
- **Decided** (user 2026-12-22, "Add it"): point 2 of [25](25_research-questions-experiments.md) §6 is stated in chapter 6; intended since (175), A3.
- **Done:** one sentence in `seipl27/Text/kapitel6.tex` `sec:val-disturbances`.

## 2026-12-22 (315) — [thesis] 6.2: reason for the mixed variants from [25](25_research-questions-experiments.md) §3 — uncommitted
- **Decided** (user 2026-12-22): the reason is the setup envisioned for production (§3), not the one derived from the configurations in (310).
- **Done:** `seipl27/Text/kapitel6.tex` `sec:val-setup`: two sentences with the reason and its limit, the sentence "help to locate" cut; limitation row in `seipl27/Chapter5-8-backlog.md`.
- **Checked** (file 25): orders per day of the daily pattern for seeds 101, 102, 105; the times between complete reschedulings in ablation2 `full` (740 gaps, median 71 min, 13 % within 5 min, 33 % within 30 min).
- **Found:** (a) print starts per working day follow the arrivals (ablation2 `full`, seeds 101-106), and their total is fixed by the orders, so for the phantom pairs only a paired comparison of their distribution over the days says something, not the mean. In seed 102 the one day without a print start has two orders on the day before, not many. (b) The metrics of 6.3 were fixed in (291), before the first main3 rows of (303) and (307); the phantom metrics of (314) came after them and after the main2 phantom comparison, which the text must say if it uses them.
- **Open:** the other points of file 25 for chapter 6 (user): planners plan with nominal durations at 95 %, metrics of the phantom pairs, undisturbed against 95 %.

## 2026-12-22 (314) — [thesis] Research questions, reasons for the planner variants, metrics of the phantom pairs — uncommitted
- **Decided** (user 2026-12-22): the phantom pairs are judged by broken promises and print starts per working day ("yes, both"), with tardy days next to them; decided before this session read any main3 phantom result. The points for the thesis go into `math/`.
- **Done:** [25](25_research-questions-experiments.md) (new), row in [README](README.md). No change in code or thesis.
- **Found:** the reason for the mixed variants, missing according to (310), is in a chat of 2026-11-29 (user): CP-SAT gets more time at the start and at arrivals, the GA suits rescheduling during production better. The user confirmed it as the setup envisioned for production, with up to 30 minutes for CP-SAT; main3 gives 60 s, since 30 minutes would make the runs far too long.
- **Open:** approval of the four research questions (user); `seipl27/Text/kapitel6.tex` `sec:val-metrics` lacks the print starts, and `sec:val-setup` lacks this reason for the mixed variants; print starts and the days of the promises after the due date (M12) are not computed for main3; [23](23_metrics.md) gets the print starts once they are implemented.

## 2026-12-22 (313) — Third ablation run (ablation3): cost of the stability rule at the peak load, design fixed before the runs — this commit
- **Question:** in ablation2 ((308)) `full` and `no-stability` were both close to 0 tardy days, so a cost of the stability rule could stay hidden. Does it cost tardiness when more orders are tardy?
- **Decided** (user 2026-12-22): run it, on the Krater nodes after main3 ("Yes, start it"; "Yes, but before pushing it discuss with the timo vision experimente"). Agreed with that session: the rest of main3 and its repeats go first, no dependency on its jobs (it would fire when a time limit cuts them), submission once main3 is complete and checked.
- **Design:** `experiments/ablation3-peak-load95.json` (hash d06894b10a02): the policies `full`, `no-stability` and `full-repeat` of ablation2 unchanged, the peak days of main3-peak-load95 (10 measured days, 45 measured orders) with 7 run-out days, seeds 101-106, the repeat on 101: 13 runs, one per node at a time, 30 s / 60 s per call. No `no-triggers`: that result is clear.
- **Metrics and comparison:** as fixed in (246). Only rows of ablation3 are compared with each other (one node type). Reported as well: the range of the six differences and the measured orders that finish after the last arrival (7 run-out days may be too few at the peak load).
- **Limits, known before:** with six seeds the smallest two-sided p is 0.031, and only if all differences have one sign; a result that is not significant does not show that stability costs nothing.
- **Done:** `ablation3_config` in `scripts/make_ablation_experiments.py`; `scripts/run_ablation.py --run <policy>-<seed>` for one run; `scripts/slurm-ablation3.sh` after the main3 script for Krater (heartbeat, repeat of paused runs, shared claims, check for foreign processes), own worktree `ablation3`. Smoke run of `no-stability` 101 on the laptop passed. Second-model review (Sonnet): two errors, both fixed (redirect in the submit command; merging with `run_ablation.py` would have repeated the rows of other hosts). No change in `src/`.
- **Open:** submission and results; whether they still go into chapter 7 or only into the defense (user).

## 2026-12-22 (312) — Results of the presolve and the deterministic-time measurements added to the repository — this commit
- **Decided** (user 2026-12-22, "Commit both"): both folders are tracked. Earlier (user 2026-12-21): the planners keep wall-clock limits, provided the thesis states the hardware and software.
- **Done:** `results/cpsat-presolve/` (cited by [12](12_cp-sat.md) §6, [24](24_rerun-changes.md) and `cpsat.py`, but not tracked until now) and `results/dtime-limits/`, copied from branch `claude/brave-roentgen-d8f7a9` (`5b7caa1`, `e7cdcd0`). The branch itself is not merged; its protocol entry is replaced by this one. Both measured on 2026-12-21 on the laptop under load from other sessions. No change in `src/`.
- **Found** (`results/dtime-limits/README.md`, OR-Tools 9.15.6755, 4 captured calls of `main2-daily-load95`): deterministic time is not a clock: 1 worker searches at 23 to 32 s per unit, and 8 workers accrue it 5 to 8 times faster per wall second. 1 worker kept the start plan on every call from 1065 operations on, even with 10 units per call. 1 worker with `interleave_search` and 30 units per call is reproducible and improved the three large calls, but took 300 to 370 s per call. The presolve findings are in the entry that turned probing off.
- **Open:** nothing for the runs. The captured calls used by both studies lie in a session scratchpad, not in the repository, so the measurements cannot be repeated from the repository alone.

## 2026-12-22 (311) — [thesis] 6.1.1: scaled durations and assumed parameters stated — uncommitted
- **Decided** (user 2026-12-22): the thesis has to state that the durations of the case are shortened, in 6.1.1 and in the limitations.
- **Found:** 6.1.1 said that the parameters "come from the case". Against `data/generator/fidentis.json@8d46244`, the instance also differs in the mills, the workers and the plates (size, one due date per plate), and the due rule is the 5th cutoff instead of 10 working days ([21](21_instance-generator.md) §6). The 194 % of (115) holds for the milling times before (119) and larger plates, so the text gives no number for the unscaled load.
- **Done:** `seipl27/Text/kapitel6.tex` `sec:val-instance` (sentence replaced, four added), one row in `Text/anhang-experiments.tex`, claim A4 corrected, limitation sentence for chapter 7 drafted in `Chapter5-8-backlog.md` (the chapter does not exist yet).

## 2026-12-22 (310) — [thesis] Chapter 6: reasons for the arrival patterns and the planner variants — uncommitted
- **Decided** (user 2026-12-22, "Add both", on Claude's proposal in the pass after (309)): 6.1.2 gives a reason for the constant and the peak pattern, 6.2 for the phantom pairs, the mixed variants and the dispatching rules.
- **Done:** `seipl27/Text/kapitel6.tex` `sec:val-arrivals` and `sec:val-setup`. The mixed-variant claim was checked against `experiments/main3-daily-load95.json@8d46244`: the arms differ only in `planner`, `triggered` and `patience`.
- **Note:** the reason for the mixed variants follows from the configurations; no earlier entry records why they were introduced.

## 2026-12-22 (309) — [thesis] 6.1.2: reasons for the warm-up, the run-out and the daily pattern — uncommitted
- **Decided** (user 2026-12-22): the text gives the reason for the setup: warm-up and run-out simulate a running production, and the daily pattern depicts usual production, where each day can bring a different number of orders.
- **Done:** `seipl27/Text/kapitel6.tex` `sec:val-arrivals`, two sentences. The text claims no steady state (not tested for main3) and "is meant to resemble" for the daily pattern, since its spread is not fitted to case data ([07](07_order-arrivals.md) §3b).
- **Open:** whether 6.1.2 and 6.2 also give a reason for the constant and peak patterns and for the planner variants (user).

## 2026-12-22 (308) — Ablation of the rescheduling policy: results of ablation2 — runs on 0792dcf, evaluation in this commit
- **Done:** all 19 runs of (271) finished on the home PC on 2026-12-22 at 18:30 (one commit, one configuration hash 9390db5fb9b9, one host; the same number of orders and operations in every arm of a seed). Copied to `results/ablation2-pc/` (checksum compared). `compare.py` there computes the comparison fixed in (246): arm minus `full` per seed, exact sign-flip p on the mean, six seeds; output in `compare.log`.
- **Found, triggers** (`no-triggers` minus `full`): measured tardy days 27/40/62/59/53/47 against 0/4/1/0/5/0, mean 48 against 1.7, difference +46.3, p 0.031 (all six seeds). 109 of 120 measured orders tardy against 9. Tardy days after the promise 53.3 against 8.7 (p 0.031). Price of the triggers: 124 reschedulings per run instead of 16, planner time 3641 s instead of 866 s, 5238 near-term changes instead of 610, overtime 3540 min instead of 2399 (p 0.031 each).
- **Found, stability** (`no-stability` minus `full`): measured tardy days 0/4/0/0/1/1 against 0/4/1/0/5/0, difference -0.7, mixed signs, p 0.75: no detectable effect on tardiness. Near-term changes 14406 against 5238 per run (p 0.031), share of the near-term operations changed 84 % against 56 % (p 0.031; small by construction with the horizon, (M11)). Reschedulings 216 against 124 (p 0.031), planner time 6404 s against 3641 s. Tardy days after the promise 12.2 against 8.7, p 0.16: no detectable benefit of the promises. Overtime -333 min with one sign in all six seeds (p 0.031), but the one repeat of `full` differs by +424 min, so by the rule of (246) no detectable effect.
- **Noise:** `full-repeat` minus `full` on seed 101: tardy days 0, promise tardy days +2, near-term changes -241, reschedulings +3, overtime +424.
- **Limits:** (a) Both arms of the stability comparison are close to zero tardy days, so a small cost could stay hidden; the result holds for this load only. (b) `no-stability` removes horizon, promises and an objective level together (246), and it gets more reschedulings and more planner time, so its count of changes contains both more calls and more changes per call (67 against 42). (c) `no-triggers` also gets less planner time; the comparison is the triggers with their computation, not at an equal budget. (d) 1/1/3/4/5/3 of the 20 measured orders per seed of `no-triggers` finished after the last arrival, where load is lower and nothing reschedules; none in the other arms. (e) One repeat on one seed is a weak measure of noise. (f) `measured_buffer_shortfall` counts a tardy order against the later cutoff it ships with, so it does not rank `no-triggers`. (g) p values not corrected for the two comparisons or the several metrics.
- **First ablation:** there `no-stability` had far fewer tardy days (131/100/80 against 6/13/0, seeds 101-103, 80a3ed3); that cost is not seen here. Between the two runs the horizon (one day to a half shift), the dispatcher (264), the start plans (265), the time limits and the number of measured days changed, so the difference cannot be credited to the half-shift horizon alone.
- **Open:** thesis chapter 7 (ablation part) takes the numbers from `compare.log`.

## 2026-12-22 (307) — main3 runs on the Krater nodes: test clean, full job 258247 submitted, busy nodes dropped — uncommitted
- **Decided** (user 2026-12-22): prepare the full run on Krater ("prepare the full run on Krater already"); submit once both test runs end without a pause and the estimate fits 12 h ("Yes"). Claude withdrew the go-ahead when `cpsat` ran long, asked for an 18 h limit, and submitted at 12 h without the answer when `cpsat` ended and the estimate fitted again.
- **Done:** test job 257788, rows valid, longest gap 4 s: `cpsat` 101 8562 s (237 reschedulings, 151 in main2; median 30.7 s per call), `ga` 101 5139 s (155), `rule` 101 855 s. `scripts/slurm-krater.sh`: shared claims per run, rows skipped, paused runs repeated (3 tries), a node stops after two failures, hardware check, order daily load 95, peak load 95, undisturbed, seed by seed. Job 258247 (`--array=0-12 --time=12:00:00`, krater01-15 excluded), 17:34. Tasks 3-5 cancelled at once (krater20-22: another user's processes outside Slurm, 600-1000 % CPU), their claims (26, 61, 71) freed; script extended by `CLAIMS` and a check for foreign CPU before every run. Jobs 258294 and 258297 as replacements: krater30 clean, krater31-34 busy, stopped by the check. Every submission reviewed by a second model (Sonnet) first. 11 nodes run.
- **Found:** Slurm shows these nodes as idle although others compute there over ssh. The ten tasks of 258247 run the script without the foreign-CPU check. Tardy days, seed 101, main2 (Abaki) against main3 (Krater): `cpsat` 281 / 78, `ga` 220 / 26, `rule` 216 / 176; one seed, other hardware, code and settings, no conclusion.
- **Open:** at the end check all 170 rows for pauses and foreign load (beats, `slurm-logs/`) and repeat the disturbed ones; Abaki job 256012 (same 170 runs) had started at 18:31 and was cancelled around 20:00 without a finished row (user: "You can kill the jobs on abaki"; command reviewed), so there is no backup; the thesis must name the Krater hardware (one Ryzen 7 PRO 5750G per run, 7 cores available) if these rows are used; `results-krater/` is not in `.gitignore`.

## 2026-12-22 (306) — [thesis] Lead-in sentences between section and subsection; 4.1 gets one — uncommitted
- **Decided** (user 2026-12-22, "Yes, add it", on Claude's proposal): a section gets a lead-in only if it has subsections, and the lead-in says something the chapter intro does not (relation of the subsections, a shared term, a decision for all of them). Sections without subsections need none.
- **Done:** `seipl27/Text/kapitel4.tex` `sec:model-process`: "Several requirements on the planner follow from the process chain of the case, and the scope states what the model leaves out and what it assumes." The proposed wording ("The process chain of the case gives rise to the requirements ...") was narrowed after reading 4.1.2 and 4.1.3: R1, R2 and R8 do not follow from the process chain, and the scope also covers assumptions. In chapters 4 to 6 every section with subsections now has a lead-in.

## 2026-12-22 (305) — [thesis] Chapter 6: section "Aims and Scope" dissolved, chapter intro drafted — uncommitted
- **Decided** (user 2026-12-22: "Definitley dissolve it, but we need something as intro, similar to chapter 4 and 5").
- **Done** (`seipl27/Text/kapitel6.tex`, main checkout): claims A1-A2 are now an intro directly under the chapter heading, with one roadmap sentence per section; the scope paragraph (A4-A7: one synthetic instance, no shop-floor test, no benchmark instances) moved unchanged to the start of `sec:val-instance`. Label `sec:val-aims` removed (no cref used it). Sections renumbered: Instance, Arrivals and Disturbances 6.1, Planner Variants and Settings 6.2, Metrics and Comparison 6.3, Ablation 6.4, Verification 6.5; headings of `kapitel6-claims.md` follow. Section numbers in older entries, in `review-notes/ch6-reviews.md` and in (304) ("6.4" = `sec:val-metrics`) are the old ones.
- **Qualifiers removed:** none. Dropped sentence: "The chapter sets up this study for the research questions." (the todo for the cref to chapter 3 stays). "with and without phantom orders" for CP-SAT and the BRKGA is stated in `sec:val-setup`.
- **Added later** (user 2026-12-22: "copy the F7–F14 block into main"): the open draft claims F7-F14 of (304) copied from the worktree into main's `kapitel6-claims.md`, heading now "6.3 add-on"; status unchanged (draft, open, not approved).
- **Added later** (user 2026-12-22: at least a small sentence between section and subsection, as in the other chapters): two lead-in sentences in `sec:val-setting`, same instance in the main study and the ablation, and what a setting is.

## 2026-12-22 (304) — [thesis] Chapter 6: claims for the comparison rule of 6.4 drafted, open (worktree `chapter-6-writing-review-dde5b1`) — uncommitted
- **Decided** (user 2026-12-22): planner variants and settings stay in ch. 6 (outline 6.3, claims E1-E14); "draft the claims for the comparison rule in 6.4. But keep it still open. This might change, when we actually look at the data."
- **Done:** `seipl27/kapitel6-claims.md`, section "6.4 add-on": F7-F14 (34 variant-settings, 170 simulations; pairs per question; rules differ from the search planners in planner and start plan; undisturbed vs disturbed only descriptive, utilization and variation change together; per-seed differences of measured tardy days with overtime; no winner from overtime alone; no repeats in main3, so per-seed differences are not read as effects; planner time next to CP-SAT vs BRKGA). Status draft, not approved, no prose. Caveat recorded: a row changed after the main3 rows are seen must be reported as chosen after the results. Cross pass C-4 marked accordingly in `review-notes/ch6-reviews.md`.
- **Open:** the user's answers to the questions in the F8, F11, F12, F13 rows (F13: possible repeat run needs a Slurm review).

## 2026-12-22 (303) — Test of the main3 runs on the pool nodes (Krater), job 257788 — uncommitted
- **Decided** (user 2026-12-22): test the Krater nodes ("Yes, prepare the test on the Krater nodes"), because job 256012 starts late (Slurm's estimate 22:12, one node first) and the Hetzner account's limit is 17 (user; read as dedicated vCPUs), too few for a CCX53. No email to the RBG. The full run on Krater is not decided.
- **Done:** `scripts/slurm-krater.sh` (one run at a time per node; a heartbeat per second beside each run, a gap over 5 s counts as a pause and moves the row to `paused/`; highest load logged). Tested on the laptop with stubs (normal, paused, failed run). Second-model review (Sonnet): one blocking point, `--exclude` unquoted under zsh, fixed as it proposed; otherwise clean. Worktree `~/simulation/.worktrees/main3-krater` at `0792dcf`; job 257788, 3 array tasks, 3 h limit: `main3-daily-load95` `cpsat` 101 and `ga` 101, `main3-rule-daily-load95` `rule` 101. Job 256012 stays queued, its worktree is untouched.
- **Found:** the RBG page (read 2026-12-22) allows 15 running and 30 submitted jobs per user, names a thesis as a reason for higher priority, and pauses pool jobs while a user is logged in at the machine; it does not name the partitions Krater and AMD. krater16-18: AMD Ryzen 7 PRO 5750G, 14 CPUs visible to the job.
- **Open:** the test results (speed, pauses, foreign load); the full run needs its own review and the user's OK. All 170 runs must come from one machine type, so the thesis would name the Krater hardware (section on the experiment setup in chapter 6).

## 2026-12-22 (302) — [thesis] Chapter 6 prose copied into the main checkout, S7 and review fixes applied — uncommitted
- **Decided** (user 2026-12-22 in the timeline session, "Send both", relayed by that session): copy the chapter 6 prose of worktree `chapter-6-writing-review-dde5b1` into the main checkout, keep the S7 edits of main, apply findings 1-4 of the review of the prose and a rewording of the exploratory sentences. Reason for the rewording (relayed): the user did not look at the main2 results; the sentence is about the design.
- **Done:** copied `Text/kapitel6.tex`, `Text/anhang-experiments.tex`, `kapitel6-claims.md`, `review-notes/ch6-reviews.md` (main's former versions backed up outside the repo; no other worktree file copied). S7 re-applied: three limitation todos and claims A5, A6, G4a, H6 point to chapter 7 (or chapter 8 for future work). `sec:val-ablation`: approved claim G4 restored (primary metric measured tardy days; a mean difference no larger in magnitude than the difference between `full` and `full-repeat` is reported as no detectable effect; review R1-15); "to show the variation between repeated simulations" replaced by "It gives one difference between two simulations with the same seed, not a spread" (R1-24). `sec:val-setup`: "After a trigger, the planner has 30 seconds" -> "CP-SAT and the BRKGA have 30 seconds" (R1-21; the rule configs have no `trigger_time_limit`); new sentence: the dispatching rules plan without an objective, so for them the promises are only measured (`experiment.py:411@0792dcf` `dispatch_planner(sequencing, ect)`, `:432-433@0792dcf` `stable_planner` wraps every planner, `:485-486@0792dcf` measured broken promises). `sec:val-metrics` and `sec:val-ablation`: "revised after the results ... had been seen" -> "revised based on the results of an earlier study/ablation on the same seeds"; the exploratory label stays. Two lines appended to `ai-log.md`.
- **Qualifiers removed:** "had been seen" (both exploratory sentences, on the user's instruction above). Added: "CP-SAT and the BRKGA" (30 s), "only measured, not planned against", "one difference ... not a spread".
- **Open:** C-1 (5.3.4) with the Section 5 session, C-2 (4.2.7) on the chapter 4 card; the other open shoulds of `review-notes/ch6-reviews.md`. The worktree still holds its old copies.

## 2026-12-22 (301) — [thesis] Chapter 5 intro drafted (flow review W1) — uncommitted
- **Decided** (user 2026-12-22: "Draft the chapter 5 intro"): drafted directly from the proposed fix of W1, no separate claim list. Then "Drop contribution clause": the intro no longer calls the policy a contribution of the thesis; the claim stands only in 5.1.
- **Done:** `seipl27/Text/kapitel5.tex`, seven sentences before `sec:policy`, marked `% DRAFT(claude)`: the role of the policy, the planners as the compared solution methods that run under it (D1), roadmap of 5.1 to 5.4. No claim beyond 5.1 to 5.4 and D1; the C4-13 hedge stays in 5.1, the no-novelty sentence on keys and decoder in 5.3. CP-SAT is now introduced as a constraint programming solver before 5.1 names it (X2). W1 and X2 marked in `kapitel5-flow-review.md`. Built in a private outdir, clean; chapter 5 still ends on printed p. 36.
- **Qualifiers removed:** none.
- **Accepted** (user 2026-12-22: "Accept both"), after two rewordings: both strategies named, cref to chapter 6. The same answer accepts the corrected sentence on worker qualification in 5.3.4 (Section 6 finding C-1: all workers are equally qualified in main3).

## 2026-12-22 (300) — Hetzner fallback for the main3 runs prepared; job 256012 stays queued — uncommitted
- **Decided** (user 2026-12-22: "Keep it queued and prepare hetzner fallback"). The switch point (no task started by Thu 2026-12-24 18:00) and "all 170 runs on Hetzner, a table of its own" are Claude's proposal in [scripts/hetzner.md](../scripts/hetzner.md), not yet confirmed.
- **Done:** `scripts/hetzner.sh` (`up`, `status`, `pull`; one snapshot of `0792dcf`, two lanes of `slurm-array.sh` per CCX53), `scripts/hetzner.md`, a line in `scripts/README.md`, `results-hetzner/` in `.gitignore`. Tested against a fake local server (`ssh`, `lscpu`, `nproc`, `uv sync` stubbed, `DRY=1`): 170 runs listed in two lanes, commit `0792dcf`, one commit of history, clean `src`; a server with one thread per core is refused; `pull` merges. The digest of `main3-daily-load95` on the laptop equals the cluster's (a6c900687535, (282)). The review (advisor) found that the `uv` install line ran nothing (`| sh </dev/null` overrides the pipe; the test had a `uv` stub in place): fixed and retested on a fresh fake server, installer runs, 170 runs listed. Also from the review: one running task by Thursday means no switch; `status` counts `uv run` processes only. On the user's request ("make the guide a bit more verbose. The single steps included") `hetzner.md` rewritten as numbered steps (account and limit, consent, decision, rehearsal, real run, watching, deleting, problems); `pull` no longer fails before the first finished run (tested on the fake server). Per the [Hetzner server FAQ](https://docs.hetzner.com/cloud/servers/faq/) a limit increase needs a month as a customer and a paid first invoice, so a new account with a limit below 32 dedicated vCPUs rules the fallback out.
- **Found:** at 2026-12-22 job 256012 was pending, Slurm's estimated start 2026-12-22 22:12.
- **Open:** not run on a real server (bootstrap with `uv` and the CPU topology of a CCX53 unchecked); the account's dedicated-vCPU limit; Fidentis's consent to their data on a third-party server (the uploaded tree also holds the full case `data/generator/fidentis.json`); renting itself (user).

## 2026-12-22 (299) — Uncommitted `math/`, running example and small results checked against the code and staged — this commit
- **Decided** (user 2026-12-22): check the new protocol entries for missing parts, dates and commits; compare the edited `math/` files and the docstring of `cpsat_planner` with the code and stage them if they hold; add the running example (instances, diagrams, tests); small results are committed, big result data is not.
- **Done (protocol):** the entries (193) to (298) that were not committed yet, read in full. Every entry has a date and the numbers have no gap. The commit is filled in for 75 entries; `seipl27` hashes are assigned by the content and the dates of the commits of that repository. Entries that still say "uncommitted" are not committed in `seipl27`. Open points that are closed by now are marked in (218b), (236), (238), (243), (261), (264), (265), (267).
- **Done (`math/`):** compared with the code at `0792dcf`. Corrected: [01](01_basic-fjsp.md) sources still called the legend of Brucker's Table 6.8 unverified (the user checked it on 2026-12-18); [05](05_rescheduling-frozen-part.md) §7 still named the one-day horizon as own (contradicts (290)) and §3 cited old lines of `control/stability.py`; [14](14_genetic-algorithm.md) §3b described the kept plan as limited to calls after a disturbance, named a test that no longer exists and did not say that `main3-*` gives the GA 30 s; [24](24_rerun-changes.md) status of R3 to R8, R12, R13; [README](README.md) ranges (M1–M12, R1–R13); [references](references.md): six sources cited in 01 and 05 were missing (metadata from the Zotero export `seipl27/Bib/stud77.bib`). Change-log rows carry the code commit where there is one.
- **Checked:** docstring of `cpsat_planner` agrees with `_new_solver` (no `interleave_search`) and with the measurements in [12](12_cp-sat.md) §7. `tests/test_running_example.py` 1 passed, `tests/test_running_example_sections.py` 4 passed. The page numbers of the sources were not checked again.
- **Not committed:** plan histories (`results/**/plans/`, ignored) and `results/ablation-pc/run.log` (6.5 MB of warnings); `experiments/main2-edd-*.json` and `experiments/ablation-halfshift-daily-load95.json` (never run, replaced by `main3-edd-*` and `ablation2`).
- **Found:** the docstring of `planners/repair.py` still words the gap case as "unless its blocker now ends later"; the code moves the operation only if a blocker now ends after its planned start ([05](05_rescheduling-frozen-part.md) §3, open since (219)).
- **Open:** that docstring; whether the unused configurations are deleted; replace "the commit of (299)" by its hash if wanted.

## 2026-12-22 (298) — [thesis] Chapter 6 prose: detail rounds 1 and 2, cross pass, stop (worktree `chapter-6-writing-review-dde5b1`) — uncommitted
- **Decided** (user 2026-12-22, /loop: "If it has no more must fixes, you are done ... Follow the rules in claude md precisely"): rule 8 applies, so one detail round, a second round on changed lines, one cross pass, then stop. Claude applied musts and fixes of a minute or less; findings that add claims not on the approved list (rule 1) or touch ch. 4/5 stay open for the user. Table with A/R: `seipl27/review-notes/ch6-reviews.md`.
- **Done** (`Text/kapitel6.tex`, `Text/anhang-experiments.tex`, worktree only): bullets turned into prose, every paragraph `% DRAFT(claude)`. Prose-stage corrections in `kapitel6-claims.md` "Prose stage": B4 (12 of 19 steps without a machine are s-batch steps), B7 verify closed (`arrival_generator.py:285-289@0792dcf`), E9/H4 verify todos turned into `\todo{missing}`, F4 qualified ("with this test"), dedup with ch. 5 by crefs. Round 1 (8 musts): `sec:model-formal`; order metrics only on measured orders; daily pattern draws counts (Poisson) and sizes (`arrival_generator.py:210-226@0792dcf`); backlog orders bound at t = 0; "load" -> "target utilization" (term); `_fits_shift` lets a share start during overtime (`des.py:518-522@0792dcf`); appendix group "Runs" -> "Simulations"; ablation "results ... had been seen" restored. Round 2 (1 must): P(no offset) is not 0.5 because the uniform offset includes 0 (`scenario.py:59@0792dcf`). Cross pass (C-3 must): 6.1 no longer says the study tests model and policy; the main study compares planners under the policy, the ablation varies two parts, 6.6 checks the implementation. Long todos inline (layout). `full-repeat` only seed 101 confirmed (`scripts/run_ablation.py:25@0792dcf`). Build clean, lint clean for ch. 6; ch. 6 on printed pp. 37-40 (about 3.3 pages of 5). Main checkout's `kapitel6.tex`, `kapitel6-claims.md`, `anhang-experiments.tex` unchanged since the copy (hashes checked), so nothing to fold in.
- **Qualifiers removed:** none. Wording replaced: "load 0.95" -> "target utilization of 0.95"; "starts on time" -> "draws no start offset"; "a run without a start plan stops" dropped in ch. 6 (stated in 5.2.2). Added: "with this test", "of the orders", "on small test instances", "at or after".
- **Open:** musts outside ch. 6: C-1 (ch. 5 5.3.4 "Our workers differ in their qualification" vs all workers qualified in the study), C-2 (ch. 4 "benchmark instances" sentence). Shoulds needing the user: C-4 (variant table, simulation count, comparison rule for ch. 7), C-5, C-11, C-13, C-15 and the rest in `ch6-reviews.md`; cref table for ch. 4/5 todos in `kapitel6-claims.md`. Worktree files not committed and not merged into the main checkout.

## 2026-12-22 (297) — [thesis] Chapter 6: bullets to prose (worktree `chapter-6-writing-review-dde5b1`) — uncommitted
- **Decided** (user 2026-12-22, /loop request: "Write chapter 6 in a similar fashion ... Take the claim list of chapter 6 as starting point and keep the page count in mind", reviews per CLAUDE.md rule 8). Approved list: `seipl27/kapitel6-claims.md` (291), with D9-D11 and H1 as moved in by (296). Prose starts from the bullets of `Text/kapitel6.tex` as of (296).
- **Done:** the worktree got the uncommitted thesis files of the main checkout (copies, main checkout unchanged); only `Text/kapitel6.tex`, `Text/anhang-experiments.tex`, `kapitel6-claims.md` and `ai-log.md` are edited there. Details and qualifiers removed: see the entry of the prose pass that follows this one.

## 2026-12-22 (296) — [thesis] Chapter 6 picks up the two 5.4 items of (294) — uncommitted
- **Done** (message of the session "Section 5.4: Implementation in prose"): `seipl27/Text/kapitel6.tex` `sec:val-disturbances` gets the worker rules of the simulation (shift fit, started share finished, postponed break, worker swap as an assumption about the factory), `sec:val-verification` the CP-SAT makespan vs complete enumeration on small instances of the base model; text verbatim from `Chapter5-8-backlog.md` part A. Claim list: D9-D11 added, H1 rewritten, both marked "moved from 5.4". Build and lint clean; chapter 6 now about 4.9 pages (printed pp. 37-41), at the S5 limit.
- **Qualifiers removed:** none ("only within the shift", "even past this limit", "if it fits before their own next one", "an assumption about the factory", "small instances", "of the base model" kept).

## 2026-12-22 (295) — [thesis] 5.3.3: cross pass C3 and C10 — uncommitted
- **Decided** (user 2026-12-22, relayed by the chapter 5 session: "Section sessions, but only the musts and the most important shoulds"). **Done:** C3: "start plan" in 5.3.3 replaced by "warm start", defined as the kept plan (base plan with the missing operations placed), else the base plan. C10: the kept-plan paragraph now comes before the first-population paragraph; "at least as good ... as the warm start" qualified "if a plan was kept"; new sentence: if the base plan with the placed operations is infeasible from the snapshot (possible at an arrival), nothing is kept and the base plan is the warm start (`ga.py:280-285, :308@0792dcf`). A/R marked in `kapitel5-flow-review.md`. Build clean. **Qualifiers removed:** "if it is feasible" in "replaces the result if it is feasible and strictly better" (the kept plan is feasible by construction; infeasible case now its own sentence).

## 2026-12-22 (294) — [thesis] 5.4 and app D cross pass C3, C12, C13, C18, C22 — uncommitted
- **Decided** (user 2026-12-22, via the chapter 5 session): "only the musts and the most important shoulds". **Done:** C3: 5.4 uses "start plan" only for the plan at t=0 (no change); app D `app:phantom-route` "warm start" -> "hint" (closes X18). C13: "these two steps repeat" wording ("The last two steps repeat until no further operation starts."). C12: GA sentence split. C18/C22: 5.4 trimmed from about 1.35 to about 1 page: the worker rules (shift fit, finishing a started share, postponed breaks, worker swap) and the comparison of CP-SAT with a complete enumeration moved to `Chapter5-8-backlog.md` part A (target ch. 6), verbatim with sources. Build clean (private copy). A/R marked in `kapitel5-flow-review.md`.
- **Qualifiers removed from 5.4:** none dropped; moved with their text to the backlog: "only within the shift", "even past this limit", "if it fits before their own next one", "an assumption about the factory", "small instances", "of the base model".

## 2026-12-22 (293) — [thesis] 5.2 cross pass C2, C3, C5, C6, C14 — uncommitted

- **Decided:** user 2026-12-22 "Section sessions, but only the musts and the most important shoulds" (relayed by the chapter 5 session).
- **Done:** `seipl27/Text/kapitel5.tex` 5.2: C2 two sentences on R1 partly met (start plan at time 0 by a direct CP-SAT solve without fallback, run stops without it or on a failed feasibility check; `experiment.py:401-406@0792dcf`, `des.py:134-135`, `:294-295@0792dcf`); C3 "start plan" only for time 0, CP-SAT's starting point in a rescheduling is "the hint" (also in the intro: "candidate for the hint"); C6 hint paragraph moved before the budget, "Completing the hint"; C5 "must pass", frozen horizon not checked (cref sec:implementation); C14 one sentence: the BRKGA exceeds its budget by other amounts, wall-clock time per call recorded (`rescheduling.py:391-396@0792dcf`, `ga.py:39@0792dcf`), todo for the cref to chapter 6. Rewritten sentences under `% DRAFT(claude)`.
- **Qualifiers removed:** none.
- **Open:** cref from `tab:requirements` R1 to this passage (Section 4 session).

## 2026-12-22 (292) — [thesis] Chapter 5 cross pass, 5.1 part: C1, C3, C4, C17 applied, C15 to the user — uncommitted
- **Decided** (user 2026-12-22, relayed by the session "Section 5: Solution approach"): "Section sessions, but only the musts and the most important shoulds". Table: `seipl27/kapitel5-flow-review.md`, "Chapter 5 cross pass".
- **Done:** `seipl27/main.tex` `\crefalias{chapter}{appendix}` after `\appendix` (C1, appendix crefs print "Appendix"); `Text/kapitel5.tex` 5.1.1 the main3 tardiness todo became a `%` comment for ch. 6 (C4); "start plan" in 5.1 already means the plan at t = 0 (C3, no change); `Text/anhang-constraints.tex` app B pins `repair.py` moved to `0792dcf`, file unchanged since `11c8523` (C17). Built in a private outdir, clean; 5.2 still starts on p. 32.
- **Decided** (user 2026-12-22: "Add hedge and own:"): C15, the contribution sentence of the 5.1 intro is a contribution under C4-13: `own:` token added above the existing `% search:` record of 2026-12-20, sentence now "We found no source in the literature we checked for such a combination with carriers, workers and a work calendar, which is our contribution with the parts marked as our own below." For the page budget the overtime-tolerance sentence of 5.1.1 was shortened ("up to the daily maximum over several repairs"). Both marked DRAFT.
- **Qualifiers removed:** none.

## 2026-12-22 (291) — [thesis] Chapter 6 claim list approved; bullets — uncommitted
- **Decided** (user 2026-12-22): outline of chapter 6 Validation approved (6.1 aims, 6.2 instance/arrivals/disturbances, 6.3 planner variants and settings, 6.4 metrics, 6.5 ablation, 6.6 verification; about 4.5 pages, parameter table in a new appendix). Claim list `seipl27/kapitel6-claims.md` (A1-A7, B1-B10, C1-C8, D1-D8, E1-E14, F1-F6, G1-G7 with G4a, H1-H6) approved ("Approve, write bullets"). Answers: Brandimarte dropped (static core only, results of math/12 stale; the makespan of ch. 4 is validated by 5.4's enumeration check); case values of the Schöne Welt instance cleared for the text; main3 metrics fixed before the results; measured tardy days the only primary metric, overtime the first secondary one (the ablation (246) keeps overtime tertiary); the ablation is exploratory in every comparison (user in a side chat, relayed by the session "btw: Clean pre specification"): per-seed differences and the `full-repeat` noise, no p-value, a confirmatory test on new seeds is future work. The main study is exploratory too (main3 revised after main2 on the same seeds). The frozen-horizon conflict was resolved by (290).
- **Sources:** configs `experiments/main3-*.json`, `ablation2-daily-load95.json` at `8d46244`; code at `0792dcf`. No contribution claim in chapter 6 (all own parts design choices, C4-13). Verification-vs-validation distinction dropped: no source in the Zotero collection MA (search recorded in the claim list).
- **Done:** `seipl27/Text/kapitel6.tex` (bullets, DRAFT), `Text/anhang-experiments.tex` (`app:experiment-parameters`, `tab:experiment-parameters`), both included in `main.tex`; latexmk in a private `-outdir` (no errors, no undefined references), lint clean for both files. Corrections at bullet stage: the triggered GA's `target=0` is never reached under `buffer_first` (`Rank` is one int, the last level total completion is positive), so claim E8 no longer says it stops early; the 30 s after a trigger and the objective hold for the CP-SAT and GA variants only, not for the rules; the instance values moved from the bullets to the appendix table (page budget); ablation2 runs on `0792dcf`.
- **Qualifiers removed:** none.

## 2026-12-22 (290) — [thesis] Frozen horizon of the thesis moved to the half-shift setting of main3; C15h hedge narrowed — seipl27 uncommitted; `math/05` in the commit of (299)
- **Decided** (user 2026-12-22: "Apply the draft"; draft `frozen-horizon-half-shift-draft.md` in the notes folder of the session "Section 5: Solution approach"): the thesis describes the `half_shift` setting of every main3 policy ((260), (285)).
- **Done:** `seipl27/Text/kapitel4.tex` 4.2.6: motivation "the work about to start" instead of "the next working day"; $t^{fr} \ge t$ a parameter set by the policy ($t^{fr} = t$: no horizon), as in math/05 §3. Hedge and own claim of C15h narrowed (C4-13, user's yes): the own part is the fixed worker shares and planned breaks; the end of the horizon is a design choice of the policy. `% search:` unchanged.
- **Done:** `Text/kapitel5.tex` 5.1.2: "We set" $t^{fr}$ to half a shift after $t$, at most $h^E$, at least 30 min, none outside the regular shift (design choice, no hedge, no reason given); a full oven run is fixed with all its carriers, a run below capacity stays open and is planned again with its successors. `Text/anhang-constraints.tex` app:frozen-horizon: condition 2 for full runs, a sentence on the reach into the overtime, pins at `0792dcf`, uniqueness argument re-checked. math/05 §3 "Own" line narrowed the same way (rule 9).
- **Page budget (5.1 at 3 pages):** sentences merged; removed: "but have not arrived" (phantom intro, implied by "expected soon"), the reading-aid sentence "Thus $\bar S^A_o$ is the start of $o$ in the anchor, and $\bar C'_k$ ...", the separate appendix sentences (now parenthetical crefs).
- **Qualifiers removed:** none ("directly" and "before the repair" kept).
- **Note:** builds of `main.tex` collide with other sessions (truncated `main.aux`); this pass built in a private `-outdir`.

## 2026-12-22 (289) — [thesis] 5.4 and app C phantom paragraph: review round 2 on changed lines, moved to main3 — uncommitted
- **Decided** (user 2026-12-22): "Must + quick + main3" of review round 2 (rule 8b; stop rule: no third round). M28 (store decisions.jsonl) not applied. Round-2 finding 10 (app C "A pair is left out ...": never happens for phantoms) withdrawn: the `_add_symmetry` docstring @0792dcf names a hint that broke pairs of phantoms, so the sentence stays.
- **Done** (`Text/kapitel5.tex`, `sec:implementation`): "runs repeated" -> "simulations repeated" (terminology: run = machine run). Loop sentence split (the simulation, not the policy, starts operations). "its order is released" -> "the release times of the orders it serves have passed" (carrier and run operations serve several orders; `des.py:255`, `compiled.py:53, :151@0792dcf`). Worker-swap sentence split ("This swap is an assumption about the factory, not a decision of the planner."). "In our experiments," before the CP-SAT threads (planner default one thread). Generator: "with at most the two kinds of carriers" (blanks optional, `carrier_generator.py:1-8`). M27: GA sentence adds "as it can in every call that places missing operations by a short run of its own" (`ga.py:39, :299-307@0792dcf`). M26/M32: config comments main2 -> main3 @8d46244 (rule start only in main3-rule-*/main3-edd-*; workers 8, days, no norm in all 15 main3 files). All pins 11c8523/bcfc77e -> 0792dcf (des, snapshot, scenario, compiled, feasibility, carrier_generator unchanged; experiment, rescheduling, ga, test_cpsat, cpsat, phantoms mapped by hand). Dispatching repeatability: comment notes protocol (229) was tested on older code; no random numbers and no clock @0792dcf. `Text/anhang-constraints.tex`, `app:phantom-route`: symmetry text corrected (pairs are neighbouring phantom carriers of one nesting time and kind, or phantom orders on the same carriers, with equal signature; only the first operations are ordered; `phantoms.py:202-231@0792dcf`, `cpsat.py:408-417@0792dcf`), `% DRAFT(claude)` added; route-cut comment to main3/0792dcf. Build clean (private copy; the shared `main.aux` was overwritten by a concurrent build). 5.4 still p. 35-36.
- **Qualifiers removed:** none. Added: "In our experiments" (CP-SAT threads), "at most" (carrier kinds).
- **Open (cross pass):** 5.1 `kapitel5.tex` says each dispatching rule builds the start plan of its own planner variant (check against main3: rule rows only in main3-rule-*/main3-edd-*); `par:simulation` not yet cited by ch. 4, and `\cref` to an unnumbered paragraph prints "Section 5.4"; "warm start" means the CP-SAT hint in app C but the BRKGA start in 5.3.

## 2026-12-22 (288) — [thesis] 5.3 and app D adapted to main3 (main3 check M5, M7-M11, M13, M17-M20, M31, M32) — uncommitted
- **Decided** (user 2026-12-22): "Musts, shoulds, M9, M17" from the main3 check of the chapter 5 session (protocol (285): thesis written for main3, configs @8d46244, code @0792dcf). M6, M12, M21 not applied.
- **Done** (`Text/kapitel5.tex`, `sec:brkga`): M5: "after a trigger the repaired plan replaces the result ... Phantom orders missing in it are first added by EDD and ECT" replaced by: the BRKGA keeps the base plan of the call with missing operations (new or phantom orders) placed by EDD and ECT; a separate short BRKGA run with the base plan fixed also places them, the better placement is kept; the kept plan replaces the result if feasible and strictly better (`ga.py:39, :297-324@0792dcf`, `dispatching.py:652-657@0792dcf`); R3 pin todo removed. M8: first population "the base plan, with missing operations placed as described at the end of this subsection". M9: "... and as its start plan". M10: placement run comes on top of the time limit. M11: todo cut to the cref to the budgets (trigger_time_limit 30 for every variant in main3 load95). M17: decoder sentence adds "around which new operations may fill machine gaps if they fit whole" (R12, `dispatching.py:121-129, :247-275, :500-516@0792dcf`). M7/M32: config comments main2 -> main3. All pins of 5.3 re-pinned 11c8523 -> 0792dcf by a line diff, changed ranges checked by hand. `% DRAFT(claude)` above the four changed paragraphs. App D (`app:ga-parameters`): pin and comment to main3/0792dcf, row "Time of the placement run of missing operations, 2 seconds, set in the code", `\todo{missing: who set the 2 seconds ..., and why}` below the table (a todo inside the table broke the build). Build clean.
- **Qualifiers removed:** "after a trigger" (scope of the kept plan; wrong for main3). "Phantom orders" widened to all missing operations.
- **Open:** M6, M12, M21 (comment-only); the source of INSERT_TIME = 2 s.

## 2026-12-22 (287) — [thesis] 5.2 moved to main3: CP-SAT start, kept terms, budget, pins — uncommitted

- **Decided:** user 2026-12-22 "Apply all" on the main3 check fixes for 5.2 (M1, M2 with its claim line, M3, M4, M14, M15, M16, M32, X12, X15, X16), relayed from the chapter 5 session; claim line M2 approved with it.
- **Done:** `seipl27/Text/kapitel5.tex` 5.2: intro states that EDD + ECT places the operations the current plan lacks and is a start candidate of CP-SAT (M1); the count of the cpsat-ga variants cut (X12, goes to chapter 6). 5.2.2: start plan = better of the current plan (missing operations by EDD + ECT or a complete_only CP-SAT solve) and the EDD + ECT plan, returned unless CP-SAT is strictly better (M2, `cpsat.py:873-898@0792dcf`; supersedes X7); a term without solution keeps the previous solution and later terms still run (M3); first term without solution: start plan in its place, returned unchanged if not a solution of the model (M4, R1 resolved, R1 todo removed); hint completion outside the budget, keeping not limited by it (M14). Todo "cref to the details in 5.4" removed (X16). All code pins `11c8523`/`bcfc77e` mapped to `0792dcf` (difflib), config comments main2 -> main3 @8d46244, "all 17 main2" -> "all 15 main3" (call_budget true, call_time_limit 60 re-checked), X15 comment corrected. New sentences under `% DRAFT(claude)`. Not compiled (another session builds).
- **Qualifiers removed:** none.
- **Open:** start plan at time 0 still a direct `solve()` without EDD start (`experiment.py:402-406@0792dcf`), comment only, for chapter 6 (X8). The 60 s KEEP_TIME and the 2 s complete_only limit are parameter values for chapter 6.

## 2026-12-21 (286) — [thesis] 5.1 moved to main3: config pins, budget, tardiness todo; frozen horizon open — uncommitted
- **Decided** (user 2026-12-21, relayed by the session "Section 5: Solution approach"): "we write with the main3 experiments in mind, even if we don't have the results yet. But main2 had issues and some false configurations so it is just faulty."
- **Done:** `seipl27/Text/kapitel5.tex` 5.1: every config source comment points to `main3-*.json@8d46244`; start-plan sentence kept (true for main3: rule rows only in main3-rule-*/main3-edd-* with "start": "rule", all others CP-SAT); budget todo without the GA exception of (232), since main3 load95 gives every planner variant 30 s after a trigger; tardiness todo now says main3 runs do not exist yet; threshold values of main3 load95 in a comment (120/60/60/30 min, tardiness 0, tolerance 15). Text unchanged. Addendum (protocol (285), relayed by the parent session): the main3 runs use code `0792dcf`; all 42 code pins of 5.1 moved from `11c8523`, `80a3ed3`, `bcfc77e`, `8d46244` to `0792dcf` by line mapping (difflib), config pins stay at `8d46244`. Changed regions re-read: `adapt_plan` and the trigger functions grew by the tardiness trigger, `phantom_planner` lost the FALLBACK branch (no claim of 5.1 rests on it), `stable_planner` and `frozen_keys` carry the half-shift horizon (see Found). Only pins changed in the tex.
- **Found:** every main3 policy has `"frozen_horizon": "half_shift"` ((260), math/05 §6). Chapter 4.2.6 (`eq:c15h`, its hedge and own claim), `app:frozen-horizon` and 5.1.2 ("oven runs, which further carriers can still join", "even within the next working day") still describe the one-day horizon with open p-batch runs. Not changed; needs the user's decision.
- **Qualifiers removed:** none.

## 2026-12-21 (285) — [thesis] main3 is the result base of the thesis — uncommitted
- **Decided** (user 2026-12-21): "I am deciding now, that we write with the main3 experiments in mind, even if we don't have the results yet. But main2 had issues and some false configurations so it is just faulty." The user also asked for a main3 review of chapter 4 (relayed to the timeline session) and a main3 check of chapter 5 (chapter 5 session).
- **Found:** default start plan is CP-SAT (`experiment.py` `PolicyConfig.start`); main2 main configs ran `rule` from a CP-SAT start plan, main3 has no `rule` row and runs the rules only in `main3-rule-*`, `main3-edd-*` with `"start": "rule"`. main3 adds `max_tardiness_increase: 0` everywhere, `triggered: "ga"` for `ga`, `ga-phantoms`; `trigger_time_limit` 30 s. Configs written at `8d46244`, the runs use code `0792dcf` ((282)). Chapter 5 pins at `11c8523` predate b89bcf2, 80a3ed3, 212e061, afe1204, ad90573, a5854d8, 0792dcf.
- **Open:** chapter 5 pins and config references to main3 / `0792dcf`; 5.1 by the 5.1 session; chapter 4 by the timeline session.

## 2026-12-21 (284) — [thesis] 5.3: Eguchi verified, section accepted — uncommitted
- **Decided** (user 2026-12-21): "verified" for Eguchi et al. 2017 PDF pp. 2-3 (operators identical, assigned after decoding); "Also 5.3 verified. Remove draft comments".
- **Done:** the Eguchi `\todo{verify}` removed, its `% lit:` comment notes the check; every `% DRAFT(claude)` in 5.3 (`sec:brkga` up to `\section{Implementation}`) removed. Build clean.
- **Open in 5.3:** the R3 pin todo (`\todo{verify: pin, not committed ...}`) stays until the code is committed; `\todo{missing}` items (ch. 6 crefs, parameter tuning, effect of single keys); population 100 reason in `app:ga-parameters`.
- **Qualifiers removed:** none.

## 2026-12-21 (283) — [thesis] 5.3.3: planner-variant split shortened to the mechanism — uncommitted
- **Decided** (user 2026-12-21): "Yes, shorten".
- **Done:** sentence "In the configurations with disturbances, two planner variants use it at every complete rescheduling, and two only after a trigger, with CP-SAT at arrivals." replaced by "Depending on the planner variant, it plans at every complete rescheduling or only after a trigger, with CP-SAT at arrivals." plus `\todo{missing: cref to the planner variants in chapter 6}`. The `% src:` comment now also names `main3-{daily,peak}-load95.json`: same split (ga, ga-phantoms `"triggered": "ga"`, so the GA plans at every complete rescheduling; cpsat-ga, cpsat-phantoms-ga CP-SAT at arrivals). Build clean.
- **Found:** the counts held for main3 too; the earlier remark in this session that they were out of date for the rerun was wrong. 5.2 intro (`sec:baselines`, "two planner variants plan with CP-SAT at arrivals ...") still states the count; for the cross pass.
- **Qualifiers removed:** "In the configurations with disturbances" (the count it qualified moved to ch. 6 with it).

## 2026-12-21 (282) — main3 rerun on the cluster: job 255791 cancelled, job 256012 submitted — 0792dcf
- **Decided** (user 2026-12-21): `rule` replaced by `main*-rule` and `main*-edd`, the rule runs on the cluster in the same job, the dispatcher fix of (264) in the rerun, the half-shift test run dropped (relayed by the session "Timo Vision Experimente"); wall-clock limits stay ("wir werden weiterhin die walltime verwenden auch für die reruns"); submit without `--time-min` ("ja, ohne --time-min. Es ist fein, wenn die Session erst nach Mitwoch fertig ist"); resubmit on the GA fix ("Yes, resubmit").
- **Done:** `scripts/make_main_experiments.py` (`8d46244`) writes 15 `experiments/main3-*.json` with 170 runs: `main3-{daily,peak}-load95` (a6c900687535, 4e580a1c04d6), `main3-{daily,peak,constant}-undisturbed` (be9dd6734017, b69599bbcb42, 8db28f2a06f3), and `main3-rule-*` and `main3-edd-*` for the same five settings (rule baselines with their own start plan). Every policy has `frozen_horizon: "half_shift"` ((260)) and the tardiness trigger `max_tardiness_increase: 0`; `ga` and `ga-phantoms` run the GA after a disturbance (`triggered: "ga"`); `ga30` is no longer written. Second-model review (Sonnet) of configurations, script and commands: clean. Job 255791 on `8d46244` was submitted and cancelled while pending (no rows, no logs) after the GA crash of (271). Second-model review of `8d46244..0792dcf`: clean (`inf` never reaches rows or JSON, hashes and `slurm-array.sh` unchanged). Cluster worktree `~/simulation/.worktrees/main3` detached at `0792dcf`, `uv sync --frozen`, `git status --short` empty, `experiment list` 170 runs; `sbatch --array=0-1 --time=2-12:00:00 scripts/slurm-array.sh <15 names>` gave job 256012 (two whole Abaki nodes, two lanes of 8 cores each).
- **Found:** estimate from the old `main2-*` rows about 120 lane-hours, about 30 h per lane, load 95 done after about 26 h.
- **Open:** the job waits for the weekly reservation (start Tue 2026-12-22 06:00 at the earliest); results and the status column of [24](24_rerun-changes.md); no GA run at load 95 on `0792dcf` has finished yet (ablation2 on the PC is the first).

## 2026-12-21 (281) — [thesis] 5.4 cut to 1 page — uncommitted
- **Decided** (user 2026-12-21): "Cut to 1 page".
- **Done:** wording only, no claim moved or dropped. Subsections 5.4.3 Verification and 5.4.4 Reproducibility merged into "Verification and Reproducibility" (label `sec:impl-verification`; `sec:impl-reproducibility` removed, it had no cref outside 5.4). Intro roadmap with crefs replaced by one sentence naming the parts. Merged: instance read and compiled; DES loop "until nothing more starts"; "not held back again" into the release sentence; worker swap and its assumption; shorter forms for the generator sentence, the CP-SAT version ("CP-SAT (OR-Tools 9.15)", "in contrast" dropped) and the stored row ("code commit (marked if changed)"). Build clean; 5.4 runs from printed p. 35 (line 21) to p. 36 (line 21), about 1 page.
- **Qualifiers removed:** none ("even", "in our experiments", "in which they also build the start plan", "only in part", "but not the frozen horizon", "as long as it uses the constraint types of the model" kept). "in contrast" (connector, no qualifier) dropped.
- **Then** (user 2026-12-21: "Since implementation is only one page long, you can use paragraphs"): the subsections turned back into paragraphs Instance, Simulation (`par:simulation`), Verification and Reproducibility; labels `sec:impl-instance` and `sec:impl-verification` removed (no cref used them after the roadmap was shortened). Build clean; 5.4 ends on printed p. 36 line 20, about 1 page.
- **Open:** as in (280), cross pass items.

## 2026-12-21 (280) — [thesis] 5.3: four sources verified — uncommitted
- **Decided** (user 2026-12-21): "verified" for Gonçalves & Resende 2011 pp. 491-492 (problem-independent part and decoder) and p. 490 (elite and non-elite parent), the origins in `tab:keys` (Bean p. 155, Lunardi p. 423, Gonçalves 2005 pp. 81, 83, Yoda p. 3, Eguchi PDF p. 2, Gonçalves & Resende p. 492), Rocholl p. 46 and Uzunoglu pp. 7, 10. **Done:** the four `\todo{verify}` removed, the `% lit:` comments note the check. Open in 5.3: Eguchi PDF pp. 2-3 (operators) and the R3 pin. **Qualifiers removed:** none.

## 2026-12-21 (279) — [thesis] 5.4 Implementation in prose, detail review one round — uncommitted
- **Decided** (user 2026-12-21): apply the must and should findings of the detail review (1, 2, 3, 8, 9; 17 is this log); could findings (4, 5, 7, 11, 15, 16, 18, 20) not applied; "subsections instead of paragraphs and don't forget the intro". Cut order from the parent session (decision S5, 1 page).
- **Done:** 5.4 turned from the approved bullets into prose, one sentence per line, all `% src:` comments and todos kept. Paragraph "CP-SAT" cut: OR-Tools 9.15 moved into the Reproducibility sentence on CP-SAT; the ordering of identical phantom orders moved to the end of `app:phantom-route` (`anhang-constraints.tex`); the completion of the hint (separate solve with its own time limit, base plan fixed, first term as objective, infeasible hint used as suggestion, `\todo{verify: … R1, R2}`) moved to `Chapter5-8-backlog.md` part A, target ch. 6 and the fallback of 5.2. Review fixes: rule runs repeat exactly only where the rule also builds the start plan (`main2-rule-*`, `main2-edd-*`); comment "no start in main2-*" corrected; an operation also waits for the release of its order, and "release to the shop floor" separates the operation release from the order release; disturbance streams per operation qualified "in our experiments" (keyed streams only with nesting); a run stores name and hash of its configuration and the commit marked if dirty, not the configuration itself. Four subsections `sec:impl-instance`, `par:simulation` (label kept for ch. 4), `sec:impl-verification`, `sec:impl-reproducibility`, plus an intro naming R2 and R10 with a roadmap. Build clean.
- **Qualifiers removed:** none. Qualifiers added: "in our experiments", "in which they also build the start plan", "For them" (R2 limited to planners, repair, check and simulation).
- **Found:** 5.4 runs about 1.2 pages (printed pp. 35-36) after the subsection headings and the intro; 1 page as prose with paragraphs. Second review round not run (only on changed lines, at the user's call).
- **Open (cross pass):** `kapitel5.tex` 5.2 todo "cref to the details in 5.4" has no target any more (retarget to ch. 6); the same false comment `no "start" in main2-*.json` in the 5.2 intro; `kapitel4.tex` todo on the DES description can point to `par:simulation`, the R1/R10 todo to `sec:implementation`.

## 2026-12-21 (278) — [thesis] 5.3.4: Lunardi paragraph cut for length — uncommitted
- **Decided** (user 2026-12-21): "Cut Lunardi paragraph". **Done:** the paragraph on other metaheuristics (tabu search, iterated local search, differential evolution; Lunardi pp. 427-428, 437) removed from 5.3.4 with its `\todo{verify}`; text, `% lit:` and todo parked in `Chapter5-8-backlog.md` for ch. 8 or 9. Lunardi stays cited in `tab:keys` (p. 423). Build clean; 5.3 now about 2.0 pages (PDF pp. 41-43). **Qualifiers and claims removed:** the claims of the paragraph (future work and the Lunardi ranking), including "We did not make such a comparison". **Open:** below 2 pages is not yet clear.

## 2026-12-21 (277) — [thesis] 5.2.1: Pinedo and Doh verified — uncommitted
- **Decided** (user 2026-12-21): Pinedo "only 385"; Doh "verified". **Done:** `\cite[p.~385]{pinedoSchedulingTheoryAlgorithms2022}` (was pp. 384-385), both `\todo{verify}` removed, comments note the check. Not compiled (another session builds). 5.2 has no `\todo{verify}` left. **Qualifiers removed:** none.

## 2026-12-21 (276) — [thesis] 5.3: Bean checked, length target — uncommitted
- **Decided** (user 2026-12-21): Bean p. 154 (feasibility of all offspring) "Fine"; length of 5.3: "keep it below 2 pages, preferably lower". **Done:** the Bean `\todo{verify}` removed (comment notes the check), the target comment of 5.3 changed. **Qualifiers removed:** none. **Open:** 5.3 is about 2.1 pages, so it needs a cut.

## 2026-12-21 (275) — [thesis] 5.3 BRKGA in prose, detail review two rounds — uncommitted
- **Decided** (user 2026-12-21): the approved bullet claim list of 5.3 (protocol (231), flow review G1-G4 in (257)) becomes prose; round 1 "Apply the proposed fixes and use subsections instead of paragraphs, then run the second round"; round 2: finding 1 deleted (GA stop at objective zero: only the GA after a trigger has `target=0`, `experiment.py:426-427@8d46244`; with (O11) the objective never reaches zero), findings 2, 3, 4 applied, 5 not; "5.3 is missing an intro". No third round (stop rule).
- **Done:** `Text/kapitel5.tex` 5.3: intro (role, D1 sentence "we claim no novelty for its keys or its decoder", roadmap) and subsections 5.3.1 Choice of the Method, 5.3.2 Keys and Decoder, 5.3.3 Search and Warm Start, 5.3.4 Limits; all provenance comments, `\todo{verify}` (8) and `\todo{missing}` kept, `tab:keys` unchanged. Flow review G5 (`\Dmax` defined at its use, cref `app:ga-parameters`), G6 (base plan, after a trigger the repaired plan; pin `control/rescheduling.py:244@11c8523`), G7 (parallel overrun moved to the stopping rule), G8 (Limits refers back to 5.3.2). Round 1: "greedy filling of oven runs" (priority key orders the mates, `dispatching.py:498@11c8523`), key count by kind (delay keys per decoder iteration), delay window "after the earliest start among the operations that can start", variants "in the configurations with disturbances" (main2-daily/peak-load95), "both baseline rules", "as far as the time limit allows", `\acs{EDD}`/`\acs{ECT}`, `% lit:` added above the overtime comparison, "groups of jobs (their term)", comparisons with Yoda/Eguchi split per rule 7. Round 2: R1 sentence "whenever it stops after that plan, it returns a feasible plan"; Limits "filling of oven runs up to their capacity are not set by keys". Build clean; 5.3 about 2.1 pages (PDF pp. 41-43), over the 2-page budget (S5) by the subsection headings and the intro.
- **Qualifiers and claims removed (rule 10):** "related" (Lunardi sentence, "a related flexible job shop" → "a flexible job shop"); the claim "so it lies between the two baselines" (no source); the clause "and it keeps the operations that the frozen horizon fixes" in the choice of the method (stays in 5.3.3); "chapter 7" as hard-coded number (todo kept).
- **Open:** user's read; `notation.tex:120` still says "step of the decoder" for `\keydel`; "time limit" (5.3) vs "time budget" (5.1, 5.2) (W6); repeats between 5.2 intro and 5.3 (keys, warm start, variants) for the cross pass; `tab:keys` "use for s-batches: our choice" near the C4-13 wording; 5.3 pins are @11c8523 (main2), main3 has `triggered: "ga"` also for ga and ga-phantoms; reason for the population of 100 (`app:ga-parameters`).

## 2026-12-21 (274) — [thesis] 5.2 intro accepted — seipl27 `05786a3`
- **Decided** (user 2026-12-21): "intro is fine too, remove the draft markers"; no recompilation while another session builds. **Done:** the `% DRAFT(claude)` markers of the 5.2 intro removed (comment lines only); 5.2 has none left. Not compiled. Open in 5.2: Pinedo and Doh `\todo{verify}`, the `\todo{missing}` items (budgets, ch. 2 cref, 5.4 cref, R1 after the rerun) and X7. **Qualifiers removed:** none.

## 2026-12-21 (273) — [thesis] 5.2.1 accepted — seipl27 `05786a3`
- **Decided** (user 2026-12-21): "5.2.1 is fine too, remove the draft markers". **Done:** three `% DRAFT(claude)` markers of 5.2.1 removed (two paragraphs, table caption); the Pinedo and Doh `\todo{verify}` stay. Build clean. **Qualifiers removed:** none.

## 2026-12-21 (272) — [thesis] 5.2.2 accepted — seipl27 `05786a3`
- **Decided** (user 2026-12-21): Kasapidis p. 2324 "verified"; "5.2.2 is fine. Remove claude draft comments". **Done:** Kasapidis `\todo{verify}` removed (comment notes it), both `% DRAFT(claude)` markers of 5.2.2 removed. 5.2 intro and 5.2.1 keep theirs. Build clean. **Qualifiers removed:** none.

## 2026-12-21 (271) — Ablation of the rescheduling policy, second run (ablation2) started — 8d46244, 0792dcf
- **Decided** (user 2026-12-21): rerun the ablation on the code with the dispatcher fix ("Die Ablation sollte auf jeden Fall nochmal neu gelaufen werden, wenn da ein Fehler drinnen ist"), half-shift horizon in every arm, the running ablation stopped ("Ja, halber Frozen Horizon und laufende Ablation stoppen"); 30 s / 60 s per call, 5 measured days, 6 seeds, one repeat ("Ja, so weitergeben"); push and start ("ja zu allen drei").
- **Done:** the first ablation (80a3ed3, (246)) stopped on 2026-12-21 at 15:55 after 11 of 20 runs (full and no-triggers 101-104, no-stability 101-103); its rows and plans are kept in `results/ablation-pc/` and are not used for the thesis. `experiments/ablation2-daily-load95.json` (hash 9390db5fb9b9; generator `scripts/make_ablation_experiments.py`): arms as in (246), `frozen_horizon: "half_shift"`, 5 measured and 7 run-out days (Claude: with 5 run-out days up to 17 of 23 measured orders of `no-triggers` finished after the last arrival in the first ablation, with 7 up to 11), seeds 101-106, `full-repeat` for seed 101. Smoke run of the four arms on the laptop on a5854d8. Pushed 80a3ed3..8d46244 to origin/main; started on the home PC at 18:45 in the worktree `.worktrees/ablation2` at 8d46244, `scripts/run_ablation.py --config ablation2-daily-load95 --out results/ablation2`. Estimate about 22 h (from the first ablation; the effect of the half-shift horizon on the run time is not measured).
- **Metrics and comparison:** as fixed in (246).
- **Crash and fix** (2026-12-21): ablation2 crashed at 19:4x in its first run (`full`, seed 101; no row written) at `assert best_plan is not None` in `solve_ga`. Cause: the seeding compared plans with the sentinel 2^62, but lexicographic values exceed it (in the first ablation 408 of 1281 GA calls, up to about 8758 x 2^62); since ad90573 the insertion run calls `solve_ga` without a current plan, so no rule plan beat the sentinel. Fix: sentinel `math.inf` (`planners/ga.py`), test `test_values_above_2_to_the_62_still_give_an_incumbent`; full suite 2215 passed, 1 skipped. The main3 job 255791 on 8d46244 was cancelled while pending (session "CP-SAT: gültigen Plan behalten statt SPT-Fallback"). Committed as 0792dcf and pushed (user: "Ja, alles drei"); ablation2 restarted on the PC at 19:55 on 0792dcf, the crashed output kept in `results/ablation2-crash-8d46244/`.
- **Open:** results. Closed: (308).

## 2026-12-21 (270) — [thesis] 5.2.2: user checks; start plan and the R1 correction — seipl27 `05786a3`
- **Done:** Lan pp. 2 and 17 verified by the user ("verified"); both `\todo{verify}` removed, comments note it. Kasapidis 2023 p. 2324 (PDF p. 3, `E58NU6WE`) re-read by Claude on the user's request: (13) Alternative selects one resource per necessary resource, (15) all resources start with the operation, (18) occupied for its whole execution, (20) NoOverlap per resource; the 5.2.2 wording matches. Its todo stays for the user to remove.
- **Found:** the start plan of the CP-SAT variants is a direct `solve()` call in `experiment.py` (start plan block, afe1204), not `cpsat_planner`; the R1 correction of (261) (EDD start) does not apply to it, and a run without a start plan stops with a RuntimeError. The R1 todo in 5.2.2 now says so; a code comment records it.
- **Decided** (user 2026-12-21): "CP-SAT decides all rows … together" stays as written.
- **Qualifiers removed:** none.

## 2026-12-21 (269) — [thesis] 5.2.2: one sentence on what CP-SAT is; interval variables to ch. 2 — seipl27 `05786a3`
- **Decided** (user 2026-12-21): the claim list C1 (OR-Tools open source, CP and SAT through lazy clause generation, Lan PDF p.2) goes into 5.2.2; C2 (interval variables, presence, NoOverlap, Lan PDF p.5) goes to ch. 2 only (`seipl27/Chapter2-backlog.md`, row "Constraint programming, MILP"), not into both.
- **Done:** `seipl27/Text/kapitel5.tex` 5.2.2: C1 as the first sentence with `\todo{verify}` (preprint); `\todo{missing}` for the ch. 2 cref after "a choice among optional intervals". Backlog row extended with Lan PDF p.5 and two leads (Laborie & Rogerie 2008, Stuckey 2010; not in Zotero). Private build clean.
- **Qualifiers removed:** none.

## 2026-12-21 (268) — [thesis] 5.2: table into 5.2.1, bridge and back-references dropped — seipl27 `05786a3`
- **Decided** (user 2026-12-21): crefs only where a reader needs a definition, not to the section just read; the bridge to 5.3 is dropped since 5.3 states that the dispatching procedure is the decoder; `tab:baselines` moves into 5.2.1 so the subsection is not too short (instead of merging 5.2.1 with 5.2.2); "not independent methods" gets a comment to adapt after the rerun; the start-plan cross-reference between 5.1 and 5.2 goes to the cross pass (X8 in `seipl27/kapitel5-flow-review.md`).
- **Done:** `seipl27/Text/kapitel5.tex` 5.2: `\cref{sec:policy}` and `\cref{sec:policy-triggers}` removed from the intro (`\cref{sec:policy-stability}` kept for the frozen horizon); the sentence pointing to the table now reads "\Cref{tab:baselines} shows how the rules make each decision of the model" in 5.2.1, followed by the table; the bridge sentence removed. Private build clean, 5.2 about 1.3 pages.
- **Done** (user 2026-12-21: "reference the table instead of the equation"): 5.2 crefs `tab:objective-terms` instead of `eq:objective`; the EDD sentence names the first term (tardiness of real orders), the CP-SAT sentence adds "in their lexicographic order". 5.1 and 5.3 left to the cross pass (X9). Build clean.
- **Qualifiers removed:** none. Removed claim: the bridge sentence (the decoder is the dispatching procedure, still stated in 5.3).
- **Open:** (265) changes what the GA gets from CP-SAT; the 5.2 sentence on the baselines as inputs is marked to adapt after the rerun.

## 2026-12-21 (267) — Three counts on the cost of the stability rule (ablation, `full` vs `no-stability`) — a5854d8
- **Decided** (user 2026-12-21, "Ja", relayed by the session "Timo Vision Experimente"): three counts from the stored histories of the ablation (246), seeds 101-103, `full` against `no-stability`, no new runs.
- **Done:** scripts and logs in `results/stability-analysis/`: `load_run.py` rebuilds each run's compiled instance (without a release norm every accepted order is bound at the nesting time it first appears in the history; all 1873 realized operations of seed 101 found), `count_wait.py`, `count_overtime.py`, `count_reaction.py` with `.log`. Backlog days as in (263) (backlog of at least 100 operations; 19/20/19 days `full`, 12/14/11 `no-stability`).
- **Found:**
  1. *Waiting for the planned start* (`count_wait`): a worker is idle in the shift (12:00-13:00 left out) while an operation it starts is ready (predecessors done, release passed) and its machine and its other workers at the start are idle, so it waits only for its planned start. Worker-hours per backlog day, summed over the three workers: `full` 4.93 (5.39/5.08/4.32), `no-stability` 2.69 (2.67/2.93/2.47); mills 0.42 vs 0.40 h. The utilization gap of (263) (0.58 vs 0.76 of 8.5 shift hours, three workers) is about 4.6 worker-hours per day; the difference of 2.2 h explains about half of it.
  2. *Overtime* (`count_overtime`, worker share minutes after 17:30 per working day): total 2885/2112/1874 min (`full`) against 2646/3237/3537. `no-stability` buys overtime steadily from the first days on, before any planned tardiness; `full` buys about half as much on backlog days although its plans show far more tardiness (e.g. `full-101` days 17 and 18: 77 and 90 planned tardy days, 15 and 0 min overtime). A one-day lag is not visible in the series; `full` buys less overtime throughout. Overtime lies outside the shift and is not part of the utilization gap: it is extra capacity of `no-stability` (rough reading of the per-day series, about 1-1.5 worker-hours per backlog day; not computed exactly).
  3. *Reaction delay* (`count_reaction`, plan state after every event): orders the plan shows tardy that a later plan makes on time again recover fast in both arms (median 1.8 h `full`, 0.3 h `no-stability`, almost always by a REPLAN). `full` has six times as many tardy episodes (333 vs 54); orders that finish late were shown tardy for a median of 184 h (`full`) against 22 h. Slow reaction is not the cause; more orders become tardy and stay so.
- **Cannot separate:** whether an operation waiting for its planned start (count 1) was fixed by the horizon or only planned late by the GA (the histories hold no frozen set; the decisions log of (261) has it for new runs). Guess: mostly the horizon, since `no-stability` replans the same states and waits half as long. Why `full` buys less overtime (count 2) is not shown; guess: the horizon fixes the next day without overtime, and the repair adds none (math/05 §3). All counts are on three seeds of one configuration with the dispatcher gap of (263)/(264) still in the code.
- **Open:** count 1 with the frozen set from the decisions log on new runs; whether the dispatcher fix (264) goes in (user; closed: it does, (282)).

## 2026-12-21 (266) — [thesis] 4.2.7: table of the objective terms — seipl27 `05786a3`
- **Decided** (user 2026-12-21): the lexicographic objective `eq:objective` stays in chapter 4 (not moved to ch. 5 or 6); a table lists its terms.
- **Done:** `Text/kapitel4.tex`, paragraph "Objective of the case experiments": new `tab:objective-terms` (rank, criterion, term, orders counted, unit, defining equation or section), marked DRAFT(claude). It replaces the sentences "The first and third term count missed cutoffs, as does $\Tpr$." and "The shortfall, the overtime and the completion times are in minutes." Qualifier added, none removed: tardiness is in minutes without a calendar. No new claims; `math/` unchanged.
- **Checked:** check-build clean, no new overfull box.
- **Open:** the user's read of the table.

## 2026-12-21 (265) — The GA gets the start plan of CP-SAT in every call, and places new operations by a GA run of its own — ad90573; `math/14` in the commit of (299)
- **Decided** (user 2026-12-21, via the session "Timo Vision Experimente": GA and CP-SAT get the same start plans, "Um die besser vergleichbar zu machen").
- **Done:** `ga_planner` (`planners/ga.py`) computes `repaired_plan` (`planners/dispatching.py`, the current plan with the operations it lacks placed by EDD + ECT) in every call, arrivals included, not only after a disturbance. It is the warm start in place of the bare current plan and is returned if the GA finds nothing strictly better. If it is infeasible from the snapshot, the current plan is the warm start as before. Report unchanged (`repaired_levels`, `kept`). [14](14_genetic-algorithm.md) §3b, [24](24_rerun-changes.md) R13. Tests `test_ga_planner_keeps_the_repaired_plan` (after a disturbance and at an arrival), `test_ga_planner_at_an_arrival_starts_from_the_plan_with_the_new_orders_placed`, `test_ga_planner_without_a_feasible_start_plan_plans_from_the_snapshot`.
- **Checked:** `solve_ga` is unchanged (same plan, value, evaluations and history as before on four instances, two seeds each). Short rolling run (daily-load95, seed 102, 2 + 2 days, 3 s per call, laptop, with the uncommitted dispatcher change of the main checkout): all 41 GA calls of `ga-phantoms` and `cpsat-ga` finish, the order of the levels holds, and arrival calls keep the start plan where the GA finds nothing better.
- **Added** (user 2026-12-21, via the same session: "Ja, soll er auch. Warum nicht?"): if the current plan lacks operations (arrivals, phantoms), a GA run with the whole current plan held fixed places only them (`INSERT_TIME` = 2 s, one process so that the limit is checked after every decode, outside the call's budget, as CP-SAT's hint completion). The better of it and the EDD placement is the start plan. Report `edd_levels`, `insert_levels`, `insert_time`. Tests `test_ga_planner_at_an_arrival_starts_from_the_plan_with_the_new_orders_placed` (extended), `test_ga_planner_runs_no_insertion_when_nothing_is_missing`.
- **Found (insertion):** main3-daily-load95 shortened to 2 + 2 days, seed 102, laptop, nothing else running: 34 insertion runs (`ga` 2, `ga-phantoms` 32), 2.03 to 2.15 s each; the GA placement was better than the EDD placement in 5, equal in 29, worse in none. A first measurement with the insertion in the GA's worker processes had one run of 3061 s at a 2 s limit, while the full test suite ran on the laptop (61 instead of 14 min); not explained, hence one process.
- **Limit:** the undisturbed GA rows change, since arrival calls start differently; main3 reruns them anyway. A `ga-phantoms` call now takes about 2 s longer.
- **Open:** none; committed in ad90573, the dispatcher fix in a5854d8, both before the main3 rerun and ablation2.

## 2026-12-21 (264) — Dispatcher: machine gaps in front of the frozen horizon usable; effect small and mixed — a5854d8
- **Decided** (user 2026-12-21, relayed by the session "Timo Vision Experimente": "Dispatcher anpassen, mit Unit-Test, Regel-Läufe auf den Cluster"; and "Statt so einen langen testlauf zu verwenden, können wir auch einfach einen unit test dafür schreiben"): no 7-8 h half-shift test run (configuration `experiments/ablation-halfshift-daily-load95.json` kept, not run); fix the dispatcher with unit tests. The decision rested on the claim of (263) that the dispatcher gap is the cause; the measurements below weaken that claim.
- **Done:** `planners/dispatching.py` `_dispatch`: a frozen operation starting after $t$ (the horizon; `with_frozen_horizon` marks it running) is a fixed window on its machine (`windows`, `fit_after`, `machine_fit`), not a new `machine_free`; the fixed parts of one run form one window from setup to its last fixed part (C9); a run started by $t$ blocks its machine through `machine_free` up to its last fixed part, as before. A candidate's earliest start on a machine with a window ahead (`fit_windows`, not cached; past the last window the cached path) is the first time at which its machine time is clear of every window and its shares find workers: one operation $[t, t + p)$, a run from setup to the end of its removal with each part waiting for its workers as placed; an s-batch member joins only if the longer batch stays clear (C15); a p-batch run is one window (C10). The free rest of a partly fixed run starts after its fixed parts. ECT counts the windows (`DispatchState.windows`). New operations among themselves stay append-only. [11](11_dispatching-rules.md) §3 (the 2026-11-06 decision "machines stay append-only" amended) and change log; [05](05_rescheduling-frozen-part.md) §5 and change log. Sources checked in Zotero: Shiau et al. 2026 (`F5VQRD7Z`, PDF p. 11, preprint): "each frozen operation is converted into an unavailability window on its machine"; Pinedo 2022 (`5Y6PACF8`, PDF p. 493, exercise 17.7): "The other jobs have to be scheduled around the frozen jobs". Tests `tests/test_dispatch_frozen_gaps.py` (8): the hand case (B of 60 at [0, 60) in front of A fixed at [300, 400), before [400, 460)); B of 301 after it; a gap that meets the worker's break; a run only whole; through `with_frozen_horizon`; the free removal of a fixed run follows it at once; the inner gap of a fixed run stays closed; a started run blocks its machine up to its fixed removal. Three of the first four fail on the old code. Full suite: 2211 passed, 1 skipped.
- **Found** on 155 calls captured from rolling `main2-daily-load95` runs (one-day horizon; pickles of the session "Deterministic instead of wall-clock limits"; scripts and logs `results/stability-analysis/{checker_sweep,decoder_speed,fix_effect,fix_objective,ect_check}.*`):
  - Two C9 errors of a first version, found by the checker sweep and fixed: per-operation windows left the night gap inside a fixed run open; a started run with a fixed later removal left its machine open in between. After the fix: 620 plans (3 GA chromosomes and EDD + ECT per call), no violation. A version keyed on `running=False` would have changed nothing, since `with_frozen_horizon` marks the horizon running.
  - The fix changes the plan in 29 of the 155 calls (19 %), there often by hundreds of operations. In the large late calls the frozen mills are packed back to back; the only gaps are the nights inside runs, which C9 closes anyway.
  - On those calls the planned objective (buffer_first, lexicographic) is not better: random GA chromosomes 38 better, 37 worse, 12 equal; EDD + ECT 10 better, 17 worse, 2 equal (8/18/3 before ECT counted the windows). Likely reason (not shown): a greedy non-delay rule puts lower-priority work into the gaps, which also takes worker time from more urgent operations.
  - GA decode time on load-95 calls: 1.02-1.13x of before (1.4-1.7x without the cached path past the last window).
- **Correction of (263):** the dispatcher gap is real, but on these calls it is not the main cause of the lost capacity (workers 0.58 vs 0.76); most likely the frozen horizon itself (start times fixed for up to a day), not proven. With `half_shift` the horizon has fewer windows, so the fix matters even less there.
- **Open:** whether the fix goes into the cluster rerun (user, given the mixed effect; closed: it does, (282)); the ablation (246) and main2 rows of the stable arms ran without it (they can only have been made worse by it; size unmeasured, by the above likely small).

## 2026-12-21 (263) — Why the stability rule costs so much tardiness; machine gaps in front of the frozen part — a5854d8
- **Trigger** (user 2026-12-21): the ablation (246) gives measured tardy days 131/100/80 (`full`) against 6/13/0 (`no-stability`), seeds 101-103. Hypothesis of the user: early on the floor is not full, phantoms leave gaps, and the frozen horizon keeps them from being filled. Also a test run with the half-shift horizon (260) before the cluster rerun.
- **Done:** analysis of stored histories only, scripts and outputs in `results/stability-analysis/`; ablation histories of seeds 101-103 copied from the home PC to `results/ablation-pc/` (session "Ablation study"). Configuration `experiments/ablation-halfshift-daily-load95.json` (arms `full-day`, `full-half`, `no-stability`, seed 101, otherwise as `ablation-daily-load95`) for the test run.
- **Found:**
  - Phantoms (main2 load95, all arms stable with the one-day horizon): no difference in measured tardy days (daily, sum over seeds 101-105: `ga` 693 vs `ga-phantoms` 702, `cpsat-ga` 729 vs `cpsat-phantoms-ga` 800, `cpsat` 1220 vs `cpsat-phantoms` 1189; peak `ga` 936 vs 907) nor in worker use on days with a backlog of at least 100 operations (0.58-0.64 with and without). main2 has no arm without stability, so this shows only that phantoms add no measurable loss on top of the stability rule. The ablation has no phantoms, so phantoms cannot explain its result.
  - Lost capacity, not lost ordering: on working days with a backlog of at least 100 operations the workers are busy 0.58 of the shift (`full`) against 0.76 (`no-stability`), the mills 9.3 against 11.7 h per day; the run ends on day 36 against day 30 (`summary.py`, `machines.py`). `no-stability` also uses more overtime (3842-4251 vs 2958-3379 min).
  - A gap in the code (of the planner, not of the model; by (264) not the main cause, see there): when the dispatcher sets up the frozen part (`planners/dispatching.py`, `_dispatch`, `state.machine_free[m] = max(state.machine_free[m], end)` per frozen operation) a machine counts as free only after the end of its **last** frozen operation; a new operation's earliest start is `max(ready_at, machine_free)`, with no insertion into earlier gaps (workers do have a gap search, machines do not). So machine idle time in front of or between the operations of the horizon cannot be filled. (C7$^h$) itself allows it. Hand check `gap_demo.py`: frozen [60, 120) on M1, a free operation of 60 minutes ready at 0 is placed at [120, 180) instead of [0, 60). This hits the rule planner, the GA (its decoder) and CP-SAT's EDD start plan; the CP-SAT model places intervals with NoOverlap and is not bound by it (not checked by a run). With the one-day horizon a mill whose next planned operation lies tomorrow morning stays closed for new work until then. The user's hypothesis holds in a general form for the decoder: gaps in front of the frozen part stayed empty, without phantoms; (264) shows that such gaps are rare in the large calls.
  - Plans right after a complete rescheduling (`planned_idle.py`, REPLANs with at least 50 operations planned after two days): `full` plans the first day less densely than the second (workers 0.47 vs 0.51), `no-stability` the opposite (0.62 vs 0.47); mills on the first day 0.41 vs 0.47. At the 44 arrival REPLANs with the same seed and t the gap is smaller (workers 0.59 vs 0.65, mills 0.41 vs 0.43), since the states have diverged by then.
  - Promises: in `full` the broken promises match the tardiness (promise tardy days 130/98/81 against measured 131/100/80; promises after the due date 0-7 days per run): they are broken as the due dates are; no sign that they cause delay. Not separable, since `stable: false` removes horizon, promises and their level together.
- **Limits:** the histories hold repair and rescheduling of one t as one change, so the frozen set is approximated by "left unchanged by the REPLAN"; (b) whether the delay of the late orders arises inside the frozen part and (c) how often frozen operations block more urgent ones were not measured (needs due dates and the frozen set per call; the decisions log of (261) has it for new runs). How much of the 18-point gap in worker use the decoder rule explains, and how much the fixed start times themselves (early finishes inside the horizon close only by repair), is not separated; the half-shift run shrinks both.
- **Open:** fix of the dispatcher, decided and done in (264); the half-shift test run was dropped by the user for unit tests; whether the cluster configurations stay: with the fix of (264).

## 2026-12-21 (262) — [thesis] 5.2 split into subsections; cross-pass items noted — seipl27 `05786a3`
- **Decided** (user 2026-12-21: "yes, add the cross-pass section and restructure 5.2"): 5.2 = intro (role, the two rules named, inputs, common frame, `tab:baselines`), 5.2.1 Dispatching Rules (`sec:baselines-rules`: due-date contrast, Pinedo, Doh, bridge to 5.3), 5.2.2 CP-SAT (`sec:baselines-cpsat`: reason from Lan, formulation, lexicographic solve, R1 todo). Open items for later go to `seipl27/kapitel5-flow-review.md`, section "Open for the chapter 5 cross pass" (X1-X7).
- **Done:** `seipl27/Text/kapitel5.tex` 5.2: sentences moved, no wording change except "The two rules are"; all provenance comments, todos and DRAFT markers moved with their sentences. Private build clean, 5.2 about 1.4 pages. One 12 pt overfull box in the intro paragraph, unchanged by a wording test, most likely the margin todo.
- **Found:** (261) changes CP-SAT (EDD start, later terms run after a term without solution); two sentences of 5.2.2 describe 11c8523 and no longer match 02bc657. Not changed, noted as X7 (new claims, claim list first).
- **Qualifiers removed:** none.

## 2026-12-21 (261) — CP-SAT with EDD start, no probing in the level solves, (M11) and decisions in every run — 02bc657

- **Decided** (user 2026-12-20/21): fix the rule fallbacks of `cpsat` ("Ich denke CP-SAT beheben zu lassen wäre auf jeden Fall wichtig"); CP-SAT continues from the better of the kept plan and the EDD plan, named "CP-SAT with EDD start", with a count of how often CP-SAT improves it; lower levels run on after a level without solution ("a gain in buffer and completion levels is also good"); the budget stays split evenly; probing off ("So turn off probing"); (M11) in every run ("yes"), the decisions log ("Add it"); commit, rebase onto 80a3ed3 and merge into main ("yes"). The GA is the planner of the ablation ("Using ga for ablation is fine").
- **Done:** `b89bcf2` `cpsat_planner`: start plan = better (by the objective) of the current plan (`dispatching.repaired_plan`, if the checker accepts it from the snapshot; operations it lacks placed by EDD + ECT and by CP-SAT's hint completion, the better counts) and EDD + ECT; it is the hint and is returned unless CP-SAT is strictly better; `_solve_levels`: a level without solution keeps the one before it (the completed hint at level 1), the next ones run; report `start`, `repaired_levels`, `edd_levels`, `start_levels`, `levels`, `improved`, `level_statuses`, status KEPT / FALLBACK + `solver_status`; `control/phantoms.py` no longer drops phantoms on FALLBACK. `212e061` (M11) per REPLAN (`near_term`) and summed in the row; `ga.py` imports `repaired_plan`. `b1c0e58` `plans/<policy>-<seed>-decisions.jsonl`. `77931c5` `cp_model_probing_level = 0` in the level solves. Independent review (Sonnet, two passes): one regression (MES bridge reads FALLBACK), fixed. Suite on the merge: 2195 passed, 1 skipped. [12](12_cp-sat.md) §5, §6, §7, §7b, §7d; [23](23_metrics.md) (M11); [24](24_rerun-changes.md) R1, R2, R9–R11; [33](33_order-release-interface.md); `tests/test_cpsat_fallback.py` expects KEPT.
- **Found** (laptop `pauls_notebook`, Ryzen 5 7535HS, 8 threads, calls captured from rolling `main2-daily-load95` runs; `results/cpsat-keep-hint/`, `results/cpsat-presolve/`): in 243 of the 244 old fallbacks after a disturbance the hint completion was OPTIMAL; CP-SAT reports the complete hint only after presolve, and presolve probing outlasted the level's share (6 of 30 s) from about 1000 operations. EDD + ECT beat SPT + ECT on large calls in 73 of 83 and 58 of 60. INFEASIBLE completions at arrivals: the unrepaired plan contradicts the snapshot (6 of 58; solver right, also without presolve). With EDD start and probing: 11 of 14 large calls after a disturbance returned plain EDD; with probing off every one of 20 calls improved its start plan, none worse (gains mostly in buffer shortfall and total completion). Undisturbed arrivals, new against old code (18 calls): tardy days fewer 2, equal 14, more 2. Phantoms in the EDD plan push real orders back: 18 of 57 calls more tardy days (large calls +1.7 at a level of 75), not changed. Merge into main: the uncommitted state of the checkout was backed up and restored; 30 other files byte-identical, the five overlapping files combined (`cpsat.py`: the new planner replaces the uncommitted SPT fallback, as agreed).
- **Closed since:** the cluster rerun is submitted as main3 (282); the wall-clock limits stay (user, (282)); smoke check on the ablation smoke configuration (seed 101, three arms): the `near_term_*` of `run_ablation.py` equal the run's own in every arm.
- **Open:** repair the old orders before an arrival call (not measured); thesis 5.2 and chapter 7: CP-SAT with EDD start and the share of calls that return plain EDD.

## 2026-12-21 (260) — Half-shift frozen horizon for the main2 experiments — afe1204, 701c704
**Decided** (user 2026-12-21): the stability rule freezes at most half a shift, within the current one, and at least
30 minutes ("yes. Lets do 30 minutes"): $t^{fr} = \max\{t + 30, \min\{t + (h^E - h^S)/2,\ h^E \text{ of the day of } t\}\}$
for $t$ in the regular shift of a working day (dental calendar: at most 285 min; at 17:29 it reaches 17:59, into the
overtime); outside the regular shift (overtime, night, weekend) no horizon. Operations starting before $t^{fr}$ and
ending after it stay frozen. A p-batch run stays open only below capacity; a full run (carriers in the current plan
$= c_s$) is fixed, with all its carriers or not at all. Applies to all main2 configurations ("We need to run all of
main2 anyway"). New policy field `frozen_horizon`, default `"day"` (the old rule; left out of the hash, older
configurations keep their rows). (M11) `near_term_changes` keeps its one-working-day window. Merge approved by the user.
Addendum (user: "I thought this would be a variable in the formal model and only set for the experiments"): $t^{fr} \ge t$ is a parameter set by the policy, settings `day` and `half_shift` (`701c704`, math/05 §6, notation).
**Done** (`afe1204`): `control/stability.py`: `half_shift_end`, `MIN_HORIZON = 30`, `stable_planner(..., half_shift)`,
`frozen_keys(..., full_batches)` (p-batch runs grouped by `model.compiled.batch_key`, fixed whole when full).
`experiment.py`: `PolicyConfig.frozen_horizon: Literal["day", "half_shift"] = "day"`. `scripts/make_main_experiments.py`:
`FROZEN_HORIZON = "half_shift"` in its `__main__` (not in `main_config`, so ablation and o12 sweep keep the one-day
horizon); the 12 `experiments/main2*.json` regenerated, only `"frozen_horizon": "half_shift"` added per policy (all
their hashes change). Tests `tests/test_stability.py`: `test_half_shift_end_by_hand` (incl. the minimum at 17:05,
17:10, 17:29), `test_half_shift_fixes_a_full_p_batch_run_whole_and_leaves_one_below_capacity_open`,
`test_stable_planner_with_the_half_shift_horizon` (rule and CP-SAT; 09:40 and overtime 18:00), zero-disturbance test
with both horizons. Full suite: 2194 passed, 1 skipped. `math/05` §6 (half-shift paragraph, implementation, open
point, change log), `math/notation.md` ($t^{fr}$).
**Found:** a full oven run is now fixed before it starts; before, frozen p-batch operations came only from started
runs. Rule and CP-SAT handle it (checker clean); the GA plans with the dispatcher. `make_o12_sweep_experiments.py`
regenerates a different `o12-sweep-daily-load95.json` than the committed one (rework/mill_flipped setup 3, removal 2
vs. 0/5): older generator drift, file left unchanged.
**Open:** thesis sections built on the one-day horizon: `seipl27/Text/kapitel4.tex` §"Frozen horizon" (l. 833–858,
incl. the "no source" sentence l. 858) and `seipl27/Text/anhang-constraints.tex` C15$^h$ conditions (l. 65 ff.).
Replacement texts for the thesis in the notes of the session "Frozen horizon: half a shift, full p-batches"; [24](24_rerun-changes.md) R9.

## 2026-12-21 (259) — [thesis] 5.2 Baselines in prose, detail review round 1 applied — seipl27 `05786a3`
- **Done:** `seipl27/Text/kapitel5.tex` 5.2 turned from bullets into prose from the approved claim list (claim list of protocol (231) as amended by (257)). Paragraphs: choice (role, rules with their contrast, reason for CP-SAT), baselines as inputs, common frame, table, dispatching rules, CP-SAT (formulation, then lexicographic solve), bridge to 5.3. Reordering from flow-review hints B4 (rule contrast into the choice), B9 (carrier sentence into the `tab:baselines` caption), B11 (decoder sentence as the closing bridge); W5 "first level" became "first term"; `\cref{sec:model-dynamics}` added after "base plan"; `\acs` in the table so SPT, EDD, ECT are expanded first in prose. The R1 placeholder bullet is now only its `\todo{missing}`. Not applied, since each would add a claim: B6, B7, B8.
- **Done:** detail review by a fresh verifier (findings in the side-session notes, `rev-52-detail.md`): no claim, qualifier, todo or provenance comment lost. Applied on the user's go (2026-12-21, "Apply as recommended"): D1 (seeding: "plans of several dispatching rules, among them the two rules of the baselines", checked at `planners/ga.py:153-156`, `:206-220@11c8523`), D2 ("Like our rules" for Doh), D3 (src above the rule sentence), D4 ("Beyond the baselines" opens the bridge), D5 (choice paragraph split), D7 (caption DRAFT marker, "given, not decided"), D8 ("One reason for CP-SAT is that" instead of "We chose CP-SAT because"), D11 ("more closely than SPT"). D10 checked without text change: all 17 `experiments/main2-*.json` set `call_budget` and `call_time_limit`. D6 kept (DRAFT marker after `\paragraph`, as in 5.3), D9 rejected (5.1 covers phantom orders). No second round.
- **Done:** check-build clean in a private output directory (the shared build collided with parallel builds); 5.2 takes about 1.35 pages (pp. 32-33), budget 2 (S5).
- **Qualifiers removed:** none. Weakened on purpose: the reason for CP-SAT (D8). Dropped as repetition: the second "the constraint programming solver of OR-Tools" in the CP-SAT paragraph.
- **For cross pass:** ch. 4 "level" vs "term"; 5.1 names CP-SAT before 5.2 introduces it; "time budget" vs "time limit" (W6); 5.3 seeding must match D1; rules ignoring promises stated in 5.1 and 5.2 (W9); B6-B8.

## 2026-12-21 (258) — [thesis] 5.1: user check of 5.1.1, flow review W2 and W3, two reasons as design choices — seipl27 `e5c22ba`
- **Done:** `seipl27/Text/kapitel5.tex` 5.1.1: Vieira cites merged into pp. 50-52, verify todo for Vieira, Morinaga and Suwa and the DRAFT markers of 5.1.1 removed (user 2026-12-21: "All verified", "5.1.1 is fine. Markers can be removed"). The Shiau todo stays.
- **Decided** (user 2026-12-21): W2 applied in the 5.1 intro ("Yes, W2 is also fine"): the sentence now names the complete rescheduling after a trigger, crefs `sec:brkga`, and the budget todo points to chapter 6. W3: 5.1.2 unchanged, its wording fits 5.2 and 5.3.
- **Decided** (user 2026-12-21): two design choices (C4-13, no hedge, no search). Event-driven, because we assume the shop floor reports each start and completion as it happens (assumption, `\todo{missing: case source}`). Largest value instead of a sum, because one longer operation pushes all later ones back and a sum would count that delay once per operation behind it (the user's reason; Claude's first proposal, absorption by the repair, was wrong, since the triggers compare with the anchor).
- **Done:** three sentences marked `% DRAFT(claude)`; two shortened so that 5.1 stays at 3 pages (5.2 starts at p. 32). check-build clean.
- **Qualifiers removed:** none.

## 2026-12-21 (257) — [thesis] Flow review of 5.1 to 5.3; must findings applied in 5.2 and 5.3 — seipl27 `72a2daa` (chapter 5); `acronyms.tex` uncommitted
- **Done:** three read-only reviews (5.2, 5.3, 5.1 to 5.3); findings in `seipl27/kapitel5-flow-review.md`.
- **Decided** (user 2026-12-21): "Lets wirte chapter intro when 5.4 is written in bullet points. Any changes with 5.1 should be discussed with the 5.1 session. Beside that apply the must ones".
- **Done:** `seipl27/Text/kapitel5.tex` 5.2: role of the baselines, the baselines as inputs of the other planner variants (start plan, seeds, CP-SAT at arrivals), every planner takes the started operations and the frozen horizon as given; `acronyms.tex`: SPT, EDD, ECT. 5.3: opening bullet (third planner, D1), decoder described before `tab:keys` (which rules the keys replace), "iteration" of the decoder instead of "step", first bullet of "Search and warm start" links the GA to the policy (call, variants, frozen horizon, phantom orders). W2 and W3 for 5.1 sent to the 5.1 session.
- **Qualifiers removed:** none.
- **Open:** chapter intro (W1) after 5.4; should and could findings not applied.

## 2026-12-21 (256) — [thesis] Own claims of chapter 4 reclassified (C4-14) — seipl27 `72a2daa`; `math/` in the commit of (299)
- **Decided** (user 2026-12-21, "Apply as recommended"): `seipl27/decisions.md` C4-14, from the questions of (255).
- **Done:** `kapitel4.tex`: 4.2.3 claims only C7 as own (C6 a design choice), eq:derivation stays; 4.2.4 hedge "We found no source ... for a share carried by a batch", own sentence "The shares carried by a batch and the exact form of the constraints C11 and C12 are our own" (DRAFT); 4.2.6 own sentence on C14/C15 removed, its `own:` token replaced by a design-choice note, search records kept; the hedge now sits at C15h, backed by the 2026-12-16 record (DRAFT). `math/03` §7, `math/04` §7. Build exit 0, lint 0 errors.
- **Qualifiers removed (rule 10):** the hedge "We found no source in the literature we checked that states the constraints C14 and C15 in this form" (moved to C15h with new content); the hedge item "or for shipping cutoffs" (4.2.4); "is our own" for C1', C6, C14 and C15.
- **Open:** the user's read of the two DRAFT sentences.

## 2026-12-20 (255) — [thesis] Chapter 4 own claims checked against C4-13: token and wording fixes — seipl27 `72a2daa`
- **Found** (read-only check, note `ch4-own-claims-c4-13.md`): 14 contributions, 5 design choices, 17 not affected; 6 hedges, each at the first contribution of its subsection, none at a design choice. Five "is our own" sentences had no `own:` token, which the lint does not detect.
- **Done** (minute fixes under the stop rule): `own:` tokens for C1'/C11/C12 with a search pointer (W1), C13 (S1), C15h (Y1), the promise rule (Y2) and eq:tardiness (O1, stale "declared own" comment removed); "a modeling decision of ours" → "We chose this order of the terms." (O2); dynamics comment cites C4-13 (X1). No hedge and no "is our own" removed. Build exit 0, lint 0 errors.
- **Qualifiers removed (rule 10):** none.
- **Open** (user): Q1 C1' as a design choice; Q2 C14/C15 as a design choice, hedge then to C15h; Q3 eq:derivation and C6 as design choices; Q4 (W2) keep or narrow the workers hedge item "shipping cutoffs" (not searched as such); Q5 confirm 4.2.2 needs no "is our own".

## 2026-12-20 (254) — [thesis] Rule for own claims: contribution or design choice — seipl27 `72a2daa`
- **Decided** (user 2026-12-20): the novelty hedge only where a sentence claims priority (contribution); a design choice is worded "we chose" / "we set" and needs no hedge and no search. Short rule in `seipl27/CLAUDE.md` (drafting rule 2), details in `decisions.md` C4-13, which narrows C4-5. The repair criterion of 5.1.1 and the BRKGA join key are design choices.
- **Done:** rule drafted, reviewed by an agent (split by the priority test instead of "compared with a source", out-of-scope cases, tag for design choices, D1, loophole closed by the claim list), shortened to about 110 words for `CLAUDE.md`. 5.1.1: hedge removed from the repair criterion, C4-5 hedges restored at the first contributions of 5.1.1 and 5.1.2. Join key in 5.3 passed to the session that edits 5.3.

## 2026-12-20 (253) — [thesis] 5.3: join key is a design choice — seipl27 `72a2daa`
- **Decided** (user 2026-12-20, via the session on 5.1: "It is a design choice"): the join key of the BRKGA claims no novelty, in line with D1.
- **Done:** `seipl27/Text/kapitel5.tex` 5.3: the sentence "We found no source in the literature we checked for this use of a key, and it is our own." is replaced by "We chose to let the decoder form the batch, ..."; the origin in `tab:keys` reads "our choice"; the exponential delay window is worded as a choice ("We chose the exponential form"). The search record stays in the comment.
- **Qualifiers removed:** "in the literature we checked" for the join key, since the sentence no longer claims priority.

## 2026-12-20 (252) — [thesis] History comments removed from chapters 4 and 5 — seipl27 `72a2daa`
- **Decided** (user 2026-12-20): remove only the LaTeX comments that record history (moved, former text, shortened, review IDs, review status); keep every provenance comment (`src`, `lit`, `own`, `search`, `decision`, `case`, `nopage`, `DRAFT(claude)`) and every reason a reader of the tex needs.
- **Done:** `seipl27/Text/kapitel4.tex`: 54 lines removed, 4 trimmed (113430 to 106075 bytes, 1106 to 1052 lines). `seipl27/Text/kapitel5.tex`: 3 lines removed, 5 trimmed (44653 to 43970 bytes, 477 to 474 lines). Every removed "Moved to" text was checked against its destination (`kapitel5.tex`, `Chapter5-8-backlog.md`, `Chapter2-backlog.md`). Backups in the side-session notes folder.
- **Found:** PDF text (`pdftotext -layout`) identical, 64 pages, `main.aux` identical except the `srcline` of the bookmarks. The lint count of open `\todo{verify}` in kapitel4 dropped from 20 to 18: both were in the commented-out former text of the R1/R10 block, which `Chapter5-8-backlog.md` (row "ch. 5 (implementation, fallback) and ch. 6 (reproducibility)") still tracks.
- **Qualifiers removed:** none (no printed text changed).

## 2026-12-20 (251) — [thesis] 5.1: repair merged with the triggers, thread of the section revised — seipl27 `72a2daa`
- **Decided** (user 2026-12-20): no subsection of its own for the shift repair; 5.1.1 is "Repair and Triggers", 5.1.2 "Stability". The details of the repair go to the new appendix `app:shift-repair`.
- **Found:** the old text compared the repair only with the left shift and read as if moving in both directions were the difference to Yang & Geunes 2008. They define both (right shift p. 1271, left shift p. 1272) and combine them. The difference is several machines and workers, and the rule for which operation moves earlier.
- **Done:** right shift named as a common method (Vieira et al. p. 54, Ouelhadj & Petrovic p. 420). Introduction: reason for two strategies first, then the order repair, triggers, limited changes. The "Limits" sentences moved to the triggers and the promises they concern; own claim on the triggers after the literature. Appendix: bound $t$ for overdue operations and the calendar step corrected against `planners/repair.py`. Pins of the tardiness trigger: `80a3ed3`.
- **Qualifiers removed:** none.
- **Done** (user 2026-12-20): 4.2.6 points to `sec:policy`, `sec:policy-stability` and `app:frozen-horizon`, three todos removed.

## 2026-12-20 (250) — [thesis] 5.1: comments of the user on the introduction — seipl27 `72a2daa`
- **Done:** `seipl27/Text/kapitel5.tex`, `sec:policy`: (1) the policy acts at every event and the repair runs only if the execution left the plan (`control/rescheduling.py:_unaffected`); (2) snapshot defined by its contents, with a reference to 4.2.6; (3) reference to 5.1.3 at the phantom orders; (4) claim on repair and complete rescheduling (Ouelhadj & Petrovic p. 419) verified by the user, marker removed; (5) Ouelhadj & Petrovic 2009 p. 419 added as second source for the three policy types, new `\todo{verify}`.
- **Found:** the three types are still in use in a review of 2024 (Holguin Jimenez et al., not in Zotero, lead in `Chapter2-backlog.md`). Song et al. 2025 (PDF p. 14) name only event-driven and cycle-driven rescheduling.
- **Shortened to stay at 3 pages:** repetitions only; also cut: the reason for the peak exception of the forecast ("more orders arrive on some days than forecast"), which chapter 6 has to state. Qualifiers removed: none.
- **Decided** (user 2026-12-20): 5.1 keeps Vieira et al. 2003 and Ouelhadj & Petrovic 2009 for the three types; Holguin Jimenez et al. 2024 is not cited there.

## 2026-12-20 (249) — Ignored later planned starts: count for CP-SAT and the GA — `results/early-start-check/` in the commit of (299)
- **Trigger:** open point of (248), passed on by the user: do CP-SAT and the GA meet the rule "a released operation is not held back when a later plan moves its start" more often than EDD?
- **Done:** counted from the stored histories of `main2-*` at load 95 (60 runs, about 2010 operations each), no new runs: operations released under an older plan, moved later by a complete rescheduling and started before that new start. Script and output: `results/early-start-check/`.
- **Found** (mean per run; daily / peak):

  | Policy | started early | of these more than 60 min |
  |---|---|---|
  | `cpsat` | 25 / 29 | 19 / 25 |
  | `cpsat-phantoms` | 20 / 25 | 17 / 21 |
  | `cpsat-ga` | 14 / 14 | 10 / 12 |
  | `cpsat-phantoms-ga` | 14 / 15 | 10 / 12 |
  | `ga` | 8 / 11 | 6 / 9 |
  | `ga-phantoms` | 11 / 12 | 9 / 9 |

  At most 1.5 % of the operations per policy; the GA is affected less than CP-SAT. The largest gap is 3850 min. SPT (`main2-rule-*`, seed 101) has 14 and 18 above 60 min, the same order as the 19 of EDD in (248).
- **Limits:** the histories do not separate every regular left shift at the moment of the start, and the method differs from (248), so compare only the counts above 60 min. The `cpsat` rows contain the fallback of (235). The effect on tardiness and overtime was not measured.
- **Recommended** (session "Timo Vision Experimente"): keep the rule and name it as a limit in 5.4; a change would also invalidate the ablation that is about to start.
- **Decided** (user 2026-12-20: "Ja, so lassen"): the rule stays and is named as a limit in 5.4. This also answers the open point of (248).
- **Open:** count again on the new rows.

## 2026-12-20 (248) — [thesis] 5.4 (implementation) as bullet points, one review applied; count of ignored planned starts — seipl27 `72a2daa`
- **Done:** `seipl27/Text/kapitel5.tex` 5.4 in five paragraphs (instance, simulation, verification, CP-SAT, reproducibility); the exact cut of the phantom route is in appendix `app:phantom-route`. Not yet read by the user. About 1.5 pages as bullets, the budget is 1.
- **Found:** an operation that is released but still blocked is not held back when a later plan moves its start to a later time (`sim/des.py:299-306@11c8523`, documented in [13](13_des.md)). One run counted with a temporary script outside the repository (`main2-edd-daily-load95`, planner variant `edd`, seed 101): 56 starts before the planned start, median 1 min, 19 of them by more than 60 min, maximum 3763 min; the run reports 2015 operations.
- **Limits:** one seed and only EDD + ECT. The count says nothing about CP-SAT and the GA, which can delay operations on purpose, and the effect on tardiness was not measured.
- **Open:** whether the rule stays (user, before the rerun); the same count for CP-SAT and the GA.

## 2026-12-20 (247) — [thesis] "Planner variant" replaces "policy of the experiments" — seipl27 `72a2daa`; `math/` in the commit of (299)
- **Decided** (user 2026-12-20): an entry of `policies` in `experiments/*.json` is called a **planner variant** in the thesis, since the rescheduling policy is the same for all of them. The code keeps `policies`. Replaces the term added in (245).
- **Done:** [terminology](terminology.md); `seipl27/Text/kapitel4.tex` (4.1.3, 4.2.6, 4.2.7) and `kapitel5.tex` (5.1, 5.4). In 5.1.3 "three parts of the policy" became "three mechanisms", since phantom orders belong to the planner variant.

## 2026-12-20 (246) — Ablation of the rescheduling policy: design fixed before the runs — 80a3ed3 (code)
- **Question:** what do (a) the triggers between arrivals and (b) the frozen horizon with the promises contribute?
- **Decided** (user 2026-12-19/20): home PC, daily-load95 (no instance outside the Schöne Welt exists), 7 measured and 7 run-out days, overtime as tertiary metric, longer calls than 30 s, the GA as planner ("Dann nehmen wir den GA für die Ablation"), since CP-SAT mostly returns its EDD start plan in large calls ((235) and the session on the fix). The tardiness trigger belongs to the triggers (238).
- **Design** (proposed by Claude): `experiments/ablation-daily-load95.json`, policies `full`, `no-triggers` (arrivals only, repair in between), `no-stability` (`stable: false`), `full-repeat`; seeds 101-106, `full-repeat` 101 and 102; 45 s after a disturbance and 90 s at an arrival; the same EDD + ECT start plan in every arm (no solver, so no noise from the start); no phantoms, (O11), tolerance 15. One run at a time, seed by seed over the arms, the repeats last. Stop only for lack of time, then the complete seeds count.
- **Metrics, fixed now:** primary `measured_tardy_days`; secondary `measured_buffer_shortfall`, near-term changes (number and share, (M11)), promise metrics (M12), reschedulings, planner time; tertiary `overtime` (whole run). Comparison: difference arm minus `full` per seed, mean and all six values. Six differences of one sign give a two-sided exact p of 0.031 per comparison, not corrected for the two comparisons. A mean difference within the range of `full-repeat` minus `full` is reported as no detectable effect. The results are logged also if a part shows no benefit.
- **Done:** `scripts/make_ablation_experiments.py`, `scripts/run_ablation.py`, `metrics.near_term_changes`, [23](23_metrics.md) (M11), (M12), [notation](notation.md).
- **Checked:** smoke run on the laptop (seed 101, 1 + 1 + 1 days, 5 s / 3 s), all four arms finish; promises recomputed equal the run's own in the arms with `stable`. Share of near-term changes 22 % (`full`), 20 % (`full-repeat`), 89 % (`no-stability`), 0 of 111 (`no-triggers`): the metric separates the arms. The values are no result.
- **Limits:** `stable: false` removes the horizon, the promises and one objective level together and enlarges the search per call, so (b) is measured as one package. The PC rows are compared only with each other. Seeds 101 to 105 are those of `main2-*`, but the daily variants differ, since they are drawn for 7 days.
- **Committed and started** (user 2026-12-20: "Ja, starten"): code, scripts and configuration in 80a3ed3 (with the code of (236), (238), (243)); `math/23` in b035ccf, `math/notation.md` in the commit of (299). Smoke run of the four arms on the PC first, then all 20 runs on 2026-12-20 about 20:10 on the home PC, worktree `~/code/factory-simulation/.worktrees/ablation` at 80a3ed3, `scripts/run_ablation.py --out results/ablation`. Estimate 32 to 40 h.
- **Confound found during the runs** (2026-12-21, protocol (263), [24](24_rerun-changes.md) R12): on 80a3ed3 the GA's decoder leaves the machine gaps in front of frozen operations empty. `full` and `no-triggers` contain this effect, `no-stability` (no frozen part) hardly. The cost of the frozen horizon measured here may therefore be overstated by an unmeasured share. The runs go on; a rerun of `full` on the fixed code is proposed to the user once all 20 runs are in.
- **Open:** results.

## 2026-12-20 (245) — [thesis] 5.1 in three subsections — seipl27 `72a2daa`; `math/` in the commit of (299)
- **Decided** (user 2026-12-20): 5.1 is divided into 5.1.1 Shift Repair, 5.1.2 Triggers and 5.1.3 Stability (frozen horizon, promises, phantom orders), since paragraph headings belong inside a subsection. The corrections to the approved bullets listed in (242) are confirmed.
- **Done:** `seipl27/Text/kapitel5.tex`: labels `sec:policy-repair`, `sec:policy-triggers`, `sec:policy-stability`; the limits moved to the end of 5.1.2, since all of them concern the triggers; new introduction to 5.1.3, marked as our own reading. Qualifiers removed: none; the clause "so that this part of the policy does not differ between the planners" was cut as a repetition of "by the same rule for every planner".
- **Done** (user 2026-12-20): "rescheduling policy" and "policy of the experiments" added to [terminology](terminology.md).
- **Open:** 4.2.7 says that the model addresses stability in two ways (frozen horizon, promise tardiness), 5.1.3 names three parts of the policy; no experiment isolates the effect of the phantom orders on stability. 5.2 to 5.4 still use paragraph headings directly under the section.

## 2026-12-20 (244) — [thesis] 5.1: three changes and two literature searches — seipl27 `72a2daa`; `math/` in the commit of (299)
- **Decided** (user 2026-12-20): the forecast is called correct on average except in the peak configurations; "Limits" names that the buffer trigger can fire although an order improved; the sentence that the triggers decide when another machine or sequence matters is dropped.
- **Found:** Shiau et al. 2026 (preprint, `F5VQRD7Z`) already combine a repair with fixed sequences, a full rescheduling with a frozen horizon and a rule that chooses (pp. 9-13), for a flexible job shop without batches or workers. Their newly late jobs (p. 12) are close to the tardiness trigger (R5); [05](05_rescheduling-frozen-part.md) §3 now names this precedent.
- **Done:** `seipl27/Text/kapitel5.tex` 5.1: the contribution is delimited against this preprint, the tardiness trigger is marked as resembling it. Search records in the text, leads in `Chapter2-backlog.md`.
- **Open:** chapter 3 should use the same wording for the contribution.

## 2026-12-20 (243) — GA logs its starting plans, for chapter 7 — 80a3ed3; `math/` in the commit of (299)
- **Decided** (user 2026-12-20, via the session "Timo Vision Experimente", see (241)): chapter 7 compares the GA with its own first population; the runs must log what this needs.
- **Done:** `GaResult.start_plan`, `rule_plan`, `rule_plans`; `ga_planner` reports `rule_levels`, `start_levels`, `ga_levels`, `repaired_levels`, `levels` and `rule_plans` per call, the values per level of the objective as in CP-SAT's report (`planners/ga.py`). [14](14_genetic-algorithm.md) §3b. Test `test_ga_reports_the_levels_of_its_starting_plans`, the `kept` test extended.
- **Checked:** the search is unchanged: old and new code give the same plan, value, evaluations and history on three toys and the dental example, two seeds each, generation limit. In a short rolling run (daily-load95, seed 102, 2 + 2 days, 3 s per call, laptop) all GA calls carry the fields in the plan history, 32 of `ga-phantoms` and 17 of `cpsat-ga`, full and triggered, and the order `levels` <= `ga_levels` <= `start_levels` <= `rule_levels` holds in each.
- **Limit:** the fields compare plans within one call. They do not show the effect on the realized tardy days, because later calls depend on the plans before them; that would need an arm of its own that stops after the first population (not built).
- **Open:** none; committed with (236) and (238) in 80a3ed3.

## 2026-12-20 (242) — [thesis] 5.1 (rescheduling policy) in prose, two reviews applied — seipl27 `72a2daa`
- **Done:** `seipl27/Text/kapitel5.tex`, `sec:policy`: the bullet points approved in (239) as prose, about 2.7 printed pages with the chapter heading (budget 3). One detail review against code and cited pages, one cross review; reports `rev-51-detail.md` and `rev-51-cross.md` in the notes folder of the session.
- **Changed against the approved bullets, for the user to confirm:** a batch moves to the latest start that one member needs, breaks can also be added (`planners/repair.py`); "can save computing time" (Ouelhadj & Petrovic p. 419); three policy types "have been studied" (Vieira et al. p. 51); the anchor makes small deviations add up; the buffer loss measures the growth of the shortfall; "a policy of the experiments" defined as policy plus planner with or without phantoms; the own parts named next to the combination; the later operations of the orders on an open oven run's carriers are planned again too; domains of the thresholds.
- **Qualifiers removed:** none of "we assume", "in the literature we checked", "in the experiments". The reason "so that the planners are compared under equal conditions" was narrowed to "so that this part of the policy does not differ between the planners", since the rules ignore promises and two GA policies had another budget.
- **Found:** "the forecast is correct on average" does not hold for the `peak` configurations (5 orders a day during the peak, forecast 4, `experiment.py:Days`); left in the text with a `\todo{decision}`.
- **Open:** that decision; whether 5.1 names the case in which the buffer loss fires although an order improved ((238), [24](24_rerun-changes.md) §3); search record for the combination claimed as contribution and for the tardiness trigger; pin of the tardiness trigger; "Chapter B" instead of "Appendix B" in print (`main.tex`).

## 2026-12-20 (241) — [thesis] GA against its first population in chapter 7 — seipl27 `72a2daa`
- **Decided** (user 2026-12-20): chapter 7 compares the GA with its own first population. No ablation of the single keys; it stays a limit in 5.3.
- **Found:** the `main2-*` histories do not hold the value of the first population; `GaResult.history[0]` has it, `planner.last` does not pass it on. The recorded plans also lack batch ids and share lengths, so a replay is not straightforward.
- **Open:** add the value to the report of `ga_planner` before the load 95 rerun (no code changed here).

## 2026-12-20 (240) — [thesis] 5.3 (BRKGA) as bullet points, one review applied — seipl27 `72a2daa`
- **Done:** `seipl27/Text/kapitel5.tex` 5.3, parameter table in the appendix (`app:ga-parameters`), Doh et al. 2013 as source for combined machine and sequencing rules in 5.2. Not yet read by the user.
- **Found:** the threshold of the join key is known (Gonçalves & Resende 2011, p. 492); only its use for s-batches is own. The population of 100 is below the rule of the cited source (10 per activity, p. 478), and no reason is recorded.
- **Open:** reason for the population; whether chapter 7 gets a small ablation of the keys and of the search against the first population; pin of R3.

## 2026-12-20 (239) — [thesis] Bullet points of 5.1 and 5.2 approved — seipl27 `72a2daa`
- **Decided** (user 2026-12-20): the bullet points of 5.1 and 5.2 are approved; 5.1 is written in prose in a session of its own, with reviews and within 3 pages; EDD enters the chapter; 5.2 describes the corrected CP-SAT and is adapted when the rerun is in.
- **Done:** `seipl27/Text/kapitel5.tex`: 5.1 with the tardiness trigger of (238) (R5), which the user has not seen in the text yet; 5.2 with SPT and EDD, shorter and cited, fallback left as a todo (R1, R2).
- **Open:** pins after the commit of the new code; source for ECT as a machine rule.

## 2026-12-20 (238) — Tardiness trigger built — 80a3ed3; `math/` in the commit of (299)
- **Decided** (user 2026-12-20, via the session "Timo Vision Experimente", see (237)): a complete rescheduling when a repair raises the tardiness of an order.
- **Done:** `max_tardiness_increase` in `ReschedulingPolicy` and `PolicyConfig`, `_tardiness_increase` (`control/rescheduling.py`), trigger name `tardiness`; left out of the digest when unset (the digests named in (236) are unchanged). [05](05_rescheduling-frozen-part.md) §3, [notation](notation.md). Tests in `tests/test_working_triggers.py`.
- **Found:** the undisturbed `main2-*` rows have 0 repairs, so the trigger cannot fire there and these rows stay valid.
- **Found (buffer trigger, unchanged):** an order that is late in the anchor has no shortfall, so if a repair brings it back on time with little buffer, `_buffer_loss` reads this gain as a loss and can fire. How often is not counted.
- **Consequence:** every policy of a load95 comparison needs the same triggers, the rules included; the load95 rows of `main2-rule-*` and the test rows of EDD ((235)) do not match the new ones. The ablation arm `no-triggers` leaves this trigger out as well.
- **Open:** names and settings of the new configurations, after the CP-SAT fix. Closed: committed in 80a3ed3, configurations `main3-*` ((282)).

## 2026-12-20 (237) — Tardiness trigger for the rerun; overview of what the new runs address — b035ccf (`math/24`); markers in the commit of (299)
- **Decided** (user 2026-12-20): since the load 95 runs are repeated anyway, the rescheduling policy gets a trigger that fires when the repair raises the tardiness of an order ("wenn die tardiness eines Auftrags sich durch einen repair erhöht hat. Also wenn zum Beispiel von 0 auf 1 Tag. Und nur bei der Veränderung"). `math/` marks and documents which limits and bugs the new runs address.
- **Found** (count over the `main2-*` load 95 histories, `ga`, `ga-phantoms`, `cpsat-ga`, 5 seeds; sum of tardy days over the orders, so a lower bound): 139 cases in which a repair raised the tardy days above the last complete plan without a rescheduling at that time, 29 / 34 / 32 in daily and 13 / 16 / 15 in peak, i.e. 2 to 5 % of the reschedulings. Another trigger followed in 125 cases, an arrival in 14; median wait 22 to 80 min, longest 1415 min. The next plan had fewer tardy days in 11 cases. Expected effect: small.
- **Done:** [24](24_rerun-changes.md) with R1–R8, markers in [05](05_rescheduling-frozen-part.md) §3, [12](12_cp-sat.md) §7c and [14](14_genetic-algorithm.md) §3b, row in the README. No code in this entry; the trigger is implemented by the session "Ablation study: rescheduling policy".
- **Open:** the trigger with tests and its formula in math/05 §3; SPT and EDD at load 95 need runs with the same triggers; status column of 24 after commit and runs; section 5.1 of the thesis describes the triggers.

## 2026-12-20 (236) — EDD as second rule baseline; the GA keeps the repaired plan — 80a3ed3; `math/` in the commit of (299)
- **Decided** (user 2026-12-20: "Ja, beides umsetzen"): EDD + ECT as a second rule baseline; the GA keeps the plan it was given if it finds nothing better ("Auf jeden Fall").
- **Done (EDD):** `PolicyConfig.rule` (`"edd"`; unset: SPT), for planner and start `"rule"`, rejected where no rule plans, left out of the digest when unset (main2-rule-daily-load95 daba405247b4, main2-daily-load95 f80b2a2cceda, main2-ga30-daily-load95 6de1f3324545 unchanged). `scripts/make_main_experiments.py` writes `main2-edd-<scenario>-<disturbance>.json` (five files, policy `edd`). [07](07_order-arrivals.md) §5.
- **Done (GA):** `repaired_plan` and the comparison in `ga_planner` (`planners/ga.py`), only after a disturbance, also with phantoms; `kept` in the planner report. [14](14_genetic-algorithm.md) §3b.
- **Found:** short rolling run (daily-load95, seed 102, 2 + 3 days, 2 s per call, laptop): the repaired plan was feasible in all 34 calls (14 with phantoms), the check took under 0.1 s; kept in 0 of 20 (`ga`) and 3 of 14 (`ga-phantoms`) calls.
- **Consequence:** GA calls after a disturbance change, so the load95 rows of `ga`, `ga-phantoms`, `cpsat-ga`, `cpsat-phantoms-ga` and all `main2-ga30-*` rows belong to the old code. Arrival calls, and with them the undisturbed rows, are unchanged.
- **Open:** new configuration names for the rerun (the hash does not cover the code, (235)); the CP-SAT fix; the 10 waiting runs of job 253853. Closed: `main3-*` ((282)), CP-SAT fix (261), runs cancelled (233).

## 2026-12-20 (235) — CP-SAT drops a feasible plan when its first level times out; main2 load95 affected — `results/edd-check/` in the commit of (299)
- **Trigger:** preparation of the ablation of the rescheduling policy (user 2026-12-19); the user asked why CP-SAT finds no plan despite the warm start.
- **Found (histories of `main2-*`, cluster, 5 seeds each):** CP-SAT calls without a solution, planned by SPT + ECT instead (status FALLBACK):

  | Policy | daily-load95, after a disturbance | daily-load95, arrival | peak-load95, after a disturbance | peak-load95, arrival |
  |---|---|---|---|---|
  | `cpsat` | 244 of 686 | 21 of 93 | 276 of 707 | 36 of 95 |
  | `cpsat-phantoms` | 294 of 689 | 33 of 93 | 274 of 685 | 35 of 95 |
  | `cpsat-ga` | GA | 6 of 93 | GA | 12 of 95 |
  | `cpsat-phantoms-ga` | GA | 3 of 93 | GA | 14 of 95 |

  The three undisturbed configurations have no fallback.
- **Cause (code):** `_solve_levels` (`planners/cpsat.py`) completes the hint to a full feasible plan (`hint_completion` OPTIMAL in 243 of the 244 calls of `cpsat`, daily), then gives level 1 an even share of the budget (6 s of 30, 12 s of 60). If level 1 returns UNKNOWN the call ends: the completed plan is dropped, the rest of the budget is not used, and `cpsat_planner` takes the rule plan. The levels below keep the previous solution (`_keep_previous_level`), only the first does not. Reproduced on the laptop with static instances of 380 to 1144 operations: UNKNOWN in 6 of 6 calls. Why CP-SAT does not take over the complete hint in that time is not verified.
- **Consequence:** the load95 rows of the four policies with CP-SAT calls (40 runs) partly measure the rule, so they must not be read as the performance of CP-SAT. The `rule` and GA policies and the undisturbed rows are not affected.
- **Found (rule baseline):** static instances of `main2-daily-load95`, seeds 101-105, no disturbances, every order known, tardy days: SPT + ECT 88, 60, 73, 62, 81; EDD + ECT 18, 5, 2, 7, 19. The GA seeds its population with every rule plan, EDD included (`ga.rule_plans`).
- **Found (EDD in the rolling run):** `main2-rule-daily-load95` with EDD instead of SPT for the start plan and the planner (patched from outside, `results/edd-check/edd_run.py`), seeds 101-105, home PC, code of 999477e: measured tardy days 174, 144, 167, 138, 149 (mean 154), overtime 358 min. SPT on the same machine: mean 217, 392 min. From the cluster: `ga` 139 and 4223 min, `cpsat-ga` 146 and 4138 min, `cpsat` 244 and 1036 min. The rule has no time limit and gives equal rows on every machine tested (229), so it can be set beside the cluster rows. `ga` has fewer tardy days than EDD in 4 of 5 seeds.
- **Found (review of the pipeline, agent, scratch scripts, not in the repository):** realized durations equal across the policies, `tardy_days`, `measured_tardy_days` and `overtime` recomputed equal in 95 of 95 rows, no violation in 95 realized schedules (daily-load95, peak-load95, daily-undisturbed). Problems: (a) at an arrival no repair runs, so CP-SAT's hint can contradict the snapshot: 134 of 752 arrival calls at load95 have an INFEASIBLE completion; (b) `solve_ga` compares only with the re-encoded current plan, whose overtime and delays are lost: the result was worse than the repaired plan in 14 of 114 sampled calls after a disturbance, effect on the final metrics not measured; (c) the configuration hash does not cover the code, so a rerun needs new configuration names; (d) `overtime` covers the whole run, the tardy days only the measured orders; (e) fallbacks, infeasible hints and calls without phantoms are not in the rows.
- **Decided** (user 2026-12-20): document this; fix CP-SAT in a session of its own; rerun the affected configurations on the cluster with the fix, results may follow after the draft of 2026-12-22 and change chapter 7; before that, review the whole pipeline again, since errors keep turning up. Whether the ablation uses the GA or CP-SAT depends on the fix. Ablation days: 7 measured and 7 run-out (proposed by the user); overtime is a tertiary metric.
- **Recommended by the user** (2026-12-20): EDD + ECT as a second rule baseline, possibly also as warm start.
- **Done:** no code changed. First pass of the review over the main2 rows: planner status, hint completion, levels, GA time limits, start plans.
- **Open:** the fix; the review; the cluster rerun; the EDD option in `experiment.py`; chapter 7 has to name the fallbacks until the new rows are in, and chapter 5 describes the planner's fallback.

## 2026-12-19 (234) — [thesis] 5.1 shortened, 5.2 (baselines) as bullet points — seipl27 `a2a325e`, `72a2daa`
- **Decided** (user 2026-12-19): the overtime tolerance of 15 minutes may add up over several repairs. 5.1 is cut as proposed ("Cut and start 5.2").
- **Done:** `seipl27/Text/kapitel5.tex`: 5.1 shortened (trigger sources in two sentences, two limits left, start plan named as the first anchor); the six conditions of the frozen horizon in a new appendix (`app:frozen-horizon`, decision S5); the other limits moved to `Chapter5-8-backlog.md`; 5.2 drafted as bullet points.
- **Qualifiers removed (rule 10):** none; moved limits keep their wording in the backlog.
- **Found:** no reason is recorded for SPT + ECT as the rule baseline. SPT ignores due dates, while the objective ranks tardiness first. The GA policies of `main2-*` also start from a CP-SAT plan.
- **Open:** rule baseline (justify SPT or add EDD); `planners/cpsat.py` uncommitted (fallback for every instance), so 5.2 cites it without a pin.

## 2026-12-19 (233) — main2-ga30-*: the GA with 30 s after a disturbance, on the cluster — b9b7f42
- **Decided** (user 2026-12-19, via the session "Timo Vision Experimente"): "Dokumentieren und die 20 Läufe für meinen PC vorbereiten". The finding behind it is documented by that session. Then, after the comparison PC against cluster below (user 2026-12-19, same session): "Ja, auf dem Cluster einreichen"; no runs of these configurations on the PC.
- **Done:** `scripts/make_main_experiments.py` (`ga30_config`) writes `experiments/main2-ga30-daily-load95.json` (hash 6de1f3324545) and `main2-ga30-peak-load95.json` (9872b41581e2): policies `ga` and `ga-phantoms` with `triggered: "ga"`, so that the 30 s of `trigger_time_limit` hold for them, seeds 101–105, everything else as in `main2-*`; the `main2-*` files are unchanged. 20 runs, none started.
- **Code version:** 11c8523, in a worktree of its own. The 20 `ga` rows of main2 ran on ee2dac6; 11c8523 adds only the in-process run of `--processes 1` (4aa2ee8, else the GA's workers are ignored) and the removal fix of (220) (without it a run can stop with an error). Both configurations load there with the same hash.
- **Found:** `triggered: "ga"` also sets `target=0`, which has no effect: in all 4,574 recorded GA calls after a disturbance (main2 load95, four policies with the GA) the value is at least 7034, since the last level of (O11), total completion, is positive. The objective, the patience and the seed of the call are the same. 1,462 of the 2,224 calls after a disturbance of `ga` and `ga-phantoms` reached the 60 s.
- **Found (PC against cluster):** in `main2-peak-undisturbed` a GA call stopped at 60 s evaluates 2,815 plans on the PC (median) and about 6,000 on the cluster. At 30 s the PC's GA therefore searches about half as much as the cluster's: the new rows are not comparable with the cluster's `cpsat*` rows at equal wall clock.
- **Review** (Sonnet, before the submission): clean, no blockers. Two nodes hold no more node hours than one (about 14 in total); the 20 runs are exactly the decided ones, none twice; no extra permissions, no effect on job 251310. Remark: a task starts before the reservation (Sun 2026-12-20 06:00 to Tue 06:00) only if its node is free by about 22:15.
- **Submitted:** job 253853 (2026-12-19 20:01), worktree `~/simulation/.worktrees/main2-ga30` on 11c8523, configurations from b9b7f42: `sbatch --array=0-1 --time=9:00:00 --time-min=7:45:00 scripts/slurm-array.sh main2-ga30-daily-load95 main2-ga30-peak-load95`. Lanes estimated from the main2 rows at 6.7 to 7.2 h.
- **Cancelled** (user 2026-12-20, via the session "Timo Vision Experimente"; question: "Sollen die 10 wartenden GA-Läufe mit dem alten Code gestrichen werden, ja oder noch nicht?", answer: "Ja, streichen"): the pending task 253853_1 (10 runs), `scancel --state=PENDING 253853_1` on 2026-12-20 15:53, before it started. Reason: it would run the GA without the kept repaired plan (236) and without the tardiness trigger ((237), (238)). Review (Sonnet, before the command): clean; task 1 was the only one left of the job, and the filter would have spared it had it started. Afterwards `squeue` is empty.
- **Kept:** the 10 rows of task 0 (completed in 6:49 h), on the cluster and in `results-abaki/main2-ga30/` (git-ignored), checksums equal: daily-load95 `ga` 101, 102, 105 and `ga-phantoms` 101, 104, 105; peak-load95 `ga` 103, 104 and `ga-phantoms` 102, 103. They are the old GA and an incomplete set, so not for the thesis.
- **Open:** load 95 is rerun under new names after the CP-SAT fix (235) and the user's OK; the thesis is written with the main2 rows until then.

## 2026-12-19 (232) — `ga` and `ga-phantoms` get 60 s after a disturbance, the other policies 30 s — `math/14` in the commit of (299)

- **Trigger** (user): is the unequal time noted in (231) true? Yes.
- **Found (code):** `experiment.run_one` routes calls after a disturbance to a planner with `trigger_time_limit` (30 s) only if the policy sets `triggered`. In `main-*` and `main2-*` `cpsat`, `cpsat-ga` and their phantom variants set it, `ga` and `ga-phantoms` do not, so every one of their calls has `time_limit` = 60 s. This contradicts the user's decision of equal time per call (2026-12-02). The patience of 20 generations applies to the GA calls of `cpsat-ga` too. The undisturbed configurations have no disturbances and are not affected.
- **Found (`main2-*` at load 95, 5 seeds, rows on the cluster; mean over all reschedulings, arrivals included):**

  | Policy | s per call, daily / peak | calls ended by a time limit, daily / peak | measured tardy days, daily / peak | overtime min, daily / peak |
  |---|---|---|---|---|
  | `cpsat` | 23.4 / 22.3 | 733 of 778 / 767 of 802 | 244.0 / 314.2 | 1036 / 1248 |
  | `cpsat-ga` | 29.7 / 30.3 | 499 of 684 / 536 of 691 | 145.8 / 206.0 | 4138 / 3751 |
  | `ga` | 44.6 / 46.5 | 388 of 666 / 417 of 675 | 138.6 / 187.2 | 4223 / 3052 |
  | `cpsat-phantoms` | 21.8 / 22.6 | 751 of 782 / 749 of 780 | 237.8 / 292.2 | 935 / 1141 |
  | `cpsat-phantoms-ga` | 33.1 / 32.3 | 544 of 659 / 579 of 691 | 160.0 / 199.2 | 3733 / 3752 |
  | `ga-phantoms` | 50.5 / 52.2 | 435 of 637 / 458 of 622 | 140.4 / 181.4 | 3933 / 3406 |

- **Consequence:** GA against CP-SAT after a disturbance is compared at equal time by `cpsat` against `cpsat-ga` (and the phantom pair). The lead of `ga` over `cpsat-ga` may come from the extra time alone and must not be read as a planner effect.
- **Decided** (user 2026-12-19): "Dokumentieren und die 20 Läufe für meinen PC vorbereiten": `ga` and `ga-phantoms` with `triggered: "ga"`, daily-load95 and peak-load95, seeds 101-105, under new configuration names; prepared by the session "Experimente Slurm", started by the user.
- **Done:** math/14 §3b and change log corrected (it said 30 s for both). No code changed.
- **Revised** (user 2026-12-19: "Ja, auf dem Cluster einreichen. Dann werden wir für die These vorerst nur mit den Ergebnissen der altern Konfiguration schreiben und wenn die neuen dann reinkommen, die Kapitel anpassen"): the 20 runs go to the cluster, not to the PC, because the PC evaluates about half as many plans or fewer in the same time (measured by the session "Experimente Slurm", (233)). The thesis is written with the `main2-*` results for now and adapted when the new rows arrive.
- **Open:** the 20 runs (`main2-ga30-*`, (233)). Until they are in, chapter 5 has to state the unequal time of the `ga` and `ga-phantoms` rows at load 95 (`seipl27/kapitel5-claims.md` lists it); afterwards replace these rows and check every statement that uses them.

---

## 2026-12-19 (231) — [thesis] Claim list of 5.1 (rescheduling policy) approved — seipl27 `a937fbf` (claim list), `72a2daa`; `math/` in the commit of (299)
- **Decided** (user 2026-12-19: "Yes, approved"): `seipl27/kapitel5-claims.md`, section 5.1. The policy is called event-driven and the periodic trigger is left out, since no `main-*` or `main2-*` policy uses it. No own claim on the anchor. The early-finish condition stays in the code and is named as a limit. One sentence in 5.1 that budget and planner may depend on the cause. An ablation of the policy is planned in the simulation repo.
- **Order of work** (user): 5.1 first as bullet points, reviewed by agents and by the user, then 5.2, prose afterwards.
- **Found:** Suwa 2007 (`W6LX22FK`, pp. 177-178) sums the delays since the last rescheduling and resets them, so the idea of the anchor is known. Morinaga et al. 2023 (`IDBVMUBU`, pp. 273-274) decide on rescheduling from the schedule repaired by a right shift. `_room_to_gain` (`control/rescheduling.py:281-284@11c8523`) also counts past tardiness and overtime, confirmed by a run. User: finished orders and past overtime should not count, since nothing can be gained there.
- **Done:** `math/05` §1, §3, §7 corrected accordingly; `seipl27/Text/kapitel5.tex` (5.1 as bullet points), macros in `notation.tex`, `main.tex` inputs chapter 5.
- **Reviewed** (two agents, code and sources, argument): applied to the bullet points; changes listed in `kapitel5-claims.md`. Found: the overtime tolerance applies per repair to the plan in force, so it accumulates up to the daily maximum (`planners/repair.py:263-275@11c8523`; a run with tolerance 15 went from 30 to 78 minutes).
- **Open:** whether the accumulating tolerance is intended (user). User's review of the bullet points. After a trigger, `ga` and `ga-phantoms` may use 60 s per call, the CP-SAT and mixed policies 30 s (no `triggered` setting): state or fix before the comparison in chapter 7.

## 2026-12-19 (230) — [thesis] Carrier claim of 4.2.3 narrowed: pallets as precedents — seipl27 `a2a325e`; `math/` and code in the commit of (299)
- **Trigger** (user): is a carrier not common in flexible manufacturing systems? Two Consensus queries (generic terms), user added Xiong et al. 2025 (`X4PX28AP`) to Zotero.
- **Found:** Xiong pp. 7203-7206 (read by Claude 2026-12-19): jobs on one pallet pass all six stages as one batch, completion time per batch, curing station as a parallel batch machine. So "every operation executed once for the whole carrier" is not own. Not there: orders with operations outside the pallet, several carriers per order, given composition. Sim & Lee p. 1260: loading and unloading per pallet, processing per part.
- **Done:** `kapitel4.tex` 4.2.3 carrier claim rewritten (DRAFT, one verify todo); `math/03` §7, `math/references.md`, `Chapter2-backlog.md` row "Ganging, pallets and builds".
- **Qualifiers removed (rule 10):** none; the claim no longer contains "every operation ... is executed once for the whole carrier".
- **Accepted** (user 2026-12-19): the new wording, DRAFT marker removed.
- **Verified** (user 2026-12-19): Sim & Lee p. 1260, Xiong p. 7204; todo replaced by a comment.
- **Follow-up** (user 2026-12-19): 4.2.3 defines the carriers of order k by kind directly before the derivation rule; the sentence that the kind may be omitted if an order has carriers of one kind only is removed (detail of the instance format, stays in `math/03`).
- **Follow-up** (user 2026-12-19): paragraph "Derived synchronization" of 4.2.3 shortened and retitled "Coupling through carriers" (DRAFT): effect first, "coupled precedence graph" in the thesis for the "compiled graph" of `math/`, two examples of ex_b dropped. Cycles cut to two sentences; the own argument why the case instances have none, its conditions and the search record moved to `Chapter5-8-backlog.md` (ch. 6). Removed with it: "By our own argument", "in our instances of the case"; both stand in the backlog row. Accepted by the user 2026-12-19, DRAFT markers removed. The part of 4.2.3 before this paragraph is accepted as well.
- **Follow-up** (user 2026-12-19): the remark that rework and the second milling have no setup in the main experiments is out of date since (198) (`main2-*`: setup 3, removal 2) and removed from 4.2.3 with its todo; then (user: "It should have setups and removals for all the machine steps/runs") the example instance `s3-carriers.json` got a setup of 30 min for the second milling, illustrative like the first. Makespan 390 (was 360). `diagrams/running_example_sections.py` draws, among the plans with this makespan, one with the smallest sum of end times (`COMPACT`), since the makespan alone left an arbitrary gap; it asserts setup and removal for every run. `running-example-s3-carriers.pdf` and `-s6-dynamics.pdf` regenerated, t in s6 moved from 150 to 125 min (no operation boundary); the other figures are unchanged. Test adapted, 5 passed.
- **Accepted and verified** (user 2026-12-19): 4.2.3 "Runs" (C6, C7, blocking, Eguchi); Dauzère-Pérès p. 420 and Eguchi PDF pp. 1-2 verified for this passage.
- **Follow-up** (user 2026-12-19): comparison paragraph after C8 cut from ten sentences to three (DRAFT). The own claim on the exact form of C8 is dropped, since the p-batch models for the FJSP (Ham & Cakici 2016, Mason et al. 2005) are unread and C8 is no contribution; the rules count as known. Removed with it: "We have not read these models". Moved: fixed batch time (Potts p. 246) and the model references stay in the chapter 2 backlog, the oven as the only p-batch step goes to the chapter 6 backlog.
- **Accepted and verified** (user 2026-12-19): all of 4.2.3; Potts p. 244 and Dauzère-Pérès p. 418 verified. One sentence on the capacity of a p-batch step added (limited space of the oven, no number).
- **Open:** any gap statement in chapters 1 and 3 must not claim a persistent batch across operations as new.

## 2026-12-18 (229) — Rule policy with its own start plan (`start: "rule"`); cause of the run-to-run differences confirmed — bcfc77e
- **Decided** (user 2026-12-18: "Ja, einbauen"): the rule baseline builds its start plan itself (SPT + ECT) instead of CP-SAT.
- **Done:** `PolicyConfig.start` `"rule"` (`experiment.py`, `dispatch_plan` on the orders known at 0; rejected with `hindsight`); `scripts/make_main_experiments.py` also writes `main2-rule-<scenario>-<disturbance>.json` (five files, the rule alone). Files of their own, because the configuration hash covers the whole file: the `main2-*` files and their finished rows stay valid. Tests: `test_rule_start_never_calls_cpsat_and_repeats`, one rejected setting. [07](07_order-arrivals.md) step 5. Suite: 2168 passed, 1 skipped.
- **Found:** `main2-rule-daily-load95` and `main2-rule-peak-load95`, seed 101, each run twice on the laptop: every column equal except the times, and the realized schedules byte-identical (`results/rule-start-check/`; total tardiness 859773 and 952219). With the CP-SAT start plan (8 threads) the same policy differed between runs (220), so that start plan is the source of the differences. Also: the CP-SAT start plan of `rule` used another objective than the other policies' (no `buffer_first`), so they did not share a start plan either. Across machines (2026-12-19, user: "mache einen test mit der rule auf dem pc"): the same two runs, each twice on the home PC (`results/rule-start-check-pc/`, CachyOS Linux), equal the laptop's (Windows) in every column except the times and in the realized schedules.
- **PC results fetched** (user 2026-12-19): `results/main2-pc/` copied to the laptop: `main2-constant-undisturbed` 25/25 rows on ee2dac6, `main2-peak-undisturbed` 25/25 on 4aa2ee8 (`rule` there still with the CP-SAT start plan).
- **`main2-rule-*` runs done** (user 2026-12-19: "Ja, alles"): 25/25 rows on the home PC, commit bcfc77e, in `results/main2-pc/` (copied to the laptop, merged). Every `start_status` is `RULE`; seed 101 of both load95 configurations has the total tardiness of the test runs (859773, 952219). Mean measured tardy days over the five seeds: daily-load95 217, peak-load95 270, daily-undisturbed 23, peak-undisturbed 17 (19 with the CP-SAT start plan), constant-undisturbed 0.
- **Committed** (user 2026-12-19: "Ja, commit + push"): the rows and logs of `results/main2-pc/`, `results/mix-check/`, `results/rule-start-check/`, `results/rule-start-check-pc/` and `results/o12-sweep/` (until now not committed); the plans stay ignored.
- **Open:** use the `main2-rule-*` rows instead of the `rule` rows of `main2-*`. Their times come from the home PC and are not comparable with the cluster's. The thesis must say that the rule baseline has its own start plan.

## 2026-12-18 (228) — main2-peak-undisturbed and main2-constant-undisturbed submitted to the cluster — bcfc77e
- **Decided** (user 2026-12-18, via the session "Timo Vision Experimente"): "peak-undisturbed und constant-undisturbed sollen auch noch auf dem Cluster laufen". Commit 11c8523 (Claude): it holds the fix of (220) and is what the worktree `.worktrees/main2` is at; the mix with ee2dac6 is accepted (220).
- **Done:** job 251310, 50 runs: `sbatch --array=0 --time=7:30:00 --time-min=6:30:00 scripts/slurm-array.sh main2-peak-undisturbed main2-constant-undisturbed` (one node, two lanes). Estimate 5.8 to 6.1 h of run time, from the measured wall times of `main-*-undisturbed` and `main2-daily-undisturbed`. Second-model review (Sonnet): clean; limit tightened from 9 h / 8 h. Pending at submission: all nodes busy; every node is reserved Sun 2026-12-20 06:00 to Tue 06:00.
- **Found:** job 250117 completed in 5:48 h, so `main2-daily-load95` and `main2-peak-load95` have 35/35 rows each, `cpsat-ga-104` included.
- **Open:** runs of the two configurations on the user's PC stay a separate table (one machine type per table). When 251310 is done: merge, copy the main2 results to `results-abaki/` (so far only on the cluster), tag 11c8523 (e.g. `exp-main2-v2`).
- **Finished** (2026-12-19): job 251310 completed in 5:51 h, 50/50 rows on 11c8523 (abakus21). All five `main2-*` configurations are complete on the cluster (145 rows: 35 + 35 + 25 + 25 + 25) and copied to `results-abaki/main2/` (435 files, checksums equal, merged; not tracked by Git). In the two load95 configurations 6 of the 70 rows ran on 11c8523, the others on ee2dac6.

## 2026-12-18 (227) — [thesis] Own claims of 4.2.3 and 4.2.4 narrowed after Eguchi et al. 2017 — seipl27 `a937fbf`; `math/` in the commit of (299)
- **Trigger:** request of the prior-art session, findings in (226) and `seipl27/prior-art-brkga-keys.md` §8. The wording is not yet approved by the user.
- **Found** (Zotero `AG5JHRHS`, PDF pp. 1-4 read by Claude 2026-12-18): all three points hold. Each operation has its own operator (Eq. (18), PDF p. 3) and no constraint ties setup and removal to one operator; this is our reading of the program, their text does not say it. Their objective also ranks tardiness above overtime (PDF p. 2).
- **Done:** `kapitel4.tex` 4.2.3: Eguchi cited for the removal that waits on the machine, own = exact form of C6 and C7, contrast = runs with several carriers; 4.2.4: Eguchi cited for the attended removal and the overtime measure; "attended suffix" and "different workers" removed from the not-found sentence, `eq:overtime` removed from the own claim; three verify todos, search records. `math/03` §7, `math/04` §7, `math/references.md` updated.
- **Qualifiers removed (rule 10):** none; own claims narrowed as listed.
- **Follow-up** (user 2026-12-19): both Komaki passages (4.2.2) checked on the online-first PDF, todo replaced by a comment; the issue PDF is not available, issue pages 2927 and 2929 stay inferred (issue range and PDF both 30 pages). 4.2.2 accepted, DRAFT markers removed.
- **Open:** user's read of the new sentences and the three verify todos; whether Eguchi is cited in 4.2.7 for tardiness above overtime (todo on the justification there); `math/14` §7 (overtime key), from (226).

## 2026-12-18 (226) — [thesis] Prior-art check of the BRKGA keys: overtime papers read — seipl27 `a937fbf`
- **Decided** (session that started the check; user added the papers to Zotero): read Yoda et al. 2014 (`5RY86BCX`), Eguchi et al. 2017 (`AG5JHRHS`) and Shi & Xiong 2024 (`FQ7W9RYI`) before 5.3 describes the overtime key.
- **Found:** the overtime key is **adapted**, no longer "not found" (219). Yoda p. 3, Eq. (3): real gene in [0, 1] × maximum overtime as an upper limit, per machine and shift. Eguchi PDF p. 2, Eq. (3): the same per operator and shift. Not found in the sources searched: only the index by operation. Shi & Xiong (pp. 5–6) have no overtime gene, the decoder moves operations out of overtime. Eguchi has no operator gene either (PDF pp. 2–3), a precedent for our missing worker key.
- **Found (chapter 4):** Eguchi (PDF pp. 1–2) models automatic operations with attended setup and removal, a removal that may wait while the job blocks the machine, and overtime per operator and shift. This contradicts part of the "We found no source" sentence in `sec:model-workers` (attended suffix, different workers) and touches the own claims on `eq:overtime`, `eq:c6` and `eq:c7`.
- **Done:** `seipl27/prior-art-brkga-keys.md`: overtime row, verdict, worker row, new §8. No code, `.tex` or `.bib` file changed.
- **Open:** the user decides on the sentence for 5.3 and on the chapter 4 claims; `math/04` and `math/14` §7 ("own: the overtime key") need the same correction.

## 2026-12-18 (225) — [thesis] Chapter 4 read by the user: intro, 4.1, 4.2.1 — seipl27 `a937fbf`; `math/` in the commit of (299)
- **Decided** (user): chapter intro and 4.1.1 to 4.1.3 accepted; 4.2.1 without forward references to setups and waiting times.
- **Done:** `kapitel4.tex`: DRAFT markers of the intro and 4.1 removed; intro "states" instead of "derives" the requirements; 4.2.1: "The base problem has no setup or removal times." replaces the list with transport times, time lags and machine availability and the sentence with crefs to 4.2.3 and 4.2.4; 4.1.3: assumption "Transport between machines is not modeled."; 4.2.1: todo for the cref to the chapter 2 section on the three-field notation.
- **Follow-up** (user): 4.2.1 complexity paragraph shortened to the special-case argument; dropped: "by a reduction from 3-PARTITION" and the pseudo-polynomial sentence (both still in `math/01`). 4.2.7 still refers to the unit-time instances of 4.2.1.
- **Verified** (user, 2026-12-18): Brucker 2007 p. 105 (star legend) and Table 6.8, p. 240; verify todo in 4.2.1 replaced by a comment, [uncertain] in `math/01` removed. 4.2.1 accepted, DRAFT markers removed. Opening of 4.2 accepted, DRAFT markers removed; Pinedo pp. 4 and 13 verified (user).
- **Qualifiers removed (rule 10):** none. Moved: no transport times (now 4.1.3). Dropped as repeats: machine availability (4.1.3), waiting time as part of the duration (4.2.4, "the rest of its duration then passes without any resource").
- **Open:** rest of 4.2 in the user's read.

## 2026-12-18 (224) — [thesis] Section 4.3 dropped — seipl27 `a937fbf`
- **Decided** (user): C4-11 in `seipl27/decisions.md`: no application example in chapter 4, since 4.1 describes the process chain and the running example illustrates the model in 4.2. The Fidentis instance as model data goes to chapter 6.
- **Done:** `kapitel4.tex`: section stub, its sentence in the chapter intro and `\FloatBarrier` removed, calendar todo points to chapter 6; `main.tex`: `placeins` removed; new chapter 6 row in `Chapter5-8-backlog.md`; outline and `Timeplan.md` updated. No qualifiers removed.
- **Open:** clearance of the company numbers for chapter 6.

## 2026-12-18 (223) — [thesis] 4.1.2 accepted: R8 with overtime, other industries removed — seipl27 `a937fbf`
- **Decided** (user): `seipl27/decisions.md` C4-10.
- **Done:** `kapitel4.tex`: R8 "including tardiness and overtime"; 4.2.6 no longer refers to the plan stability of R8 (subsection opening, frozen horizon); sentence and todo on the company's plan to enter other industries removed from 4.1.2; DRAFT markers of 4.1.2 removed.
- **Qualifiers removed (rule 10):** none.
- **Follow-up** (user): plan stability moved to R7 ("keep started operations fixed and limit changes to the rest of the plan"); frozen horizon (4.2.6) and promise tardiness (4.2.7) refer to R7.
- **Follow-up** (user, C4-12): pre-production is not mentioned as out of scope; todo in 4.1.3 removed. 4.1.3 accepted, DRAFT markers removed.

## 2026-12-18 (222) — [thesis] 4.1: SRS not mentioned; 4.1.1 accepted — seipl27 `a937fbf`
- **Decided** (user): 4.1.1 accepted; the requirements specification (SRS draft) is not mentioned in the thesis (`seipl27/decisions.md` C4-9).
- **Done:** `kapitel4.tex`: five DRAFT markers of 4.1.1 removed; 4.1.2 opening no longer names the origin of the requirements, decision todo removed; 4.1.3 clause "although the requirements specification asks to plan them with an estimated print duration" removed; pre-production todo without "SRS". Provenance comments to `../srs/` kept. Follow-up (user): the meta intro sentence of 4.1.2 replaced by "The author collected the requirements with advice from the company." Build exit 0, lint 0 errors.
- **Qualifiers removed (rule 10):** "It stayed a draft" (4.1.2) and the requirements-specification clause (4.1.3), both with the SRS mention.
- **Open:** `seipl27/CLAUDE.md` thesis structure still says "SRS requirements" for chapter 4, and the outline file names the SRS (user files).

## 2026-12-18 (221) — [thesis] Chapter 4 second review round applied; stop rule — seipl27 `a937fbf`
- **Decided** (user): from round 2 (`rev8-ch4-round2.md`) apply R2-1, R2-2, R2-5, R2-6 and record the R2-4 search; drop the 10 nits and R2-7. Stop rule in `seipl27/CLAUDE.md`: after the second round only must-findings and one-minute fixes, no third review round, then build, lint and the user's read.
- **Done:** `kapitel4.tex` 4.2.7 "by a given bound on the maximum lateness" (R2-1); 4.2.5 example "slot" replaced by the batch interval (R2-2); 4.2.4 Allahverdi and Kasapidis sentences split into source sentence and comparison (R2-5, R2-6); 4.2.6 second `% search:` line (R2-4). Build exit 0, lint 0 errors.
- **Found:** the library-wide Zotero search for the C14/C15 terms gives 5 to at least 39 items per term; hits not read, so the claim stays bounded to Liang and Shiau.
- **Qualifiers removed (rule 10):** none.
- **Open:** Kasapidis p.~2323 content of constraint (2) (verify todo); R2-7 (existing class "re-entrant hybrid flow shop" not named in the text); user's whole-chapter read and tag.

## 2026-12-17 (220) — Frozen horizon: pending removals fixed at their forced time (job 249420 failure) — 11c8523
- **Found:** job 249420 (main2-*, ee2dac6) ended both tasks by TIMEOUT (24 h limit) with 89/145 rows; run 28, `main2-daily-load95` `cpsat-ga-104`, failed at an arrival (t about 13154) with `PlanNotExecutable`: `[C7] ('P7C1', 'oven') is frozen as oven1 [13154,13205) ('C', None), planned oven1 [13154,13265) ('C', 'A')` and `[C3]` blast starting before the oven's end. The tuples are the workers (prefix by C, removal pending), not loads. Cause: the stability rule (`"stable": true`, math/05 §6) builds the horizon snapshot with the current plan's operations and planned breaks as if taken; at an arrival the current plan is not repaired, so they may block every qualified worker at the pending removal's forced time. The inner planner's `forced_removals` then timed the removal 60 minutes later (after a 12:00 break) than the checker's `forced_ends` on the real snapshot, while blast, fixed from the current plan, kept its start. Not a p-batch question: any running operation with a pending removal. Reproduced on the nesting test instance (schöne Welt) with the rule and with CP-SAT.
- **Decided** (user 2026-12-17: "Ja, suche den Fehler"): find and fix before resubmitting.
- **Done:** `control/stability.py` `with_removals`: before the horizon, every pending removal of a running operation is fixed at its forced time (C7^o, `planners/repair.py` `forced_removals` on the real snapshot) with the current plan's worker if free then, else the first free one; the fit test and the break fit then count it as started. Test `test_a_pending_removal_keeps_its_forced_time_under_the_horizon` (rule and CP-SAT, two delays; fails without the fix with the same C7 pattern). math/05 §6 and change log.
- **Resubmitted** (user 2026-12-17: "Ja, Review + Submit"): the 6 open runs of job 249420 (`main2-daily-load95` `cpsat-ga-104`; `main2-peak-load95` `cpsat-ga-105`, `cpsat-phantoms-ga-102`..`105`) as job 250117 on 11c8523 (worktree `.worktrees/main2`), `sbatch --array=0 --time=10:00:00 --time-min=09:00:00 scripts/slurm-array.sh main2-daily-load95 main2-peak-load95`: one node (abakus22), lane 0 four runs, lane 1 two. Second-model review (Sonnet): clean on resources and permissions; added `mkdir -p slurm-logs`; methodological note: both tables now mix rows of ee2dac6 and 11c8523 (scripts/README.md, same commit everywhere), and the fix acts in every `"stable": true` policy.
- **Found (mix check, user 2026-12-17: "Ja, vergleichen"; rows in `results/mix-check/`):** `rule` seeds 101–103 of both load95 configurations, rerun locally on 11c8523 and as control on ee2dac6: on the same commit ee2dac6 cluster and laptop differ in 22–23 columns (e.g. daily `rule-101` total tardiness 706173 vs 863981), and two laptop runs with the same `PYTHONHASHSEED=0` differ too (785932 vs 895811; `results/mix-check/hashseed/`). So the `rule` policy is not reproducible run to run, and the commit mix cannot be separated from that noise. Likely cause (not proven by a run): its start plan is CP-SAT (`ExperimentConfig.start = "cpsat"`, `experiment.py` `solve(at(0), ..., config.workers=8, deterministic_time=300)`), and 8 workers without `interleave_search` are not deterministic (protocol (218)); every later replan of the rule starts from that plan. User 2026-12-18: the commit mix is no problem, since the policies are not reproducible anyway.
- **Open:** state in the thesis that every policy, `rule` included, varies run to run through the CP-SAT start plan; the cause is confirmed in (229). Tag the commit after job 250117 (e.g. `exp-main2-v2`). The rows already done ran without the fix; the fix changes plans only where a pending removal met the horizon. `main2-peak-undisturbed` and `main2-constant-undisturbed` run on the PC (`results/main2-pc`). math/05 §6 is in chapter 4 of the thesis (frozen horizon).

## 2026-12-17 (219b) — [thesis] Prior-art check of the BRKGA keys, follow-up with the new Zotero papers — seipl27 `a937fbf`
- **Decided** (session that started the check, user added the papers to Zotero): read Londe et al., Rocholl & Mönch, Uzunoglu et al. and Gonçalves & Resende 2011 in full text and update `seipl27/prior-art-brkga-keys.md`.
- **Done:** `prior-art-brkga-keys.md`: code references pinned to `4aa2ee8` (`ga.py`, `dispatching.py` unchanged there), status wording "read by Claude <date>", rows for BRKGA loop, join, overtime and worker updated, new §7 (Londe metadata, readings, changed verdicts, search log). No code, `math/`, `.tex` or `.bib` file changed.
- **Found:** the three Londe items (`YVPKRL9W`, `NQ5Z8JC9`, `AYQ8JB6P`) are one article, EJOR 321(1) 2025, 1–22, DOI 10.1016/j.ejor.2024.03.030, online 26 March 2024; cite `londeBiasedRandomkeyGenetic2025` (`YVPKRL9W`, journal PDF); the other two hold the arXiv preprint, and two bib keys differ only in letter case. Londe §3.1 (pp. 4–5) names no overtime key, no batch-membership key and no worker key; it lists batching and worker BRKGAs without their encodings. Rocholl & Mönch 2025 (`PETFSQGM`, p. 46) and Uzunoglu et al. 2025 (`BEHJCI32`, pp. 7, 10) encode s-batch membership explicitly (batch as gene; batch index per job), not as a decline key. Gonçalves & Resende 2011 (`3EXHB64W`, p. 490, p. 495 step 2) draw the second parent from the non-elite, as `ga.py:248@4aa2ee8`. Verdicts: overtime and join keys still not found in the sources searched; worker still no key; BRKGA loop now fully covered by the tutorial.
- **Open:** `math/14` §3 can replace its [uncertain] with Gonçalves & Resende 2011, p. 490; delete the two arXiv Londe duplicates in Zotero (user); unread leads: Shi et al. 2022–2024, Yoda et al. 2014 (overtime), Bolsi et al. 2022, Damm et al. 2016 (workers, from Londe p. 4).

## 2026-12-17 (219) — [thesis] Step-8 review of chapter 4: findings applied — seipl27 `a937fbf`; `math/` in the commit of (299)
- **Decided** (user): decisions C4-1 to C4-8 in `seipl27/decisions.md` (C4-1 = D4 with "extended by a split after a join"; Komaki issue pages; shift-repair rule to 5.1; tardiness hardness to 4.2.7; hedge once per subsection; R9 short; "iff" in the two definitions; placeins and cref type "constraint"). Findings list: `seipl27/review8-ch4-findings.md` (six verifier slices, one cross pass).
- **Done:** all accepted rows applied by one writer; `math/05` §1 and §3 (gap case of the repair: a blocked operation moves only if a blocker now ends after its planned start, `planners/repair.py:121@4aa2ee8`); `math/03` §1 (runs per carrier only for steps with runs = per carrier). Build clean, lint 0 errors; chapter 4 now 19 pages because `\FloatBarrier` keeps the overview table before 4.3 (the prose grew by less than a page).
- **Found:** `\label[type]` gives "??" in amsmath displays, so `main.tex` patches the amsmath tag hook (`\make@df@tag@@@`) to give every `\tag` label the cref type "constraint"; fragile against amsmath updates. "Re-entrant hybrid flow shop" exists as a class (Xu et al. 2025, G5E7A5G9 PDF p.10); only the combination with assembly and the split after a join is own. The docstring in `planners/repair.py` still has the old gap-case wording.
- **Qualifiers removed (rule 10):** five "We found no source in the literature we checked" hedges merged into the "is our own" sentence (4.2.3 C6/C7, 4.2.3 C8, 4.2.6 frozen horizon, 4.2.6 promise, 4.2.7 shortfall); one added at C14/C15; "not in our library, and we have not checked them" reworded to "We have not read these models".
- **Open:** ~~second round on the changed lines (rule 8b)~~ done 2026-12-18, see (221); the `repair.py` docstring; Komaki issue PDF; pins for `stability.py` and `cpsat.py` after commit; frozen claim B9; Li 2027 year; X-8 (where design sits in the route); Gomes 2013 lead.

## 2026-12-17 (218b) — math/ fixes from the own-claim reviews of chapter 4 and the 4.1 todos — code superseded by b89bcf2, test b035ccf; `math/` in the commit of (299)

Decided (user 2026-12-17): work off the new items of `math/todo-thesis-review.md` (sections "From 4.1" and "From the own-claim reviews"); promises stay on every real order, also without a due date (text changes, not code); hardness of tardiness scoped to minutes without a calendar.
Done (four agents on disjoint files, each source re-checked in the Zotero full text where marked):
- Own claims split into precedent + own part: left shift (Yang & Geunes 2008, `E4JW2F97`, pp. 1272–1273; own: the tight rule of `planners/repair.py:110-121`) in `terminology.md` and [05](05_rescheduling-frozen-part.md); C7 (Liang 2023, `PIRJYLQQ`, PDF p. 6) and frozen horizon C7^h (Shiau 2026, `F5VQRD7Z`, pp. 10, 17, preprint; Sridharan 1987 not in the library, [uncertain]); promise (Wu 2020, `R5U9MZI5`, PDF pp. 1, 3); [06](06_due-dates.md) sources (Pinedo p. 14; Klimek pp. 61–62 and Lambrechts p. 445 as loose project-scheduling precedents); [03](03_carriers.md) §7 persistent binding (Lunardi 2021 p. 419, Lee 2020, Sim & Lee 2025 pp. 1251, 1260, Li 2017 p. 159), compilation rule (Dauzère-Pérès p. 418, Sim & Lee p. 1260), C8/C9 (Allahverdi pp. 1005, 1007, 1012; Dauzère-Pérès p. 420; Lan & Berkhout), C10 (Ham & Cakici, Mason, Yugma reported by Dauzère-Pérès pp. 418–419, not in the library); [08](08_serial-batches.md) C15 (Brucker pp. 4, 33–34; Potts & Kovalyov pp. 230, 238; Huertas & Van Hentenryck 2025); [01](01_basic-fjsp.md) tardiness hardness via Brucker p. 48 (PDF p. 59). `references.md`: Sim & Lee 2025, Li et al. 2017, Lan & Berkhout 2025 added.
- $\mathcal{K}^{\mathrm{pr}}$: stated as not a subset of $\mathcal{K}^d$ (05, `notation.md`); no file had defined it so.
- Code: `planners/cpsat.py` `cpsat_planner` falls back to the rule plan (SPT + ECT) on every instance without a solution, not only with calendar and workers (user 2026-12-14, R1); the "keep the current plan" shortcut is gone; new test `tests/test_cpsat_fallback.py` (toy-3x3, no calendar). `control/rescheduling.py:379` (`PlanNotExecutable`) unchanged: now reachable only by a bug. [12](12_cp-sat.md) §6–7 updated.
- [12](12_cp-sat.md): reproducibility with `workers=1` tested (toy-3x3, toy-dag-3x4, seed 7, three calls each, identical plans); then on aborted runs (user): mk10, mk06 stopped with FEASIBLE give identical plans with `deterministic_time` (2, 10) but different plans with a 10 s wall limit (mk10 335 / 332 / 328, mk06 75 / 70 / 70); 8 workers with `deterministic_time` 10 also differ (mk10 218 / 217 / 218; mk06 61, different plans), 8 workers with `interleave_search` and `deterministic_time` 10 are identical (mk10 237, mk06 60), as the OR-Tools troubleshooting guide says; 12 §4 and §7 and the `cpsat_planner` docstring say so. Consequence: the configurations with `workers: 8` and `deterministic_time: 300` are not reproducible run to run (`_new_solver` sets no `interleave_search`); not changed, user decides. Then run time measured locally (2026-12-18, mk10/mk06, `deterministic_time` 10, machine loaded, rough): 1 worker 28 to 38 s wall per deterministic unit; 8 workers without interleave report 31 to 70 units and take 385 to 3882 s; 8 workers with `interleave_search` 12.4 units, 142 to 305 s, Cmax mixed (mk06 60 vs 62, mk10 237 vs 226); in 12 §7. Decided (user 2026-12-18): document only, `interleave_search` stays unset.
- [21](21_instance-generator.md) §4a: the todo's premise (no setup on rework/mill_flipped in Schöne Welt) is outdated since ee2dac6 (setup 3, removal 2, protocol (198)); written as the data stands now.
Found: stale code comment `model/instance.py:220` ("c_s: members per batch", `units` counts parts); constraint numbering differs between thesis (C6–C8, C13) and math/code (C8–C10, C15), no mapping in 03; C8 quantifies over $M_o$ only, the code forces 0 outside.
Open: the todo items for the user and the thesis repo; thesis R1 in 4.1.2 (now holds for every instance).

---

## 2026-12-17 (218) — [thesis] Chapter 4 shortened by removing repeats — seipl27 `a937fbf`
- **Decided** (user): apply the repeat cuts and the non-length fixes of `seipl27/kapitel4-cut-plan.md`; the moves (A1-A4, A7, A9), A11, the 4.2.1 tardiness-hardness paragraph and the R4 explanation wait.
- **Done:** `kapitel4.tex`: repeat cuts A5, A6, A8, A10, A12-A22; fixes: the overview no longer claims a requirements column, 4.2.7 scopes "only real orders" to their tardiness, shortfall and completion times (phantom tardiness is a term of its own), a no-calendar sentence $T_k = \max(C_k - d_k, 0)$ in minutes (`objectives.py:277-282@4aa2ee8`, `_total_tardiness`), per-carrier runs exclude s-batch steps (`model/instance.py:_check_s_batch_steps`, V23), an acceptance clause for $A^{acc}_k$ (`model/instance.py:85-86@4aa2ee8`; `math/07`), the overview column "Main new symbols", "In the example," in the `fig:example-carriers` caption. Chapter 4: 19 to 18 pages (without the application example). Lint 0 errors, build clean.
- **Qualifiers removed:** none.
- **Open:** the moves of the cut plan (need backlog rows; A3 waits for chapter 2.3); A11 and the two items to ask; `\prun` in `notation.tex` is unused.

## 2026-12-17 (217) — [thesis] Consistency setup, terminology "constraint" — seipl27 `a937fbf`; `math/` in the commit of (299)
- **Decided** (user): thesis consistency setup v3 (`seipl27/thesis-consistency-setup-draft.md`, reviewed by four sessions) goes into `seipl27/CLAUDE.md`; `decisions.md` lives in `seipl27`, old D- and P-numbers migrate on touch; definition of "constraint" added to the binding terminology.
- **Done**: `terminology.md` new entry **Constraint**; `seipl27/CLAUDE.md` drafting process, evidence and LaTeX rules updated; `seipl27/decisions.md` created.
- **Found**: a chapter 4 sentence denied that restrictions given as instance data or in an MILP are constraints (Lee 2020, Berti 2021).
- **Open**: none for the definition; the thesis gives no definition of its own (user 2026-12-17: no paper in the library defines a constraint, out of scope). Lint added to `seipl27/.claude/skills/check-build/scripts/lint_thesis.py`; its 52 errors on `kapitel4.tex` (unpinned code anchors, `\cref` lists over `\tag` labels, old line numbers) are pre-existing.

## 2026-12-17 (217b) — [thesis] Chapter 4 made lint-clean under the new check-build rules — seipl27 `a937fbf`
- **Decided** (user, via the side chat that added `lint_thesis.py` and the new `seipl27/CLAUDE.md` rules): fix the pre-existing lint errors of `kapitel4.tex`.
- **Done:** code anchors in comments pinned to `@4aa2ee8` where the file is unchanged since that commit; `planners/cpsat.py` (uncommitted change) referenced by function (`cpsat_planner`, `_add_runs`) with `\todo{verify: pin}` in the comment; `math/12_cp-sat.md` line reference replaced by its section. Tagged `\cref` lists written as `\labelcref` lists ("the constraints (C1) and (C2)"), also in the interface table. Two line numbers in comments replaced by anchors. `% search:` records moved into, or added to, eight own blocks (new ones in the format date | scope | terms | result, taken from the review notes). Provenance comments reworded from "checked by Claude" to "read by Claude <date>", or "date not recorded" where unknown. Lint: 0 errors (2 warnings in the deprecated kapitel2.tex); build clean.
- **Open:** pin `cpsat.py` once committed; no qualifiers were removed in this pass.
- **Follow-up (same day):** the 15 older `% search:` lines converted to the format date | scope | terms | result, with results from the review notes; one duplicate record at C8 removed (19 records remain).

## 2026-12-17 (216) — [thesis] Own-claim pass over chapter 4 — seipl27 `a937fbf`
- **Decided** (user): every "own" claim in chapter 4 is reviewed by a read-only session (scientific-writing skill, `seipl27/CLAUDE.md`); 4.2.2 keeps the shop-model argument (chapter 2 only defines the classes); the preprint Shiau 2026 may be cited, Sridharan et al. 1987 to be added to Zotero; promises go to every real order in the plan, also without a due date (text follows the code, `control/stability.py:142-145`); the 4.2.1 hardness argument is limited to tardiness in minutes without a calendar; every own claim kept gets a `% search:` comment.
- **Found:** nearly every claim had precedents in the library: Brucker p.48 (tardiness reduction), Komaki (assembly flow shop with parallel machines), ganging, pallets and AM builds (carriers), Allahverdi and Dauzère-Pérès p.420 (removal, blocking), p-batch MILP/CP models reported by Dauzère-Pérès pp.418-419, Brucker, Potts and Huertas & Van Hentenryck 2025 (s-batches), Yang & Geunes 2008 (left shift), Liang 2023 (started operations), Shiau 2026 (frozen horizon), Wu 2020 (shipping commitments), Pinedo p.14 (due date as committed shipping date), Klimek and Lambrechts (slack). Overview: `seipl27/review-own-claims-ch4.md`.
- **Done:** `kapitel4.tex` (all subsections except 4.2.4, done in (215)): own claims narrowed to the exact forms, attributions added with `\todo{verify}`, parenthetical own markers removed, 15 `% search:` comments; `Chapter2-backlog.md` rows 18-22, 27-31, a row on due-date promising, moved comparisons and leads. `math/todo-thesis-review.md`: 11 open items from this pass. Build clean.
- **Open:** the user verifies the pages (Brucker p.48, Komaki p.2929 with an inferred offset, Dauzère-Pérès pp.418, 420, Potts, Huertas, Yang, Liang, Shiau, Wu, Pinedo p.14); the `math/` todos; clearance of "the oven is the only p-batch step in our instances"; Huertas name particle in Zotero; the report for 4.2.6 l.727-769 was not saved, the writer redid those checks.

## 2026-12-16 (215) — [thesis] Worker literature: inline attributions instead of a related-work paragraph (4.2.4) — seipl27 `a937fbf`
- **Decided** (user): the literature on the worker model is split. Chapter 4 keeps attributions next to the constraints, chapter 2 gets the positioning in prose without equations. Two read-only reviews (`rev-424-litsplit`, `rerev-424-attrib`, the latter with the scientific-writing skill and `seipl27/CLAUDE.md`) shaped the wording; the user chose to keep Li 2027 at C1' and Lee 2020 at C11.
- **Found** (reviews): comparison verbs are own claims ("corresponds to" only for C9 vs Kasapidis (2); C10 "has the role of" (6), (7); Allahverdi and Dauzère-Pérès p. 417 only "resemble"); Kasapidis states simultaneous occupation as an assumption; "no source for the overtime equation" was too broad (worker overtime as an objective exists, cited second-hand in Usman 2026); the backlog row on Potts p. 246 was stale. Kasapidis p. 2323, Dauzère-Pérès p. 417 and Allahverdi p. 998 were re-read in the full text by the second review.
- **Done:** `kapitel4.tex` 4.2.4: heading and four paragraphs removed; Allahverdi at the prefix, Li at C1', Lee p. 3 at C11, a Kasapidis paragraph after C11, Dauzère-Pérès p. 417 plus an own difference after C12, the hedged own part after the overtime equation with a cref todo to chapter 2 and a verify todo (Dauzère-Pérès, Kasapidis, Allahverdi, Li). `Chapter2-backlog.md` rows 16, 24, 25, 45, 46. Build clean.
- **Open:** the verify todo; the chapter 2 section on dual- and multi-resource scheduling.

## 2026-12-16 (214) — [thesis] Backlog for chapters 5–8 — seipl27 `a937fbf`
- **Decided** (user): the text moved out of chapter 4 on 2026-12-13/14 is tracked in one file, `seipl27/Chapter5-8-backlog.md`, instead of visible "moved from here" todos.
- **Done:** part A lists ten moved items (R1/R10 partly met, rework rounds, qualified sets, DES execution of shares and breaks, rescheduling triggers, nesting, frozen-horizon selection rule, warm-up, policy scope of frozen horizon and promises, explored objectives); part B lists the 18 cref todos of chapter 4 that wait for chapters 3 and 5–8. In chapter 4, three moved todos became cref todos and two were removed; the `% Moved to` comments stay. The DES row was checked against `sim/des.py:23-27`.
- **Open:** line numbers in the backlog drift with chapter 4.

## 2026-12-16 (213b) — [thesis] Prior-art check of the BRKGA keys (basis for 5.2) — seipl27 `a937fbf`
- **Decided** (session that started this pass, D1 of 2026-12-16): check each key of the BRKGA against the literature before 5.2 calls it problem-specific; Zotero first, Consensus for gaps.
- **Done:** `seipl27/prior-art-brkga-keys.md`: the keys from the code (`planners/ga.py`, `dispatching.py`), one table row per key with the closest prior work, page and status, a verdict per key, the search log and a list of papers to add to Zotero. No code, `math/`, `.tex` or `.bib` file changed.
- **Found:** borrowed: random keys and BRKGA loop (Bean 1994 `3QNVQB42` pp. 154, 157; Gonçalves et al. 2011 `BSJHV2T8` pp. 472, 478), priority key (Bean p. 155; Gonçalves et al. 2005 `I7ICA4HK` p. 81), machine key (Lunardi et al. 2021 `XUYALNSU` p. 423, same floor mapping). Adapted: delay key (Gonçalves et al. 2005 pp. 79, 81, 83; the log map and the window with worker, shift and batch waits are own). Not found in the sources searched: per-operation overtime key (nearest: binary per-shift suspension genes, Huang et al. 2024 `LD25WQL3` pp. 10–11 of 30) and s-batch join key (BRKGAs for p-batching in Fowler & Mönch 2022 `H6SPCTKI` pp. 6–8, 14 form batches by decoder or ILP). The GA has no worker key (rule: least load); the DRC papers in Zotero encode the worker (`QJHCEX6V`, `3632E6UE`).
- **Found (for `math/14`):** Gonçalves et al. 2011, p. 472, draw the second parent from the whole old population (Bean 1994, p. 157: both parents), `ga.py:248` from the non-elite only; the [uncertain] in §3 can be resolved as "differs from the checked source". Lunardi et al. 2021: p. 420 (cited in `math/14`) introduces the two arrays, p. 423 defines the mapping; no error.
- **Open:** state the parent draw in `math/14` §3 (or change the code, or cite the Gonçalves & Resende 2011 tutorial after reading it); read Uzunoglu et al. 2024, Rocholl et al. 2024, Yoda et al. 2014 and Shi et al. 2024 in full text before 5.2 calls the join or overtime key own; add the listed papers in Zotero; Consensus results were abstracts only (free plan, no DOIs).

## 2026-12-16 (213) — [thesis] Share set $\mathcal{A}$ binds the share quantifiers (4.2.4) — seipl27 `a937fbf`; `math/` in the commit of (299)
- **Found** (user): thesis C11 ended with a bare $\forall \eta$; C10 had the same gap. Only the prose after the equations said that $\eta$ ranges over $\bigcup_o \mathcal{A}_o$.
- **Done:** new symbol $\mathcal{A} = \bigcup_{o \in \mathcal{O}} \mathcal{A}_o$ (a batch share counts once), defined before the equations; used in C10 ($\eta \neq \eta' \in \mathcal{A}$), C11 and the existence line of C12; the prose sentence after the equations removed. The C12 quantifier sentence is split per line; the third line now binds $\eta \in \mathcal{A}$ (it was free). Macro `\SharesAll` in `seipl27/notation.tex`; row in `math/notation.md`. `math/04` keeps its prose binding (protocol 210). Build clean.

## 2026-12-16 (212) — `experiment run --processes 1` without a Pool, so the GA's workers apply — 4aa2ee8
- **Found** (user's PC, main2-constant-undisturbed ga/ga-phantoms): joblib warned "Loky-backed parallel loops cannot be called in a multiprocessing, setting n_jobs=1", and only one core was busy. Cause: `run` starts every run in a `multiprocessing.Pool` worker, also with `--processes 1`; Pool workers are daemonic, so joblib/loky there drops the GA's `"workers": 8` to 1. The Slurm lanes call `experiment task` without a Pool and are not affected (jobs 245340, 249420).
- **Decided** (user 2026-12-16: "ja"): `run` with `--processes 1` runs the tasks in this process.
- **Done:** `src/simulation/experiment.py` `run`: branch for `processes == 1` (loop over `run_task`, then `merge`); test `test_cli_run_with_one_process_needs_no_pool` (tests/test_experiment.py, `Pool` patched to fail). Suite: 2161 passed, 1 skipped (`test_rl`).
- **Open:** the PC rows of the aborted `run` were serial; the user reran the 10 ga/ga-phantoms runs with `experiment task` (8 workers) into `results/main2-pc/`. `run` with `--processes` > 1 still runs the GA serially in each worker. Not checked: whether earlier local `run` sweeps with GA `workers` > 1 (e.g. O12, (187)) were serial too.

## 2026-12-16 (212b) — [thesis] Own-formulation claim of the worker model narrowed (4.2.4) — seipl27 `a937fbf`; `math/` in the commit of (299)
- **Decided** (user): a read-only session (`chk-424-own`, Zotero plus Consensus with generic terms only) checks "shares, calendar, overtime, C1', C11, C12 are our own formulation"; its result is applied in a shorter form, and the leads outside Zotero go to `seipl27/Chapter2-backlog.md`, not into the thesis text.
- **Found:** every part has precedents. Checked by the main session in the full text: Allahverdi et al. 2008 (`WVMP38QA`, p. 998), setup by a single server, after which the machine runs without it (the prefix share); Li et al. 2027 (`3632E6UE`, PDF p. 3), worker-only operations (C1'). Read only by the review session: Lee et al. 2020 (`AUGM8B83`, PDF p. 3), worker availability times; Berti et al. 2021 (`8F7AYGYK`, PDF p. 7), planned breaks. Not found anywhere: attended suffix, prefix and suffix by different workers, a share carried by a batch, shipping cutoffs, the overtime equation, a break owed only on days with work.
- **Done:** `kapitel4.tex` 4.2.4: four sentences with these sources and the narrowed own part, `\todo{verify}` for Lee and Berti; backlog row 24 and a lead table (Defersha et al. 2022, Zhang 2021, Wu 2021, Li 2024, Thompson 1995 and others); `math/04` §7. Build clean.
- **Verified** (user, same day): Lee 2020 p. 3 and Berti 2021 p. 7 hold. A first rewrite said that neither work states them as constraints; the user corrected this (a restriction in the instance data is a constraint too, and Berti's MILP has worker constraints (6), (9), (12), (13), pp. 5-6). The sentence now says that both fix the breaks in advance, whereas C12 places the break in a window on working days only; Lee's break data are on PDF p. 6.
- **Open:** leads to add to Zotero and read.

## 2026-12-16 (211) — [thesis] Sources for the worker constraints (4.2.4) — seipl27 `d6962a2`; `math/` in the commit of (299)
- **Decided** (user): the sentence "calendar, overtime, C1', C9–C12 are our own formulation" gets the sources found in Zotero.
- **Found** (Zotero full text): Dauzère-Pérès et al. 2024 (`ZSNHKWD6`) define $\alpha = FMRJ$, operations that need several resources such as a machine and an operator, each from a set of possible resources (PDF p. 14 = p. 422), and flexible unavailability periods of machines, a duration within a time window (PDF p. 9 = p. 417). Kasapidis et al. 2023 (`E58NU6WE`, p. 2323) give the MILP: constraint (2) is C9, (6)–(7) are C10, with simultaneous occupation of all resources for the whole operation. Dauzère-Pérès et al. 1998, the origin of FMRJ, is not in the library. `math/04` §7 already cited Kasapidis 2023 and Lunardi et al. 2020 (shift-pattern unavailability); the thesis cites Lunardi nowhere.
- **Done:** `seipl27/Text/kapitel4.tex` 4.2.4: C9/C10 follow FMRJ and Kasapidis (2), (6), (7); the difference (a worker is busy only during a share, a batch share counts once) is named; the break resembles a flexible unavailability period; shares, calendar, overtime, C1', C11, C12 stay own; `\todo{verify}`. `math/04` §7 and change log. Build clean.
- **Open:** the user checks the verify todo; whether to cite Lunardi et al. 2020 for the shift calendar.

## 2026-12-15 (210) — [thesis] Equation review of chapter 4 (C1–C15^h, cutoffs, overtime, promise, objectives) — seipl27 `d6962a2`; `math/` in the commit of (299)
- **Decided** (user): five read-only sessions reviewed every display equation of chapter 4, each given a PDF crop and the LaTeX source. Groups A and B of the findings are applied.
- **Found:** no equation contradicts the code (`cpsat.py`, `check/feasibility.py`, `sim/snapshot.py`, `objectives.py`, `control/stability.py`, `control/phantoms.py`). The findings were definitions that depended on the schedule ($\operatorname{first}$/$\operatorname{last}$), unbound quantifiers (C5, C7, C10–C13, C14), rules stated only in prose (C12 existence, C13 machine rule, the C15 machine line), a false bound (overtime in revised plans), and set definitions ($\FrozenH{t}$, $\mathcal{K}^r$ with a due date, the phantom due date).
- **Done:**
  - Thesis 4.2.1–4.2.7 (list in `seipl27/ai-log.md`). C14 and C15 are now separate equations with the machine line inside C15.
  - The `math/` files 01, 03, 04, 05, 06 and 08 were aligned by a doc-only pass, with a change-log row in each. The code is unchanged.
- **Open:**
  - Group C nits: notation of $\mathcal{K}^r$ (italic r), the range of $\nu$ in the objective, the arrow notation, C6 against $\operatorname{first}$, the Dauzère-Pérès wording "predictive-reactive", the symbol clashes of the example names, and `\modday`.
  - The `\todo{verify}` on the phantom due date.
  - The aligned block in `math/04` C14 is not yet rendered in a previewer.

## 2026-12-15 (209) — [thesis] C8 / math/03 C10: quantifiers, unstated assumptions, step(o) — seipl27 `d6962a2`; `math/` in the commit of (299)
- **Decided** (user): apply the C8 check and rename the step function.
- **Found** (C8 check session): C8 is correct and matches `check/feasibility.py` (C10, grouping by step, machine, start, end) and `planners/cpsat.py` (`_add_p_batch_slots`, one slot interval per batch). It relied on two facts it did not state: one program duration per step and machine, and one carrier per operation (V17).
- **Done:**
  - Thesis C8 is now quantified over operations instead of a free time $t$, which clashed with the rescheduling time. The two facts are stated, and a sentence says that C5 holds between steps.
  - The Potts p.244 sentence says "corresponds to".
  - `notation.tex` `\step` now renders as $\operatorname{step}(o)$.
  - `math/03` C10, `math/notation.md` and `math/08` were changed to match. The code is unchanged.
- **Open:** none.

## 2026-12-15 (208) — [thesis] Run-duration estimator: company assumption, not validated — seipl27 `d6962a2`; `math/` in the commit of (299)
- **Decided** (user): no data validation. The print estimate is an assumption from Fidentis that the thesis uses as given.
- **Done:**
  - Thesis 4.2.3: the todo "validation with case data" is replaced by two sentences (company assumption, the same rule the company uses to plan print durations, not compared with measured durations).
  - `math/03` (assumptions and change log) is aligned.
  - 4.2.3: "need not be" now reads "can contain cycles".
- **Open:** whether chapter 8 lists the unvalidated estimator as a limitation.

## 2026-12-15 (207) — [thesis] Carriers figure (4.2.3): mill runs by load, readable setups, removals and worker tasks — seipl27 `d6962a2`; code and instances in the commit of (299)
- **Decided** (user): the carriers figure must show that K1 mills longer (more primary parts), where a removal ends and a setup starts, and what the worker does.
- **Done:** `diagrams/running_example_sections.py`:
  - s3 primary parts carry `times` of 15 min per milling side, and both mill steps use the estimator `fixed 0, share 1`. K1 (8 parts) therefore mills 120 min and K2 (4 parts) 60, asserted in `draw_s3`.
  - The print main operation is shortened from 480 to 180 min. With 480 the print decided the makespan, so every split of the mill runs tied and CP-SAT put all of them on one mill. The makespan is now 360, decided by the K1 chain, and the mills split K1/K2.
  - `Gantt`: setup and removal hatched in opposite directions (`HATCH`), a 0.2 mm gap between adjacent boxes, a hatch key below the axis, two-line labels for short worker boxes ("sep.", "saw"), and "side 1/2" labels for short mill boxes.
  - s6 now cuts the s3 plan at t = 150, asserted to fall during the printing.
  - The tests pass (5) and ruff is clean. s4 has the new hatches too.
  - Thesis caption of `fig:example-carriers` rewritten.
- **Open:** none for this figure.

## 2026-12-15 (206) — [thesis] 4.2.1: instance graph of the base example — seipl27 `d6962a2`; code and instances in the commit of (299)
- **Decided** (user): 4.2.1 shows the possible choices of its scope as a small graph, in addition to the Gantt chart.
- **Done:** `diagrams/running_example_sections.py` `draw_s1_instance` draws `Bilder/running-example-s1-instance.pdf` from `s1_base()`, reusing `canvas`, `node` and `link` from `running_example.py`. It shows one chain per order, and each box gives the eligible mills with their times; the precedence is asserted from the instance. In the thesis, `fig:example-base` now has panel (a) instance and panel (b) plan. The s1 values are unchanged (makespan 240), the tests pass and ruff is clean.

## 2026-12-15 (205) — [thesis] Chapter 4: fixes after the re-review — seipl27 `d6962a2`
- **Decided** (user): apply groups A and B of the re-review. Three review sessions and an own pass were run over 4.1.1–4.2.6 after (200)–(204).
- **Done** (thesis only, no code):
  - R9 sentence: one clause instead of two.
  - The tardiness carry-over in 4.2.1 is now limited to the case without a work calendar, as in `math/01`.
  - R4 now reads "first to last operation".
  - "A run may lack its setup or its removal" (`keys_of` drops each independently).
  - The carriers figure is cited for the print run and the blank runs only, since plate runs are not drawn.
  - The run-estimate bounds apply to "the linear part" (`fixed + share*sum` is clamped), and the per-run constant is "zero for printing in our instances".
  - The s6 caption states that the reused 4.2.3 plan has no calendar and an unattended print setup and removal.
  - 4.2.2: "among the shop models compared here".
  - 4.2.1: "one first side, here that of A".
  - `Running-example-claims-v2.md` S2/S3 now match the instance (re-approved by the user, 2026-12-15).
- **Done later** (user: group C): thesis nits listed in `seipl27/ai-log.md`. `diagrams/running_example_sections.py`: `Gantt.shade(only=...)`; the s4 off-shift band now covers the worker row only, because machines run at any time, and a "next day" marker sits at midnight.
- **Open:** Brucker Table 6.8 legend; clearance of "grinding of build-plate sets"; optional nits (rework repetitions, distinct symbols for $p_R$, $p_\pi$).

## 2026-12-15 (204) — [thesis] Chapter 4 nits after the review; math/01 complexity, math/04 (C14) — seipl27 `d6962a2`; `math/` in the commit of (299)
- **Decided** (user): apply group 5 of the review.
- **Done:**
  - Thesis wording and quantifier fixes in 4.1.1–4.2.6 (list in `seipl27/ai-log.md`).
  - Notation: C6 ranges over $m \in M_o$; C8 over $o \neq o'$; $\mathcal{B}_k^{\tau(o)}$ is defined at $\tau(o)$ instead of using $\tau$ as a value.
  - `math/01` complexity now rests on Lenstra & Rinnooy Kan (1979) and Brucker (2007), as the thesis does (Garey kept as the earlier source).
  - `math/04` (C14) "exists iff owed" is now "if".
- **Verified in code:**
  - `planners/repair.py` docstring: the shift repair keeps machine, workers and the order per machine and per worker.
  - Forced removals lie inside the shift window with overtime (`planners/repair.py` ~l.359).
  - Promises use `setdefault` per planner call (`control/stability.py` ~l.145).
- **Not done** (optional per the review): distinct symbols for $p_R$ and $p_\pi$; a remark on equal mill durations of K1 and K2; comment notes on blocking (Dauzère-Pérès p.420) and ganging (Lunardi 2021 p.419); "join at finishing" (l.283) not checked; R4 wording.

## 2026-12-15 (203) — [thesis] Chapter 4: flow of the running example and the subsections — seipl27 `d6962a2`
- **Decided** (user): apply group 4 of the review.
- **Done** (thesis only, no code):
  - Every example paragraph and its figure now follows the definitions it uses.
  - The A/B/C intro moved to the opening of 4.2.
  - The 4.2.3 run paragraph is reordered: definition, zero-length remark, example and figure, then oven runs.
  - The rework paragraph in 4.2.2 now comes before the class comparison and its transition.
  - Repeated statements on rework rounds (R9 explanation, 4.2.2) and on equipment (4.1.1) now point to 4.1.3.
  - Added the crefs for calendar and cutoffs in 4.2.1, a transition at the end of 4.2.4 and one at the end of 4.2.5.
  - The s-batch example says that by C13 both members occupy the whole slot.
  - The s6 caption says that the operations of a started run stay on its machine.
- **Open:** review group 5 (nits). The R4 wording ("setup to removal") is unchanged.

## 2026-12-15 (202) — [thesis] Chapter 4: citation fixes after the review — seipl27 `d6962a2`
- **Decided** (user): apply group 3 of the review of the example passages.
- **Done:** Pages checked in the Zotero full text in this pass, with PDF page mapped to printed page:
  - Dauzère-Pérès ZSNHKWD6: the sequential route is on p.421, so the cite is now pp. 410, 421.
  - Maulidya LX3T53FG: the dedicated machine is on PDF p.4 = printed p.3 and the abstract on printed p.1, so the cite is now pp. 1, 3.
  - Brucker EQ3R97Y2: the s-batch setup is on PDF p.45 = printed p.34, so the cite is now pp. 4, 33-34.
  - Pinedo 5Y6PACF8: p.15 is the flexible flow shop, and the combined "re-entrant assembly flow shop" is now marked as own. The new cite for the job/order sentence is p.4 (orders translated into jobs) and p.13 (a job with several operations), with a verify todo.
  - Own-marks: the same worker in an s-batch ("In our model"), the cost-benefit judgment on maintenance orders, and the frozen-horizon aim (tied to R8).
- **Open:** review groups 4-5 (flow, nits).

## 2026-12-15 (201) — [thesis] 4.2.3 and math/03: runs per carrier operation, run-duration bounds — seipl27 `d6962a2`; `math/` in the commit of (299)
- **Decided** (user): apply group 2 of the review of the example passages.
- **Done:**
  - Thesis 4.2.3:
    - $\Runs$ holds one run per carrier and carrier operation of a per-carrier step, and the rework example gives one run per round.
    - $\ex_b(o)$ uses "the run that executes $o$ for $b$".
    - Carrier durations depend on the load only for steps with an estimate.
    - Carrier and run operations "may serve" several orders.
    - The run-duration bounds apply to the estimate. A duration reported by nesting is taken as given, and the per-run constant (`estimator.base`) is added after the clamp.
  - `math/03` (§1 Runs, notation table $\operatorname{ex}_b$, "Runs per carrier" with $R_{b,o}$, change log) and `math/notation.md` ($R_{b,o}$) were reworded to match `operation_graph` and `estimate_run_duration`. The code is unchanged.
- **Found:**
  - `estimate_run_duration` (`model/instance.py`) clamps `fixed + share*sum` to [max, sum] and adds `base` unclamped.
  - `run_duration` returns the nesting duration unclamped.
  - `data/generator/fidentis-schoene-welt.json` sets `base` > 0 for several steps, so the constant matters in the main experiments.
- **Open:** review groups 3-5 (citations, flow, nits); R4 wording (setup to removal).

## 2026-12-15 (200) — [thesis] Running example: fixes after the review of the example passages — seipl27 `d6962a2`; code and instances in the commit of (299)
- **Decided** (user): apply group 1 of the merged review findings (three read-only review sessions over 4.1.1-4.2.6).
- **Done:**
  - `diagrams/running_example_sections.py`: s1 has the same durations for A and B, per side and mill (side 1: M1 120, M2 180; side 2: M1 60, M2 90), both mills eligible everywhere. The old instance contradicted the assumption of one duration per step and machine, and its stated reason for the slower mill was not the only optimum. Makespan 240.
  - s4 uses an illustrative calendar (7:00-16:00, 30 min break, no overtime) instead of the `Calendar` defaults, which are case facts that are not cleared. The figure marks the occupied printer and labels the sawing beside its boxes.
  - Mill rows are labeled $m_1$, $m_2$.
  - Test `test_s1_base_machine_choice` was updated (240, one first side on each mill).
  - Thesis: l.39 typo, route caption, 4.2.1 eligibility and reason sentence, makespan 240, run span "first to last operation" (4.2.3), cause of the night wait (C11, no overtime) and the s4 caption.
- **Found:**
  - A per-carrier run belongs to a carrier operation, not to a step: keys are `(b, o/setup)`, `(b, o)` and `(b, o/removal)` in `model/instance.py` `operation_graph`. A plate therefore has two rework runs (rework1, rework2).
  - `math/03` ("Runs per carrier", $R_{b,s}$) and the thesis (4.2.3, $\Runs$ and $\ex_b$) say "per step". Fixed in (201).
- **Open:** groups 2-5 of the review (4.2.3 model wording, citations, flow, nits); R4 still reads "from the setup to the removal".

## 2026-12-15 (199) — [thesis] Running example v2: route sections with Gantt strips — seipl27 `d6962a2`; code and instances in the commit of (299)

- **Decided** (user, 2026-12-15): the whole route goes to 4.1.1; each 4.2 subsection zooms on a route section planned with only the components introduced so far (`seipl27/Running-example-claims-v2.md`, approved). Two mills as in the main experiments; the case has three workers (`arrivals.base.workers`), the top-level `"workers": 8` are solver threads. The main experiments run on a configuration in which rework and the second milling of a blank have no setup (user's misconfiguration); a corrected configuration with setups is run as well, and the thesis keeps a todo to update the remark.
- **Done:** `diagrams/running_example_sections.py` builds five section instances (`data/instances/running-example-sections/`: s1-base, s3-carriers, s4-workers, s5-sbatch), plans each with CP-SAT for the makespan (optimal), closes ties between a run's setup and main operation by a checked left shift (same makespan), checks every plan with `check_schedule`, and draws Gantt strips `seipl27/Bilder/running-example-s1-base.pdf`, `-s3-carriers`, `-s4-workers`, `-s5-sbatch`, `-s6-dynamics` (the s3 plan at t = 270). `tests/test_running_example_sections.py` pins the machine choice in s1, runs without setup in s3, the removal waiting for the next shift in s4 and the single s-batch in s5. The carriers figure and its code were removed; route and edges figures stay. Thesis: `fig:process-chain` in 4.1.1, section figures in 4.2.1, 4.2.3-4.2.6, remark in 4.2.3 that a run may consist of main operation and removal only (`model/instance.py:633-638`).
- **Found:** the routes `fidentis.json` and `fidentis-schoene-welt.json` have the same steps and edges (only worker prefix lengths differ), so the process-chain figure fits both; the missing setups live in the experiment configuration (`per_carrier`), not in the route. CP-SAT with the makespan leaves a gap between the setup and the printing of a run when that does not change the makespan (s4); the left shift removes it.
- **Open:** results of the corrected configuration (setups for rework and the second milling); caption and text check of the five strips by the user.

## 2026-12-15 (198) — Schöne Welt: rework and flipped milling with attended setup 3 and removal 2; main2-* configurations — ee2dac6

**Decided** (user 2026-12-15, via the session "Timo Vision Experimente"): rework and `mill_flipped` have an attended setup and an attended removal in the Schöne Welt too ("Boah, das sollte aber nicht heißen, dass setup dadurch wegallen darf. Dann soll dafür halt die Regel von min 5 gebrochen werden. rework hat rüsten und removal genauso wie mill_flipped."); split "3 Rüsten + 2 Entnahme", so the 5 minutes of (180) stay and the mill and worker minutes per run and `base_load` 0.78 stay; the 5-minute minimum of [21](21_instance-generator.md) §6 is broken on purpose for these two shares. Main runs: "Neu einreichen, aber die momentan laufenenden nicht beenden"; some runs on the user's PC.

**Done:**
- `data/routes/fidentis-schoene-welt.json`: `rework1`, `rework2`, `mill_flipped` `attended: ["setup", "removal"]` (was `["removal"]`).
- `data/generator/fidentis-schoene-welt.json`: `rework` and `mill_flipped` setup 0 → 3, removal 5 → 2. The Fidentis files (`fidentis.json`) are unchanged (15/10 + 5 since (180)).
- `scripts/make_main_experiments.py`: `PREFIX = "main2"`; `experiments/main2-*.json` (five configurations, seeds 101–105, same policies, (O11), NORM None). They differ from `main-*.json` only in the name and these four values. `main-*.json` stay as job 245340 ran them (tag `exp-main-v1`).
- Test `test_schoene_welt_rework_and_flipped_milling_attended_setup_and_removal` (`tests/test_carrier_generator.py`): the setup and removal operations of `rework1`, `rework2`, `mill_flipped` have one whole worker and the durations 3 and 2.
- [21](21_instance-generator.md) §6 (exception to the minimum) and change log. [03](03_carriers.md) gives no durations of these steps, so it is unchanged.

**Found:**
- The route is referenced by path, so the earlier configurations that read the Schöne-Welt route (`main-*`, `o11-*`, `o12-sweep-*`, `sw-*`) no longer validate in this checkout ([V7]: attended setup of length 0, or attended removal without removal). Their runs stay reproducible from their commits (2275bd3 / tag `exp-main-v1` for `main-*`); the `sw-*` files already failed since 2275bd3.
- `experiment list --missing` and `run` skip only rows of the same host (`experiment.done`); the lanes of `scripts/slurm-array.sh` skip every row with the configuration hash, whatever the host, but read the rows once at lane start.

- Commit ee2dac6, pushed (user 2026-12-15: "Yes, push and submit"). Test suite: 2156 passed, 1 skipped (`test_rl`, torch is the optional extra).
- Second-model review (CLAUDE.md, Sonnet) of ee2dac6, the configurations, `scripts/slurm-array.sh` (unchanged since da64913) and the commands: **CLEAN**; precondition push first; note that PC runs of indices 135-144 duplicate cluster runs and must not be merged into the cluster table (scripts/README.md rule 3). Job 245340 keeps running (user), so both jobs keep abakus21/22 busy longer.
- Cluster: worktree `~/simulation/.worktrees/main2` at ee2dac6 (`.worktrees/main` untouched), `uv sync --frozen`, `slurm-logs/`, `experiment list`: 145 runs; the DRY run of the lanes fails on the login node at the core check (12 CPUs), not tried further; `sbatch scripts/slurm-array.sh main2-*` (five configurations): job **249420**, pending.
- Split (user 2026-12-15: "Cluster all 5, PC extra"): the cluster runs all of `main2-*`; the PC runs `main2-constant-undisturbed` ga and ga-phantoms (indices 135-144, about 2 h from the cluster wall times) into its own `--out results/main2-pc`, a separate table.
- Annotated tag `exp-main2-v1` on ee2dac6, pushed (user 2026-12-16: "Ja, taggen + pushen"), like `exp-main-v1` on 2275bd3 for job 245340.
**Open:** the runs of job 249420 and the PC runs.

---

## 2026-12-14 (197) — [thesis] Running example for chapter 4: instance, figures, test — seipl27 `e4d4859`, `d6962a2`; code and instance in the commit of (299)

- **Decided** (user, 2026-12-14): one running example through 4.2 (claim list `seipl27/Running-example-claims.md`, approved); case-shaped orders (one secondary part, several primary parts each); rework drawn as one round; a second figure for the compiled edges in 4.2.3; 4.3 stays a short Fidentis example.
- **Done:** `diagrams/running_example.py` builds `data/instances/running-example.json` (case route via the generator, three orders A, B, C with two primary parts each; plates P1 = A, B and P2 = C in print run R1; blanks K1 = A, B and K2 = C) and writes `seipl27/Bilder/running-example-route.pdf`, `-carriers.pdf`, `-edges.pdf`. The edges figure asserts the compiled predecessors from `operation_graph` before drawing. `tests/test_running_example.py` pins carriers, run and the edges (R1 removal -> cleaning of P1; quality check of P1 after its milling removal and the primary polishing of A and B).
- **Found:** the edges match claims B7-B9 (`model/instance.py:643-651`, `:673-682`, `:695`). Durations in the instance come from `data/generator/fidentis.json`; the figures show none.
- **Done, revision (user: figures not clear enough):** figures redrawn in mm units: owner shown by fill and line style (plate solid blue, blank dashed orange, order gray), consecutive steps of one owner in one box, carrier spans as brackets, join/split labels, the edge polishing primary -> finishing drawn directly instead of a jump mark; parts in the carrier figure as squares (secondary) and circles (primary) with the order letter; edges figure in two labeled panels.
- **Done, 2026-12-15:** 4.2.1 running-example paragraph and `fig:example-route` in the thesis; figure fonts raised to 7.2 pt because the figure is scaled to the text width (about 154 mm).
- **Done, 2026-12-15:** woven-in style (no heading, user); 4.2.2 refers to the route figure, 4.2.3 has the example sentences for B4-B11 and the figures `fig:example-carriers`, `fig:example-edges`.
- **Done, 2026-12-15:** example sentences in 4.2.4 (B12-B14), 4.2.5 (B15), 4.2.6 (B16, B17); B18 (known end of the removal) left out because the thesis sentence it would illustrate is ambiguous about which operation it means; order D exists only in the text, not in the example instance.
- **Done, 2026-12-15:** example orders now have four primary parts each (user); K1 holds eight, K2 four; carriers figure re-laid out; 4.2.1 maps the base-problem symbols onto the example.
- **Done, 2026-12-15:** 4.2.6 known end clarified from `sim/snapshot.py:83-95`: the old sentence spoke of "the removal of a run", but the code means the attended suffix of a running operation (e.g. the unloading of an oven run); floor $t+1$, suffix not started $t + a^{\mathrm{suf}}_o$, suffix started late its start $+ a^{\mathrm{suf}}_o$.
- **Open:** figure captions must say that rework is drawn as one round and the blank's three milling steps as one node.

## 2026-12-14 (196) — [thesis] Chapter 4 shortened: model class and literature comparisons — seipl27 `e4d4859`, `d6962a2`

- **Decided** (user): chapter 4 is too long for a 50-60 page thesis; shorten 4.2.2 first, then the literature comparisons inside 4.2.
- **Done:** 4.2.2 cut from 651 to 423 words (other-industries reason and its two todos moved to R2 in 4.1.2; Graves critique and the mapping of flow-shop variants moved to the ch. 2 backlog). In 4.2.1, 4.2.3-4.2.7, comparisons with related models removed; each component keeps its "own formulation" sentence and the cited definitions of the terms it uses. Moved items listed with sources in `seipl27/Chapter2-backlog.md` (section "Comparisons moved out of 4.2").
- **Found:** Shiau et al. 2026 and Davenport et al. are no longer cited in ch. 4; the Davenport verify todo moved with it.
- **Done later the same day:** R1/R10 paragraph of 4.1.2 moved to a comment for ch. 5/6 (todo left); run-set sentence of 4.2.3 rewritten to name machine steps only (QM, recheck, saw, separation are per-carrier operations without a machine, not runs; instance.py:656, :700).
- **Done, third step:** simulation and experiment remarks in 4.2 commented out with their destination chapter (`% Moved to ch. N`), one todo per destination.
- **Done, fourth step:** Req column of the model overview table removed, scope reasons (maintenance, scrap) and the tardiness extension shortened. Chapter 4 prose: 9076 to 8121 words outside comments.
- **Open:** the moved text in `% Moved to ch. N` comments has to be placed when chapters 5-8 are written; explanation of the run-set sentence done in a subsession, wording applied.

## 2026-12-14 (195) — [thesis] 4.2.1 complexity proof without zero-length operations; differentiation flow shop checked — seipl27 `e4d4859`, `d6962a2`

- **Decided** (user): use a hardness source without zero-length operations; makespan gets a one-line definition at first use in ch. 4 (ch. 2 may define it later, backlog row).
- **Done:** 4.2.1 complexity paragraph rebuilt on Lenstra & Rinnooy Kan 1979, Sec. 3.6, pp. 134-135 (three-machine unit-time job shop, reduction from 3-PARTITION) and Brucker 2007, Table 6.8, p. 240 (listed as strongly NP-hard); the Garey 1976 zero-length argument removed. Makespan defined, macro `\Cmax` added to `seipl27/notation.tex` (symbol $C_{\max}$ already in `notation.md`, from [01]). Sentence on empirical optimality rephrased. 4.2.2: verify todo on Maulidya 2018 / Xiong 2015 replaced by a sentence (differentiation processes each assembled job as a whole on one dedicated machine; it does not split a job). `seipl27/Chapter2-backlog.md` rows updated.
- **Found:** Xiong et al. 2015, pp. 338-339, and Maulidya et al. 2018, p. 1: the differentiation stage routes each job by product type to a dedicated machine. Lenstra & Rinnooy Kan p. 135 state the 2-machine case with times 1 or 2 only as provable, without proof, so the 3-machine unit-time result is the one cited. Brucker's star legend is on p. 105 (Sec. 4.7); that it covers Table 6.8 is left as a verify todo.
- **Open:** verify todo on the Brucker legend; the experiment that measures CP-SAT optimality on case-size snapshots (ch. 6).

## 2026-12-14 (194) — Scrap of single parts: not built; outlook, reason for 4.1 — no code

- **Decided (user 2026-12-14):** scrap is not built ("Verstehe, dass ist definitiv zu hoch"). First reasons given: the effort, and the data (Fidentis has too few recorded scrap events at the moment for a meaningful rate per operation; dropped below). The point goes to the outlook of the thesis and possibly into the reasoning of 4.1.
- **Scrap in the MES (user's description):** a part scrapped at an operation is replaced by a new part. The old part stays but is not processed further, unless it is still bound to a carrier. The new part starts again at the first operation of its route; due date and order stay. A primary part needs a mill run. A secondary part has to be nested again and should be on the next possible print, placed by a rule that plans it at once rather than as an arrival. Edge cases: (a) a part scrapped while on a carrier travels on to the separating operation; (b) a part scrapped after QM (e.g. at inspection) sends the other parts back to QM.
- **Found (assessment by the session "Timo Vision Experimente", no code):**
  - The model has no single parts. An operation with a part-type scope covers all parts of that type of the order, a carrier operation the parts on the carrier. Scrap of one part is not expressible ([32](32_target-data-model.md), "operations per part", status open).
  - Clean way: route scope per part (one operation per part, grouped again by `maxBatch`). This rebuilds the instance format, compiler, checker, CP-SAT, GA and DES. Too large.
  - Pragmatic way: on a scrap event the DES appends a replacement chain of the same order via `Simulation.grow` (`sim/des.py`). The chain runs the part type's path up to QM, with an edge into the order's QM operation. Planners and checker see only ordinary operations. Estimated 4–6 working days with an assistant, plus new experiment runs. The costliest part is re-entering a secondary part into nesting and the next print run.
  - Edge case (a) is almost free under the pragmatic way, since carrier operations stay unchanged. The approximation: operations after the separation keep the old part count in their durations.
  - Edge case (b) needs reopening started or finished operations. It contradicts the DES, where released operations are never moved again. Left out in any case.
- **Revised (user 2026-12-14):** the data reason does not hold. The scenario is already a future scenario with more workers and machines, so a realistic scrap rate could be assumed there, as for the scenario's other parameters. Fidentis also collects the data already. The data reason is therefore dropped.
- **Thesis:** the reason for 4.1 (scope) is the model granularity and the scope of the thesis. Scrap of one part needs single-part operations, which the model does not have (see above). A cheap way would replace the part with an approximation, at 4–6 days plus new runs, which the thesis schedule does not allow. Rework stays as the fixed two rounds. Outlook (Kap. 8): the pragmatic way above as a sketch, the scrap rate from the data Fidentis already collects, and edge case (b) as an open problem.
- **Open:** wording in the outlook (4.1.3 written 2026-12-14 by session "Section 4", together with the maintenance reason: plate availability from the MES, rising priority, complexity vs. benefit, time frame); the decision todo "scrap and maintenance" of (184) is answered for scrap.

---

## 2026-12-13 (193) — [thesis] Chapter 4 frame; chapter 2 backlog — seipl27 `e4d4859`, `d6962a2`

Decided (user 2026-12-11/13): `seipl27/Text/kapitel2.tex` is deprecated; chapter 2 is rebuilt from what the main chapters need, collected in `seipl27/Chapter2-backlog.md`. Draft the chapter 4 frame from the approved outline.
Done:
- `seipl27/Chapter2-backlog.md`: 18 topics from chapter 4 with the checked sources.
- `seipl27/Text/kapitel4.tex`: chapter introduction; 4.1 and 4.2 intros point to the requirements and to the new subsection "Model Overview" (`sec:model-overview`, table of components, symbols, constraints, replaced base constraints, requirements); every 4.2 subsection names the requirements it addresses; "scheduler" -> "planner"; predictive-reactive stated once (4.1.3), the three strategies moved to the ch. 2 backlog; phantom orders defined once (4.2.6); the trigger rule of repair and complete rescheduling moved out of 4.2.6 (kept as a comment for 5.1).
Found: the complexity paragraph of 4.2.1 was rewritten earlier (2026-12-11, wording only).
Decided later (user 2026-12-13): the selection rule of the frozen horizon moves to the policy in 5.1; 4.2.6 keeps the base plan, the set $\mathcal{O}^{\mathrm{fr}}_t$ as chosen by the policy and (C15^h); the former text stays as a comment.
Open: crefs to chapters 3 and 5; the label `sec:foundations-am-planning` must survive the rebuild of chapter 2.

---
## 2026-12-12 (187) — No break owed on a day before the snapshot (C14): every MES plan rejected — 1e52655

**Found.** From the second working day of a week the planner published nothing. The checker rejected every plan with one violation: "[C14] <worker>: no break on day 2". Day 2 was the Wednesday before. The worker had finished two shares there before the latest break start, so `break_violations` owed a break for that day. A snapshot from the MES has no breaks (the MES records none taken), and no planner may place one before $t$ (C6$^b$). So no plan could pass until the next Monday. Reproduced offline on the live `/planning/problem`: the fast and the thorough profile, both variants, each with only this violation. In the DES the realized breaks are in the snapshot, so the thesis runs never met it.

**Decided** (Claude, the user's diagnosis asked for a fix in the checker). A day before the snapshot's day, $\nu < \operatorname{day}(t)$, is realized history and owes no break, like the snapshot's breaks (C7$^b$). Deliberately narrower than "no break owed once the window is over at $t$". That broader rule would also drop the forced break after the window on the snapshot's own day (C14$^f$), which is the open decision of (186).

**Done.** `src/simulation/check/feasibility.py` `break_violations`: with a snapshot, the owed days start at the snapshot's day. Test `tests/test_rule_snapshot_calendar.py::test_no_break_owed_on_a_day_before_the_snapshot`: Tuesday 09:00, Monday's break not in the snapshot, so nothing is owed for Monday and Tuesday is still owed; without a snapshot both days are owed. [04](04_workers.md) (C7$^b$) and its change log. Also restored a `\tau` in (184), which a tab had replaced since `ed044db` (the control-character test failed on it).

**Open.**
- On the snapshot's day after the window, the MES still gets a forced break at $t$ for a worker who did morning work, even if they already had lunch (no recorded break). This is part of the C14$^f$ question in (186).
- Bridge: report a plan that was not published as an error to the MES. Today only exceptions are reported, so the next step clears the stored message.
- `shift_repair` crash "int + None" right after rejected plans, probably a repair on a plan that does not cover every operation. Not reproduced.
- Thesis: does [04] C14 in the modeling chapter need the sentence on earlier days? Only if the chapter discusses snapshots from a system that records no breaks.

---

## 2026-12-09 (186) — Third merge of origin/main into the MES planner branch (PR #4) — 0b33720, cc6945a

**Decided.** User: open a new draft PR for the branch (PR #2 was merged), then rebuild the planner image from the merged head.

**Done.** Merged origin/main (`ed044db`, (185)) into `claude/planner-image`. Only conflict: `mes_bridge/CHANGELOG.md`, both sides added at the top of *Unreleased*; kept both, newest first. Bridge tests after the merge: 246 passed, 1 skipped.

**Found.** The image did not build from the merged head: (185)'s Dockerfile copies `.python-version`, but the root `.dockerignore` whitelists the build context and left it out (`"/.python-version": not found`). Whitelisted in `cc6945a`; the image builds (Python 3.14.11, `simulation` and `mes_bridge.runner` import). (185)'s "the planner image builds" held only for a build context that had the file. No thesis code or `math/` content changed in this pass.
CP-SAT is INFEASIBLE on the bridge recording `mes_bridge/tests/data/problem_mill_prep.json` (from scratch; the other six recordings solve). A running attended step covers the day's only break slot (12:00) and runs to 20:01, past shift end with no overtime allowed. `planners/cpsat.py` `_calendar` postpones the owed break to 20:01 (C14^f). The next day's night interval `off_{z}_{d}` starts at the end of the frozen work, also 20:01, so the two overlap on the worker's no-overlap: INFEASIBLE, where the checker accepts the SPT rule's plan. A temporary patch (night interval after the postponed break: `prev = max(prev, b + break_length)`) made both variants of the recording solve; reverted, not committed.
User (2026-12-11): the real problem is the rule, not CP-SAT. A worker still busy at 20:01, after the working day, takes no break that day. ([04](04_workers.md) C14^f has no upper bound: a forced break may land after shift end + overtime, and the checker requires it.) And on the MES side, a step "running" from 10:00 to 20:01 is most likely one nobody finished; the MES expects it to end `FLOOR` (15 min) from now on every request. Decided (user): only the MES change for now. MES `feat/planner-status-and-wake` `01356a0`: `GET /planning/running-past-day-end`, a warning in the Planner tab and Team plan for attended steps still worked on after their worker's day plus overtime. The patch above is not wanted: it would make CP-SAT accept the 20:01 break.

**Open.** Whether C14^f should end with the working day (shift end + max overtime; a break owed past it lapses). That would be a model change: [04](04_workers.md), checker, DES, rules, repair, CP-SAT. With it, CP-SAT places no break in this case and the recording solves. Not decided. Until then CP-SAT stays infeasible on snapshots like this one, and the bridge falls back to the SPT rule.

---

## 2026-12-09 (192) — [thesis] Section 4.1 reviewed claim by claim; fixes applied — 25724d9

Decided (user 2026-12-09): the SRS was drafted by the author with advice from the company; whether it is mentioned at all is decided after chapter 4. "Patient-specific" and "every order has both part kinds" are cleared and true. A worker composes blanks during data preparation. The oven run is a machine run (the SRS wording differs). Rework count 2 is cleared for the experiments on the case route; the name of the main-experiment route file is not used in the thesis. Timeplan D1 holds (BRKGA is the contribution).
Done:
- Three Sonnet review subagents (4.1 intro and 4.1.1, 4.1.2, 4.1.3) under the new drafting rules of `seipl27/CLAUDE.md`; key findings checked against the code.
- `seipl27/Text/kapitel4.tex` 4.1: rework outcome vs fixed rounds, s-batch vs p-batch wording, two secondary data preparation steps, attended setup "if any", R1 and R10 stated as partly met (`planners/cpsat.py:835-840`, `experiments/main-*.json` workers 8), R2 restricted to the model's constraint types, R4 without the night clause, R5 without "load", scope: pre-nesting orders not planned, no breakdowns (`sim/scenario.py`), decision todo for scrap and maintenance; assumptions on durations, rework rounds and blanks.
- (172): open point on the removal after `mill_flipped` marked closed in (180). [todo-thesis-review.md](todo-thesis-review.md): section "From 4.1" (3 items).
Found: R1 fallback to the rule plan only with calendar and workers; otherwise the current plan is kept. R10 does not hold for CP-SAT with 8 workers.
Open: GA reproducibility with several workers (verify todo); crefs to chapters 5 and 6; `seipl27/CLAUDE.md` "Contribution" (user).

---

## 2026-12-09 (191) — Removal change (2275bd3) is not the cause of the high tardiness in the (O12) sweep — 54cb77e

- **Decided:** none (check by the session "Timo Vision Experimente", no user decision).
- **Done:** in (190) every CP-SAT run misses all 20 measured orders. The rule reaches 59 measured tardy days on average; in the (O11) short test of (174) it reached 20.7. The two configurations differ only in the removal data of 2275bd3 (setup 5 → removal 5 on `rework`, `mill_flipped`, route `attended`) and in `days.measure` 5 vs 3. Rule rerun on the (O12) sweep configuration with the data from before 2275bd3 (route `results/removal-check/route-old.json`, config `results/removal-check/removal-check-old-data.json`), seeds 1 and 2, local, commit 41d3c06+dirty.
- **Found:** with the old data the rule reaches measured tardy days 62 / 52 (seeds 1 / 2; with the new data 65 / 53), with 19 / 18 of 20 measured orders tardy. The removal change adds at most a few days. The rise comes from the longer measurement: at load 95 the tardiness per measured day grows with the length of the run, so backlog builds up. Not separated further.
- **Decided (user 2026-12-09):** "Nein, wir verfolgen das nicht weiter": the backlog question at load 95 is not checked further.
- **Open:** none. Whether load 95 exceeds the capacity over 10 measured days (main runs 245340) stays unchecked.

---

## 2026-12-09 (190) — (O12) sweep: results of the local runs — 54cb77e

**Decided:** nothing new; configuration as decided in (179) (user via the session "Timo Vision Experimente").

**Done:** the 10 runs of `experiments/o12-sweep-daily-load95.json` (config hash `3743d5d34c15`, seeds 1 and 2,
`--processes 1`, host pauls_notebook) ran locally from 2026-12-08 15:04 to 2026-12-09 13:53. The first start lost
its `uv run` parent when uv was reinstalled; its pool worker went on until the lid was closed during run 6. I
stopped the orphaned worker and restarted; `done()` skipped the 5 finished rows, run 6 (`cpsat-o12-half-2`) ran
again from the start. Rows in `results/o12-sweep/o12-sweep-daily-load95/rows/`, merged into
`results/o12-sweep/o12-sweep-daily-load95.csv`. The rows carry the commits df2d85a, 4278f0b, ed044db and 41d3c06
(the HEAD at each run); none of these changes `src/`, `experiments/` or `data/` against df2d85a (only `mes_bridge/`,
`math/`, the build backend and torch as an optional extra), and the uncommitted `src/` changes at the end differ
only in docstrings.

**Found:** means over the two seeds (overtime in minutes, all orders; tardy days and measured columns as in the CSV):

| policy | θ_O | overtime | total tardiness | tardy days | measured tardy days | measured lead time |
|---|---|---|---|---|---|---|
| rule | – | 232 | 135 905 | 87 | 59.0 | 13 113 |
| cpsat-o11 | – | 912 | 141 331 | 83 | 62.5 | 13 983 |
| cpsat-o12-half | 1/720 | 121 | 169 843 | 100 | 70.5 | 14 870 |
| cpsat-o12-computed | 1/360 | 439 | 164 349 | 93 | 66.0 | 14 332 |
| cpsat-o12-double | 1/180 | 238 | 160 360 | 97 | 65.5 | 13 825 |

- Any θ_O > 0 cuts overtime against (O11) (912 to 121–439 min) and raises total tardiness by 13–20 %.
- Across θ_O there is no monotone trend; the cheapest overtime (1/720) gives the least overtime. The seed spread is
  larger than the differences (cpsat-o12-double: 117 and 77 tardy days), so 2 seeds cannot separate the weights.
- 55–79 of the 59–83 reschedulings per CP-SAT run hit the wall limit, so the planner does not reach the optimum of
  its objective; the realized differences are dominated by that and by the disturbances, not by θ_O.
- The rule keeps the lowest tardiness and has less overtime than (O12) with 1/360.
- CP-SAT misses all 20 measured orders in every run (rule: 18 and 19).

**Open:** none for (O12); the user decided on 2026-12-09 not to rerun it with more seeds.
The θ_O sweep is not separable with 2 seeds. `results/o12-sweep/` is not committed.

---

## 2026-12-09 (189) — math/ fixes from the thesis review of 4.2 (todo-thesis-review) — 54cb77e

Decided (user 2026-12-09): recheck every item of `math/todo-thesis-review.md`, then apply the fixes ("Apply fixes"). Left to the user: the rename of mod(t) (notation.md), the labels C14^b/C15^b (README, thesis appendix), the Zotero item of Davenport et al. (T67B96FW: typed journalArticle, pages missing), the thesis-repo items (Timeplan D2/D5, Outline l.83 and l.126, seipl27/CLAUDE.md "NSGA-II").
Done:
- Recheck: seven read-only agents, one per subsection 4.2.1–4.2.7 (reports in `review/todo-recheck-2026-12-08/`, git-ignored). 63 items: 42 confirmed, 19 confirmed with a better fix, 2 already fixed (removals on rework/mill_flipped, 2275bd3; README labels wait for the decision), none wrong. Orchestrator check overturned one agent claim: Potts & Kovalyov p. 229 does give batch time = longest job (Zotero 26Z9YF55, PDF p. 2), so that citation stays.
- Fixes by five agents on disjoint files: 01 (decision vs optimization, zero-length tasks of Garey p. 118, NP-hardness for the makespan over C1–C5, (O11) argument under conditions [uncertain], C5 = add_no_overlap, C1/C2 only for operations with a machine, what C1–C5 become with carriers), 03 (blanks composed by a worker, durations, R without oven runs, carrier → order rule, C10 formula, acyclicity claim replaced by the K1/L1 counterexample and [V2], oven capacity c_s, sources Potts/Allahverdi/Dauzère-Pérès), 04 (C1' as M_o = ∅, C14 with quantifiers and day(br) = ν, common break only (O4)–(O6), working-day cutoff, two open points: no general share-vs-break check, no `qualified` on attended setup/removal shares), 05 (repair/complete rescheduling split from Ouelhadj & Petrovic p. 419, regeneration Vieira p. 55; started runs not frozen in time; C7 with end, batch id, workers; expected end with removal cases; C7^h base plan; promises from the first complete rescheduling, γ^c; (O11) order first; rework as two fixed rounds), 06 ((O1') wording; (O11): no reason on file for tardiness strictly above overtime), 07 (packages: given runs only), 08 / 13 / 22 / notation (s-batch members O^sb_j, c_s in units, "the same worker", C15 for members without machine, Potts pages, CP-SAT slots narrower than C15), 12, 14 (machine key live with two mills in fidentis-schoene-welt), 21 (two rework rounds confirmed, clearance open), 22 (rework limits), 32 / references (Xu p. 309/310 printed, Davenport venue, Garey decision version), terminology (carrier separation, s-batch worker, Brucker remark dropped, repair sources).
- protocol (184): a tab from a mangled `\tau` (p. 128 quote) restored, so `test_no_control_characters` passes again.
- Code: docstrings `check/feasibility.py` (W_o) and `control/stability.py` (start plan gives no promise); new negative test `test_cross_kind_cycle_rejected` in `tests/test_carrier_kinds.py`.
Found: the CP-SAT s-batch grouping by identical shares has no effect only if all operations of an s-batch step carry the same share; not checked [uncertain] (12, 08 §6).
Open: items listed under "Decided" for the user; thesis sections 4.2.1–4.2.7 already carry these fixes (protocol (184)), compare after the commit.

---

## 2026-12-08 (185) — Build backend uv_build 0.13 — uncommitted

Decided (user 2026-12-08): use uv 0.13.13 everywhere (local, MES planner image) and raise the build-backend pins to match.
Done: `pyproject.toml` `requires = ["uv_build>=0.13.13,<0.14.0"]` (was `>=0.12.6,<0.13.0`); the same in `mes_bridge/pyproject.toml`, uv 0.13.13 in `mes_bridge/Dockerfile` (`mes_bridge/CHANGELOG.md`).
Found: both `uv.lock` unchanged (`uv lock --check`); the wheel builds; the planner image builds with `uv sync --frozen` and imports `simulation` and `mes_bridge.runner`. Tests not run (no code changed).
Open: none.

---

## 2026-12-08 (184) — [thesis] Chapter 4.2 reviewed against papers, math/ and code; fixes applied — uncommitted

Decided (user 2026-12-08): apply the review fixes to 4.2; delete the sentence that the solution method exploits the route template; write the fixed two rework rounds as a limitation; keep the promise code and fix the wording ("first complete rescheduling whose plan contains order k", backlog orders belong to the warm-up); the model is predictive-reactive, not purely reactive; constraint blocks get a citation sentence (standard parts with source, own parts marked own; Consensus only as a candidate finder when Zotero has nothing); collect the math/ fixes as todos for a later math/ session.
Done:
- Seven read-only review sessions (one per subsection 4.2.1–4.2.7), a re-check after the math/ consistency pass (173)–(178), then rewrites spliced into `seipl27/Text/kapitel4.tex`; 4.1 fixed in the main thesis session. 11 macros added to `seipl27/notation.tex` (`\ppart`, `\prun`, `\Qual`, `\pfix`, `\torigin`, `\Members`, `\Eknown`, `\cutoff`, `\OrdersReal`, `\OrdersPh`, `\OrdersPr`). Build clean.
- 4.2.4: the break rules of a revised plan now only point to 4.2.6, which states them.
- Line-by-line read of 4.2 by the main session: fixed a broken todo (tab), removed duplicate todos, corrected the Kasapidis MIP/CP comparison (P4RB4AU8 pp. 4048-4049), the C2 preemption sentence, the break-day wording, "manual" s-batch steps, due dates of real orders and the undefined "stability rule" (all main policies have `stable: true`).
- [todo-thesis-review.md](todo-thesis-review.md): 63 open math/ fixes from the review (indexed in README).
- Subagent check of a third rework round: nothing triggers one; `Simulation.grow` could add it, and on a toy instance rule, CP-SAT and GA plans passed the checker, but a round applies to every carrier of every order on the plate (route per order) and only before the separating operation starts. Not tested with frozen horizon, promises, workers, calendar or the case instance.
Found: promises of the 4 backlog orders come from the first complete rescheduling, not the start plan (`experiment.py:336`, `stability.py:142-145`); no measured order is affected. `terminology.md` attributes repair/regeneration to Vieira 2003, but the repair vs. complete rescheduling split is Ouelhadj & Petrovic 2009 p. 419 (Vieira p. 54 counts regeneration as a repair method).
Open: todo-thesis-review.md; labels C14^b/C15^b (175) and whether C12^f/C15^o get equations; Garey checked by Claude on the page images (p. 128: $\tau(C_j[1]) = 0$; p. 118: zero-length tasks need not be executed on their machine), verify marker left for the user; tick D2 in Timeplan.md; whether 4.2.7 must mention the (O12) variant of (179).

---

## 2026-12-08 (183) — Second merge of origin/main into the MES planner branch (PR #2) — 2d2a321

**Decided.** User: merge main again (main moved after (182)).

**Done.** Main used (172) and (173) for its own entries, so the branch's (172) and (173) are now (181) and (182).
[16](16_rl.md) change log: main's R2b hash and consistency row kept, the branch's 2026-11-27 row placed between them.
No code conflicts.

**Found.** Nothing new.

**Open.** None.

---

## 2026-12-08 (182) — Merge of origin/main into the MES planner branch (PR #2) — e8572cc

**Decided.** User: merge main into `claude/planner-image` instead of a rebase (no force-push; the commit hashes cited
in this protocol, `mes_bridge/PLAN.md` and the PR stay valid).

**Done.** The branch's entry (119) "PyTorch optional; MES planner image" became (172): main has its own (119) (now (181), see (183)).
Outside the thesis (`mes_bridge/CHANGELOG.md`): the bridge's frozen horizon chooses its operations with
`control.stability.frozen_keys` and its breaks as `stable_planner` does, then calls
`sim.snapshot.with_frozen_horizon`; its own rule from the MES end to end (8.5) is gone. `src/simulation` unchanged.

**Found.** Calling `sim.snapshot.with_frozen_horizon` alone, as main's bridge did, froze yesterday's operations and
breaks at their past starts when the plan before a complete rescheduling was not repaired (C6; bridge test
`test_the_next_day_plans_without_the_phantoms_of_yesterday`). `stable_planner` guards both (`frozen_keys`, breaks
from t on), so the thesis planners are not affected. Bridge 242 passed, 1 skipped.

**Open.** None.


---

## 2026-11-27 (181) — PyTorch optional; MES planner image — `9e306d7` (was (119), then (172) on the branch)

**Decided.** User: torch out of the dependencies; the MES gets the planner as a Docker image on ghcr.io. Kept the RL
code: torch became the optional extra `rl` instead of being deleted (RL work is paused, [16](16_rl.md) §5d).

**Done.** `pyproject.toml`: torch from `dependencies` to `[project.optional-dependencies] rl` (CPU index kept);
`tests/test_rl.py` skipped without it; [16](16_rl.md) §5b and change log. Outside the thesis: `mes_bridge/Dockerfile`,
`.dockerignore`, `mes_bridge/PUBLISH.md` (`mes_bridge/CHANGELOG.md`).

**Found.** numpy stays without torch (ortools needs it). The image is 364 MB. 1998 tests pass, `tests/test_rl.py`
skipped (its 13 tests run with the extra); bridge 224.

**Open.** RL work needs `uv sync --extra rl` from now on.

---

## 2026-12-08 (180) — Removal on rework and flipped milling; main runs resubmitted: job 245340 — 2275bd3

Decided (user 2026-12-08): `mill_flipped`, `rework1` and `rework2` have a removal ("Die genannten Tasks hier haben eigentlich einen removal"); routes and generator to be changed, committed and pushed, job 245248 cancelled and resubmitted. Removal 5 minutes "wie mill_carrier"; taken from the setup ("Vom Setup") so the mill and worker minutes per run stay the same and `base_load` 0.78 is kept (user's answer to the calibration question: subtract the 5 minutes).
Done:
- Routes `data/routes/fidentis.json`: `rework1`, `rework2`, `mill_flipped` `attended: ["setup", "removal"]`; `data/routes/fidentis-schoene-welt.json`: `attended: ["removal"]` (setup is 0 there, and [V7] rejects an attended part of length 0).
- Generator `data/generator/fidentis.json`: `rework` setup 20 → 15, removal 5; `mill_flipped` setup 15 → 10, removal 5. `data/generator/fidentis-schoene-welt.json`: `rework` and `mill_flipped` setup 5 → 0, removal 5 (as `mill_carrier` there, not scaled by sf).
- `experiments/main-*.json` regenerated (`scripts/make_main_experiments.py`; they embed the generator base): only these setup/removal values change, so the configuration hashes change and no row of job 245248 would be reused. `experiments/o12-sweep-daily-load95.json` regenerated too.
- [21](21_instance-generator.md) table and change log.
Found: total minutes per run are unchanged, but their position is not: the attended part moves from the start to the end of the run. An overnight rework or flipped milling run now ends with a removal that needs a worker, so the mill stays occupied until the next morning's shift. The effective mill capacity can therefore fall below the calibration of `average_daily_capacity`; `base_load` 0.78 was not re-measured **[not checked]**.
- Commits a333dc1 ((O12), (179)) and 2275bd3 (this change), pushed (user: "commiten und pushen"). Test suite: 2163 passed.
- Second-model review (CLAUDE.md, Sonnet) of the diff a9faffe..2275bd3, the configurations, `scripts/slurm-array.sh` (unchanged) and the commands `scancel 245248`, worktree checkout, `sbatch`: **CLEAN** (only the setup/removal values change in the main configurations; (O12) leaves `buffer_first` and existing digests unchanged; nothing beyond the earlier header). Note: check the worktree is clean before the checkout (it was).
- Cluster: `scancel 245248` (pending, never started, no rows); worktree `~/simulation/.worktrees/main` `git checkout --detach 2275bd3`, `uv sync --frozen`, `experiment list`: 145 runs; `sbatch scripts/slurm-array.sh main-*` (same five configurations): job **245340**, pending (nodes busy with other users' jobs).
Open: the main runs; resubmit after the reservation (Sun 2026-12-13 06:00 – Tue 2026-12-15 06:00) if tasks are cut off. The (O12) sweep (179) runs on the new data.
Later (user 2026-12-12): annotated tag `exp-main-v1` on 2275bd3, pushed, so the thesis can cite the code of the main runs. Resubmissions stay on 2275bd3; a code change with repeated runs gets a new tag. State then: task 0 running on abakus22 since 2026-12-12 05:31 (time limit cut to 1 day by `--time-min`, ends before the reservation), 13 rows; task 1 pending.

---

## 2026-12-08 (179) — (O12) tardiness and overtime in one weighted level, local sweep — a333dc1 (code, math), sweep configuration in the commit of (180)

Decided (user 2026-12-08, relayed by the session "Timo Vision Experimente": "Ich möchte noch einen zusätzlichen Test lokal laufen lassen, der overtime und tardiness in einer gewichteten Summe als Objective optimiert, mit einem kleinem Sweep, wobei auf jeden Fall schon mal ein berechnetes Gewicht verwendet werden soll"): (O11) with real tardiness and overtime merged into one level, $\sum_{k \in \mathcal{K}^r} T_k + \theta_O \sum \mathrm{ot}$; computed weight $1/\theta_O = |W| \cdot \overline{\mathrm{ot}} = 3 \cdot 120 = 360$ (one missed shipping day per day of full overtime of all workers), read from the base calendar; sweep $\theta_O \in \{1/720, 1/360, 1/180\}$ on main-daily-load95, CP-SAT without phantoms, 2 seeds, 5 measured days, plus the rule and CP-SAT with (O11) as references (10 runs), locally, not on Abaki. Own choices (this session): run-out 1 day as the (O11) short test; tuning seeds 1, 2, not the evaluation seeds 101–105 (a weight sweep is tuning); one process (`--processes 1`), CP-SAT threads 8 as the main runs.
Done:
- `objectives.tardiness_overtime_first(theta_o, buffer, is_phantom, promises, phantoms)`; first level `weighted((den, on_orders(TOTAL_TARDINESS, real)), (num, OVERTIME))`, the (O4) scaling. Deviation from the request "reuse `tardiness_and_overtime`": wrapped in `on_orders` it gives 0 for the whole level, overtime included, when no real order has a due date (only phantoms); `weighted` keeps the overtime (test).
- `PolicyConfig.objective = "tardiness_overtime"`, `PolicyConfig.theta_o: Fraction` (required there and only there, $\ge 0$; JSON as `"1/360"`); in every call, the triggered ones too (`short = objective`). `digest()` leaves `theta_o` out when unset: the hashes of main-daily-load95 (4340f0d0eba5), o11-daily-load95 (199a9d6f6522) and sw-daily-load95 (df479a2c53fc) are unchanged, so the rows of job 245248 keep theirs.
- Tests: `test_tardiness_overtime_first_prices_overtime` (two workers, one order needs 105 minutes of overtime per worker, 210 in all, to meet Tuesday's cutoff; by hand: bought at $\theta_O = 1/720$ and $1/360$, not at $1/180$; first-level value $\mathrm{den}\,T + \mathrm{num}\,\mathrm{ot}$), `..._counts_overtime_without_real_due_dates`, `..._rejects_negative_theta`; config negatives (theta without the objective, the objective without theta, theta < 0); level names in `test_flow_objective_in_every_call`.
- [06](06_due-dates.md) (O12) and change log; mentions in [12](12_cp-sat.md) §7, [14](14_genetic-algorithm.md), [33](33_order-release-interface.md). $\theta_O$ reused from [notation](notation.md), no new symbol.
- `scripts/make_o12_sweep_experiments.py` → `experiments/o12-sweep-daily-load95.json`; results to `results/o12-sweep/` (one row file per run as it ends; `experiment merge` writes the CSV).
Found: the requested mini case "overtime bought at 1/180 but not at 1/720" cannot exist: $\theta_O$ is days per minute of overtime, so a larger $\theta_O$ makes overtime dearer; bought at a price means bought at every lower price. The test uses the feasible direction. Consequence for the thesis: under (O12) overtime buys neither buffer nor promise or phantom days (those levels stand below it), only real tardiness up to $\theta_O$.
Open: the runs and their evaluation (tardy days, overtime, shortfall against (O11) and the rule, per $\theta_O$). Commit of the code before the runs (rows otherwise carry `+dirty`).

---

## 2026-12-08 (178) — Main runs submitted: job 245248 (145 runs, commit a9faffe; cancelled in (180)) — 2275bd3

Decided (user 2026-12-08, relayed by the session "Timo Vision Experimente": "Ja, einreichen"; then directly in this session: "Gepusht, go für die Experimente"): submit the 145 main runs after a clean second-model review. The user pushed a9faffe.
Done:
- Second-model review (CLAUDE.md, Sonnet) of commit da64913, the five `experiments/main-*.json`, `scripts/make_main_experiments.py`, `scripts/slurm-array.sh`, `scripts/slurm.md` and the exact commands: **CLEAN**, no blocking finding. It confirmed the decided configuration (seeds 101–105, 10 measured days, peak from measured day 3, 60 s per full call with `call_budget`, 30 s per triggered call, overtime tolerance 15 on every policy, (O11) on every CP-SAT and GA policy, no norm, no kappa, 7 / 5 policies, 145 runs) and no sudo, no network service, nothing outside `~/simulation`. Notes: the 5-day limit is generous but `--time-min=1-00:00:00` lets Slurm end a task before the weekly reservation (Sun 2026-12-13 06:00 – Tue 2026-12-15 06:00); if the estimate is low, resubmit after it (finished rows are skipped); the static lane split may let lanes end apart. Submitted a9faffe, not da64913: between them only `math/` files and `.gitignore` changed (`git diff --stat da64913 a9faffe -- . ':!math'`), no code, script or configuration.
- Login node: `git fetch origin`, worktree `~/simulation/.worktrees/main` at a9faffe (main checkout and the worktrees `norm-crit`, `o11` untouched), `uv sync --frozen`, `experiment list` of the five configurations: 145 runs (indices 0–144). Every command with `export PATH=$HOME/.local/bin:$PATH`.
- `sbatch scripts/slurm-array.sh main-daily-load95 main-daily-undisturbed main-peak-load95 main-peak-undisturbed main-constant-undisturbed` with the script's header (`--array=0-1`, 2 whole nodes of abakus21/22, 2 lanes of 8 physical cores each, `--time=5-00:00:00`, `--time-min=1-00:00:00`): job **245248**. At submission (2026-12-08) pending, all four nodes busy with jobs of other users (12 h limits).
Expected: about 2.5–3 days on 4 lanes **[estimate, extrapolated from the (O11) short test of (174), not measured]**. Rows: `~/simulation/.worktrees/main/experiments/results/main-*/rows/`, one file per run, written as it ends.
Open: check in the evaluation the (O11) caveat of (174): realized cutoff-buffer shortfall at load 95 was higher with (O11) than with the lexicographic objective (1932 vs 851 min, short test, seeds 1–3), planned and bought with fewer tardy days; look at shortfall and tardiness together. Resubmit after the reservation if tasks are cut off. Test suite before the commit: 2150 passed, 1 failed (fixed in (177)).

---

## 2026-12-08 (177) — Notation: $\operatorname{succ}(o)$ registered once — a9faffe

Found: the full test suite after da64913 had one failure, `tests/test_math_notes.py::test_no_symbol_registered_twice`: since f490ffe `math/notation.md` registered $\operatorname{succ}(o)$ twice, in the $\operatorname{pred}$ row and in the RL row with $d_o$, $\mathrm{wr}^0_k$ (which already pointed to the $\operatorname{pred}$ row). The other 2150 tests passed.
Decided (user 2026-12-08): fix the test failure and commit before the main runs are submitted; the user pushes and then gives the go for the submission.
Done: the RL row keeps $d_o$, $\mathrm{wr}^0_k$ in its symbol column and refers to $\operatorname{succ}(o)$ of the $\operatorname{pred}$ row in its text. No symbol and no meaning changed. `tests/test_math_notes.py` passes (51).
Open: submission of the main runs (review of da64913 CLEAN, commands prepared), waiting for the user's push and go.

---

## 2026-12-08 (176) — (O11) buffer first fixed as the objective of the Fidentis experiments — f490ffe (math), da64913 (configurations)

- **Decided (user 2026-12-08):** "lege das auch in der Doku fest, dass das für die Fidentis experimente verwendet
  wird": (O11) buffer first ([06](06_due-dates.md) §4) is the objective of every CP-SAT and GA policy in the Fidentis
  experiments; the rule plans without an objective. Follows the accepted short test of (174).
- **Done:** checked `scripts/make_main_experiments.py` (`OBJECTIVE = {"objective": "buffer_first"}`, line 37) and the
  five generated `experiments/main-*.json`: every non-rule policy carries `"objective": "buffer_first"` (6 of 7 per
  load-95 configuration, 4 of 5 per undisturbed one). Replaced the "objective still open" passages in
  [01](01_basic-fjsp.md) §4 and §6, [12](12_cp-sat.md) §4 and §8, [14](14_genetic-algorithm.md) (status paragraph) and
  added the decision to the (O11) status in [06](06_due-dates.md); change-log rows in all four.
- **Found:** the module docstring of `scripts/make_main_experiments.py` still calls `OBJECTIVE` and `NORM` placeholders
  holding the lexicographic default; stale, owned by the session "Experimente Slurm" (told).
- **Open:** thesis sections on the objective (Kap. 4.2.7) and the experiment design have to name (O11) as the
  objective of the experiments; buffer-shortfall anomaly of (174) (1932 vs 851 min at load 95) to be checked in the
  main-run evaluation.

---

## 2026-12-08 (175) — Consistency review and fix pass of `math/` — f490ffe (A1 note and later decisions: see below)

Decided (user, 2026-12-07/08): review every file of `math/` for stale notes and inconsistencies (formulas, code, cross-references) with one agent per file, read-only first; then fix the mechanical patterns (B) of the review, and leave the decisions (A) to the user.
Done:
- Review 2026-12-07: 24 files (all but `protocol.md`), 57 High / 230 Medium / 207 Low findings. Fact sheets, findings and cross-file lines are in `review/math-2026-12-07/` (`SUMMARY.md`, `findings/`, `facts/`, `crossref.md`; untracked).
- Fix pass 2026-12-08: all 24 files edited by one agent each (brief `review/math-2026-12-07/FIX_BRIEF.md`). Requests between files went through `needs.md`, and the orchestrator applied the leftover ones. Main fixes:
  - Status lines and "planned / not yet / todo" notes brought to the code state (01, 03, 04, 05, 07, 08, 11, 12, 14, 15, 16, 21, 22, 23, 31, 32, README).
  - The removed change budget and acceptance step are no longer described as live (05, 12, 15, 23, notation).
  - Checker range C0–C15, and V22 added to 02 (V3/V6 for carrier steps, `WorkerShare.rest` in V4/V5).
  - Oven factor: p-batch programs are undisturbed (03, 13, 22).
  - 15 dispatching combinations (old tables marked as computed with 12).
  - Schema 0.8; 13 event table with all 8 events.
  - 08 §7a moved to §6a.
  - Broken section references and terminology fixed (JPC, loose "job"/"batch", terminology pointer).
  - Change logs: "uncommitted" replaced by commit hashes found with `git log -S` (not checked row by row in 12), rows sorted by date, one row per file for this pass.
  - Unregistered symbols added to `notation.md`, with a list "Known clashes (open, user decision 2026-12-08)". `references.md` got Brucker 2007, Flores-Gómez 2023, Usman 2026 and Xu 2011, all from Zotero, plus missing keys; Davenport is 2001 (Zotero `T67B96FW`).
  - 06 (O11) status updated to (174).
Found:
- No code bug that changes results.
- Code points to check (not changed):
  - `cpsat.solve` may re-solve with the full horizon after UNKNOWN, beyond `call_budget` **[uncertain]**.
  - `json_loader.write_csv` takes its columns from the first row (`DictWriter` raises on extra keys).
  - Triggered GA calls with (O10)/(O11) use the full objective (`target=0` cannot fire).
  - `PolicyConfig.objective` is ignored without scripted days.
  - Stale docstrings: `stability.py:1`, `snapshot.py:118`, `rescheduling.py:103`, `des.py:132`, `phantoms.py:178`, `release.py:3`, `arrival_generator.py:1`, `experiment.py:1,13,111`, `carrier_generator.py`, `cpsat._horizon`.
- 21: with the corrected 1080 mill minutes per order the "about one order per working day" volume argument holds only for a mill running nearly 24 h (1080/570 ≈ 1.9 working days per order); left open.
Decided (user, 2026-12-08, after the review):
- A3: intended. The load_target experiments test the planners on an overloaded floor with an unknown overload: planners plan with nominal durations, and the robust GA's own scenarios have mean 1 (22 §4, 14 §4a).
- A4: "package" for the orders bound at one nesting time (terminology.md; 07, 21, 23, 33; ids still say batch).
- A5:
  - Renamed: $U^{\mathrm{tgt}}, U^0 \to \mathrm{util}^{\mathrm{tgt}}, \mathrm{util}^0$; buffer $B \to \mathrm{buf}$ (also $\Delta\mathrm{buf}$, $\delta_{\mathrm{buf}}$); predecessor/blocker index $q \to o'$ (03, 05, 06, 11, 13); time-scale factor $f \to \mathrm{sf}$ (21); overtime allowance $L \to \mathrm{ot}^{\mathrm{al}}$ (11); $z_\alpha \to \Phi^{-1}(\alpha^{\mathrm{buf}})$ and $\alpha^{\mathrm{in}} \to \mathrm{pr}^{\mathrm{in}}$ (14); time arguments $t_1, t_2$ in $\operatorname{free}$ (04), $\operatorname{wk}$ (05) and (33); $N_R, N_C, N_M \to N^{\mathrm{rep}}, N^{\mathrm{res}}, N^{\mathrm{mc}}$ (05, 07, 23); $\hat\psi \to \psi^{\mathrm{def}}$ (33).
  - Change budget $\kappa$ (with $\chi$, $N_A$) moved to "Historical symbols" in notation.md.
  - $\operatorname{sc}$ (RL) ignored, since RL is not used in the thesis. $\beta$ kept and marked, since MCTS is probably not used.
- A6: (N4) follows the code: load in telescopes, minute budget converted at $\psi^{\mathrm{def}}/n^{\mathrm{def}}$ minutes per telescope (linear approximation). Telescopes were chosen in step A (protocol (61)). Why step B converts instead of using mill minutes is not recorded.
- "Gegenbetten" stays (case name, not used in the thesis).
Open (user):
- A1 decided (user 2026-12-08, via the session "Timo Vision Experimente"): slack before overtime, as in (O7) and (O11); the overtime-first order of `phantom_objective` and the default branch of `experiment.py` stays in the code but is not used in the Fidentis experiments. Noted in 05 §4 and 33 §4 (d51d10b).
- Decided later the same day (user):
  - The plan is written as its operation set $\mathcal{O}^{\mathrm{pl}}$, with $\mathcal{K}^{\mathrm{pl}}$ (23 (M10), notation).
  - The weekday is indexed by the day $\nu$, period 7 (07, 33, 06, notation); $w$ is free, and $w_j$ stays reserved.
  - The cutoff element: $\Gamma \cap [d_k, C_k)$ without a bound letter, and $\gamma^{\mathrm{c}}$ for a single cutoff (04, 06, notation).
- Predecessor notation (user, decided): $o'$ is a second operation with no fixed role, and precedence is written with the sets $\operatorname{pred}(o)$, $\operatorname{succ}(o)$, as $PJ_i$, $SJ_i$ in Kasapidis et al. 2021 (`P4RB4AU8`, PDF p. 3). Dauzère-Pérès et al. 2024 (`ZSNHKWD6`, PDF p. 2) have $pr(i)$, $fr(i)$ only for linear routes. Applied in notation (rule and row), 05 $\operatorname{bl}$, 06 $\varphi_o$, 11 $\ell_o$, 13 $R_o$. Thesis `kapitel4.tex` L252–259 still uses $q$.
- Remaining clashes listed in notation.md: $L_\nu$, $q$ and $s$ in 14, $R$/$R_o$, $N$/$\mathcal{N}$, $B$ in the MES formula of 21.
- Unverified numbers kept and marked: 08 §6a 420 vs 380, 21 "287 operations".
- Thesis:
  - README now has the rows C14$^b$ = C6$^b$ and C15$^b$ = C7$^b$. The labels are derived from the existing C15$^h$/C15$^o$ pattern, are not yet in `seipl27/Text/anhang-constraints.tex`, and need confirmation.
  - `Text/kapitel4.tex` L252–259 still writes the route-edge predecessor as $q$ (`(q, o) \in \Prec`); align it with $o'$.
  - The `math/Claude outputs/` folder is listed in README; whether to keep it is open.

---

## 2026-12-08 (174) — (O11) short test evaluated: accepted; main configurations use (O11) — da64913

Done: job 244128 (Abaki, 1 node, 2 lanes, commit e372a92, worktree `~/simulation/.worktrees/o11`) ran from 2026-12-08 06:00 for 2 h 39 min; all 23 runs finished, the log has no error, no checker abort. Rows and plan logs fetched to `results-abaki/o11/` (git-ignored). `OBJECTIVE = {"objective": "buffer_first"}` set in `scripts/make_main_experiments.py` (by the rule of (171), decided before any result) and the five `experiments/main-*.json` regenerated: 145 runs, every CP-SAT and GA policy with (O11), the rule without.
Found (means over seeds 1–3, 3 measured days):
- Rule (a), normal load (`o11-constant-undisturbed`): overtime cpsat-o11 0 vs cpsat 0 min, so 0 ≤ 0 + 60: holds. No order late in any policy; mean measured lead time cpsat-o11 4234, cpsat 5805, rule 4972 min.
- Rule (b), load 95 (`o11-daily-load95`): measured_tardy_days cpsat-o11 15.3 vs cpsat 25.0 (rule 20.7): holds. Also tardy orders 9.0 vs 12.0, overtime 1005 vs 1612 min (rule 304), lead time 9424 vs 10667 min. Measured buffer shortfall is higher with (O11): 1932 vs 851 min (rule 1493), although (O11) ranks the buffer above overtime and completion; analysed below on the user's request.
- Runtime: (O11) has six levels and seldom proves a level optimal in time. Normal load: all 8 full calls per run hit the 60 s budget (cpsat: 6 s per call, none limited); start plan FEASIBLE in 2 of 3 seeds. Load 95: wall time per run 2522 s vs 1180 s for cpsat (×2.1); 209 of 229 reschedulings wall-limited (cpsat: 75 of 168). The estimate of (156) (120–140 run-hours for the main runs) was made with the lexicographic objective and is now too low **[estimate, not measured on the main configurations]**.
- GA smoke test (seed 1, all with (O11)): all 5 runs finished with full rows (every non-rule row has the same columns; rule rows lack `wall_limited_reschedulings`, as before). GA calls hit the wall limit in 5 of 62 (ga) and 10 of 54 (ga-phantoms) reschedulings at load 95 and 0 at normal load; the others ended before it, by patience (the plan logs record no stop reason). Load 95: ga 13 tardy days, ga-phantoms 11, cpsat-ga 18; not a comparison (one seed, no tuning).
- Planned vs realized shortfall (user 2026-12-08 "Mach das"; `scripts/o11_planned_shortfall.py`, no rerun: it rebuilds the plans from the plan histories and reproduces `measured_orders`, `measured_buffer_shortfall` and `measured_tardy_days` of all 23 rows exactly; output `results-abaki/o11/experiments/results/planned_shortfall.csv`). Load 95, means over seeds 1–3, sum over the 12 measured orders of a run, in the plan that took the order in / the plan of the last call before its completion / realized: shortfall cpsat 1633 / 385 / 851, cpsat-o11 0 / 2375 / 1932, rule 743 / 1412 / 1493 min; tardy days cpsat 0 / 25 / 25, cpsat-o11 2 / 14 / 15, rule 4 / 21 / 21. So (i) when an order is taken in, (O11) plans it with no shortfall, the lexicographic objective with 1633 min; (ii) the realized shortfall is close to that of the last plan for both, so it is planned, not caused by the execution; (iii) by the last call the plans differ in tardiness first: (O11) keeps 11 more missed cutoffs off, and its orders then end shortly before the cutoff they ship with. Realized shortfall of the orders that ship on time: cpsat 0, cpsat-o11 854 min; all the rest falls on late orders. Both objectives rank tardiness above the buffer, so the shortfall is compared at different tardiness and the higher value is consistent with the ranking. Not tested: whether the (O11) plans are optimal on the buffer level within the 60 s (most calls are wall-limited).
- `math/06_due-dates.md` (O11): the sentence "In the lexicographic version overtime buys any buffer at any price" made unambiguous; it means (O11), not the lexicographic objective (there overtime stands above the buffer). The model is unchanged. Earlier in this pass I reported it to the user as wrong; it was ambiguous, not wrong.
Open: commit, second-model review and submission of the main runs need the user's OK (rule of (171)). `NORM` is still a placeholder (job 239007). New runtime estimate for the main runs before submitting (time limits of the array script).

---

## 2026-12-07 (173) — [thesis] Operation set calligraphic — uncommitted

Decided (user, 2026-12-07): the operation set is $\mathcal{O}$ (as Dauzère-Pérès et al. 2024, p. 410), not $O$; the operation index stays $o$, not $i$, and the reason is recorded in `notation.md` (section "Correspondence to the sources").
Done: $O$ → $\mathcal{O}$ in all component files and `notation.md` (with $\mathcal{O}_k$, $\mathcal{O}_j$, $\mathcal{O}^{\emptyset}$, $\mathcal{O}^{\mathrm{fr}}_t$, $\mathcal{O}^{\mathrm{rm}}_t$, $\mathcal{O}^{\mathrm{pl}}$, $\mathcal{O}^{\mathrm{ph}}_{>\gamma}$, $\lvert\mathcal{O}\rvert$); the [DP] cell of the correspondence table corrected to $\mathcal{O}$. Kept: earlier protocol entries, old renamed symbols ($\bar O$, $O_{w,d}$ in the change log of `04_workers.md`), Kasapidis' $O_u$, weight subscripts ($\theta_O$, $\kappa_O$), objective labels (O1)–(O9). Thesis: macros `\Ops`, `\OpsNoMach`, `\FrozenH` in `notation.tex`; raw `O_k`, `O_j` in `Text/kapitel4.tex` replaced by `\Ops_k`, `\Ops_j`.
Open: code docstrings and comments still write `O`.

---

## 2026-12-07 (172) — [thesis] Chapter 4: user decisions applied — uncommitted

Decisions (user, 2026-12-07):
- Workers alone are not a contribution; they count only as a component of the whole model, together with the work calendar. Thesis 4.2.4 now says so and cites the dual-resource-constrained class (Xu et al. 2011, page to verify).
- QM is a group name; the single operations are "quality check" and "rework". Thesis uses these terms (ch. 2 changed from "quality control").
- Clearance: all case facts in chapter 4 are cleared for publication except the operation name "Gegenbetten".
- `math/` (terminology.md included) is not authoritative: check uncertain claims against sources in a separate session. The p-/s-batch attribution is being checked in session batch-attribution.
- SRS material is in `../srs` (checklist, unfinished); it unblocks thesis section 4.1.
- Constraint numbering: the thesis numbers constraints in reading order (C6 = old C8 ... C15 = old C7, C15$^h$ = C7$^h$); `math/` and the checker keep their labels. Mapping tables: `README.md` (section "Constraint labels in the thesis") and thesis appendix `Text/anhang-constraints.tex`.
- Break window: stated as the case's rule (set by Fidentis); no comparison with the statutory rule (ArbZG), so no legal source needed.
- p-/s-batch labels: attributed to Brucker 2007 and Fowler & Mönch 2022 (session batch-attribution); Potts & Kovalyov keep the concepts only.
- D4 (flow shop vs. FJSP) was already decided 2026-11-30 (Timeplan.md); thesis 4.2.2 aligned with D4, D5, D6.
- Thesis 4.1 drafted from the SRS draft (no further SRS work, user): requirements R1–R10, scope, assumptions. 4.2.2: partial-eligibility reason dropped; experiments use 2 mills with equal eligibility (Schöne Welt).
- Found: route mill_flipped has no attended removal (parts leave the blank in separate, without machine); the SRS says the mill stays blocked until the blank is removed. Open, user. *Closed in (180): removal added to `mill_flipped`, `rework1`, `rework2` (2275bd3).*
Still open: C7^o/C14^f placement, D2.

## 2026-12-03 (171) — (O11) buffer first built; short test prepared, acceptance rule fixed before any result — f49b12f (GA smoke: uncommitted)

- **Decided (user 2026-12-03, "Ja", relayed by the session "Timo Vision Experimente"):**
  - build the lexicographic variant of the proposal of (163) as (O11); the weighted buffer + overtime variant is not
    built;
  - short test before the main runs: (O11) against the lexicographic objective and the rule, seeds 1-3, at normal
    load and at load 95, the same call budget for all;
  - main configurations: seeds 101-105 instead of 1-5 (the tuning of (147)-(163) used 1-5);
  - if (O11) passes, `OBJECTIVE` of `scripts/make_main_experiments.py` becomes it; commit, review and submission of
    the main runs need the user's OK.
- **Acceptance rule (fixed before any run of the short test, proposal of the peer session, taken unchanged):**
  (O11) is taken if both hold, means over seeds 1-3:
  - (a) normal load (`o11-constant-undisturbed`): mean `overtime` (whole run, minutes) of `cpsat-o11` at most that of
    `cpsat` + 60;
  - (b) load 95 (`o11-daily-load95`): mean `measured_tardy_days` of `cpsat-o11` not above that of `cpsat`.
  Otherwise report to the user, with no further exploration. The rule is a reference only.
- **Done:**
  - (O11) in [06](06_due-dates.md): `objectives.buffer_first`, `PolicyConfig.objective = "buffer_first"` in every
    call (start plan, full and triggered, CP-SAT and the GA). No new symbol (all in [notation](notation.md)).
    Tests: hand values on TWO_MONDAY, overtime bought for the buffer, no overtime bought for completion alone (flow
    buys 30 min there), the negative test with `kappa`, and the start, full and triggered planners of `run_one` get
    it (with and without phantoms, triggered CP-SAT and GA). The digests of the 22 earlier configurations and of the
    main configurations are unchanged by the code.
  - `scripts/make_o11_test_experiments.py` writes `experiments/o11-constant-undisturbed.json` and
    `o11-daily-load95.json`: the main settings (60 s per full call with `call_budget`, triggered 30 s, tolerance 15),
    3 measured + 1 run-out day as the sweep, seeds 1-3, policies `rule`, `cpsat`, `cpsat-o11`; 18 runs.
  - `scripts/make_main_experiments.py`: seeds 101-105; 145 runs, DRY listing again every run once.
  - DRY listing of the short test with one array task (`--array=0`): 2 lanes, 9 runs each.
  - **GA smoke test** (user 2026-12-03, relayed by the same session: the GA has not run in a long time; a
    compatibility test, not a comparison): `o11-ga-constant-undisturbed` (`ga`, `ga-phantoms`) and
    `o11-ga-daily-load95` (`ga`, `ga-phantoms`, `cpsat-ga`), all with (O11), seed 1, the main settings. Passes if
    every run finishes, the GA stops at its time limit or patience (`wall_limited` per call in the plan log), and the
    rows have every column. The checker needs no extra step: every plan of a run passes `check_schedule`
    (`control/rescheduling.py`, `sim/des.py`), and a violation aborts the run. The digests of the two comparison
    configurations are unchanged. With it 23 runs, lanes 12/11, about 5 h (the 3 GA runs at load 95 about 1 h each).
  - Second-model review of commit f49b12f and the commands (sonnet): CLEAN. Notes taken: check `git cat-file -t
    967dcf8` on the cluster before fetching the bundle (else bundle from 62abc4d); `df -h ~` before the second
    `.venv`; the weekly reservation (Sun 06:00 - Tue 06:00) may hold the job pending until Tuesday.
  - Submitted 2026-12-07 with the user's OK ("Commit + Slurm"): bundle 62abc4d..e372a92 fetched into
    `~/simulation` as branch `o11-test`, worktree `~/simulation/.worktrees/o11` at e372a92 (main checkout and
    `norm-crit` untouched), `uv sync --frozen`; job **244128**, `sbatch --array=0 --time=08:00:00
    --time-min=08:00:00` (the review's margin note taken: no shortening). Pending at submission: the weekly
    reservation. Run list and digests on the login node equal the laptop's (23 runs). Found: a non-interactive
    `ssh` shell has no `~/.local/bin` on PATH, so `uv` is missing there and, since `sbatch` exports the submitting
    environment, in the job too; every cluster command therefore starts with `export PATH=$HOME/.local/bin:$PATH`.
    The script's DRY mode fails on the login node (12 CPUs, `cpus()` needs 16 cores); the run list was checked
    with `tasks()` instead.
- **Found (runtime estimate, own):** the 6 load-95 CP-SAT runs about 1 h each (sweep: about 57 min at 9 days), the
  6 normal-load ones about 5-10 min, the rule minutes: one node, 2 lanes, about 3.5-4 h.
- **Open:** commit, second-model review and the user's OK before `sbatch` (CLAUDE.md); the cluster checkout is at
  `62abc4d` and lacks every option since (160). `ruff` finds in `objectives.py` an undefined `Iterable` (line 417)
  and long lines in committed code of the refactor, not of this pass.

## 2026-12-03 (170) — Test suite runs in parallel (pytest-xdist) — uncommitted

- **Decided (user, 2026-12-03):** run the test suite on several workers by default.
- **Done:** `pytest-xdist` 3.8.0 added to the dev group (`pyproject.toml`, `uv.lock`); `addopts = "-n auto"` in
  `[tool.pytest.ini_options]`. One test serially for debugging: `pytest -n 0 <test>`.
- **Found:** trial run with `-n auto` (12 workers): 2122 passed in 7:02 min; serial baseline from (166): 2139 tests
  in 18 min. Tests write only to `tmp_path` and use no shared session fixtures; CP-SAT calls in tests use
  `workers=1`. The wall time is now bounded by single long tests: `test_experiment_schoene_welt.py::test_a_short_run_per_policy_kind` (180 s),
  `test_repair_skip.py` (113 s), `test_phantoms.py` (108 s).
- **Open:** CP-SAT tests with a time limit (2–10 s) could miss the optimum under full CPU load and turn flaky; not seen
  in one run.

## 2026-12-03 (169) — Call budget wired into the experiments; set in the main configurations — uncommitted

- **Decided (user 2026-12-03, relayed by the session "κ-Sweep 238047 auswerten"):** time a lexicographic CP-SAT
  level leaves unused passes on to the levels below, in the experiments too ((167)).
- **Done:** `ExperimentConfig.call_budget` (`src/simulation/experiment.py`; [12](12_cp-sat.md) §7c): with it the
  start plan and the full CP-SAT calls get `call_time_limit` and the triggered CP-SAT calls `trigger_time_limit` as the
  budget of the whole call (`solve`/`cpsat_planner(call_budget=True)`), instead of an even share per level. Needs
  `call_time_limit`; left out of the digest when false: the 22 earlier configurations keep their digests (checked).
  `scripts/make_main_experiments.py` sets it in all 5 main configurations (new digests; nothing of them has run).
  The GA is unchanged (60 s per full call, 30 s per triggered call). Tests
  `test_call_budget_passes_the_whole_call` (start plan, full and triggered calls; with phantoms and with flow),
  `test_call_budget_needs_call_time_limit_and_keeps_old_hashes`.
- **Open:** OBJECTIVE and NORM stay placeholders; second-model review and user OK before `sbatch`. Runtime estimate
  of (164) unchanged (the budget per call is the same, only spread differently).

## 2026-12-03 (168) — [thesis] Chapter 4 drafted from the settled parts of the model — uncommitted

- **Decided (user, 2026-12-03):** chapter 4 outline approved, grouped by concept rather than by `math/` file
  number; stubs and a draft of 4.2.1–4.2.6 wanted now, while D2 is still open.
- **Done:** `seipl27/Text/kapitel4.tex` (4.1 and 4.3 stubs; 4.2.1 base problem C1–C5 and complexity, 4.2.2 model
  class as an own argument, 4.2.3 carriers, derivation rule, C8–C10, 4.2.4 C15, 4.2.5 calendar and C1', C11–C14,
  4.2.6 arrivals, due dates, C6, C7, C7^h and promises; 4.2.7 only the candidate terms), macros in
  `seipl27/notation.tex`, acronyms, `\input` in `main.tex`. Build clean except margin-note overfulls and the old
  undefined `JobShopSchedulingTheory`.
- **Found (Zotero, 2026-12-03):** confirmed Potts & Kovalyov (batching machine p. 229, batch availability p. 238),
  Vieira et al. (right shift p. 54), Dauzère-Pérès et al. (p-batch in Table 1, p. 412; complex routes, p. 421).
  Potts & Kovalyov do not use the label "s-batch" in the extracted text; [terminology.md](terminology.md) attributes
  both labels to them. Kasapidis et al. and Garey et al. pages not confirmed (Zotero timed out); marked
  `\todo{verify}`.
- **Open:** the blocked items in the chapter (`\todo{missing}`): SRS and clearance (4.1, 4.3, calendar values,
  manual steps, rework rounds), D2 (4.2.7), flow shop vs. FJSP, workers in the contribution, the repaired-plan
  notation of C7^h, C7^o and C14^f in the appendix or not.

## 2026-12-03 (167) — CP-SAT: unused level time passes on to the levels below — uncommitted

- **Decided (user, 2026-12-03):** the time a lexicographic level does not use goes to the levels after it ("Restzeit
  einer Stufe an die nächste Stufe weitergeben"). This came from (163): at normal load the tardiness and promise
  levels are proven at once, and their time is lost.
- **Done:**
  - `planners/cpsat.py`: `solve(call_budget=False)`. With `True`, `time_limit` is the budget of the whole call, and
    `_solve_levels(budget=)` sets level $i$ of $n$ to `max(0, budget - spent) / (n - i)`.
  - The hint completion keeps the even share `time_limit / n`, outside the budget (user 2026-12-01).
  - `cpsat_planner(call_budget=)` passes it on. The default `False` leaves every existing call and row unchanged.
  - [12](12_cp-sat.md) §7c (paragraph and change log), written with code names, so no new symbol.
  - Written against the refactored level loop of (154). The first version, on the old loop, was undone.
  - Tests in `tests/test_cpsat.py`:
    - `test_call_budget_passes_unused_level_time_on`: fake wall times 1, 4, 2 s of 9 s give limits 3, 4, 4 s;
      without the budget 9, 9, 9 s.
    - `test_call_budget_keeps_the_lexicographic_optimum`: both toys, the same level values.
  - The 122 CP-SAT and objective tests pass.
- **Open:**
  - Wiring into `experiment.py` (session "Experimente Slurm"):
    - the full calls with `call_time_limit` would pass the whole budget with `call_budget=True`, instead of
      `call_time_limit / levels`;
    - the short calls would pass `trigger_time_limit` the same way.
    - This changes the meaning of the time limit in the main configurations, so their digest must change.
  - Not measured yet: how much the lower levels gain in the main configurations.

## 2026-12-03 (166) — Merge of the CP-SAT refactor (PR #3) into the open work; protocol renumbered — uncommitted

- **Decided (user, 2026-12-03):**
  - Commit the open work, then merge `origin/main`, which holds the CP-SAT refactor.
  - From `results/`, commit only scripts, tables, rows and logs, not the large per-run files.
- **Done:**
  - Commit `d4018be` holds the open work of (158)–(165).
  - `.gitignore` now ignores in `results/`: `**/plans/`, `*-decisions.jsonl`, `*-instance.json` and
    `*-schedule.json`. Files tracked before stay tracked. Commit `d4018be` is 2.2 MB in 171 files; without these
    patterns `results/norm-crit/` alone was about 336 MB.
  - Merged `origin/main` (`e3de6cb`). The only conflict was in this protocol: both branches had numbered their
    entries (154)–(157).
  - The entries of this branch were renumbered: (154)–(161) became (158)–(165), together with every reference to
    them:
    - inside these entries;
    - math/05 (change log), math/12 §7c, math/14 and math/33;
    - `scripts/make_main_experiments.py` and `scripts/make_kappa_normal_experiments.py`;
    - `results/kappa-sweep/table.py`, and `table.md` regenerated.
  - The entries (154)–(157) of `origin/main` keep their numbers.
  - The edit to `cpsat.py` for passing on unused level time was undone before the merge (user). It is to be written
    against the refactored level loop.
- **Found:**
  - The refactor contains one change of behaviour, `af74219` (154): the random hint between lexicographic levels.
  - The κ-sweep (job 238047, `62abc4d`) and the normal-load runs of (163) (`6f3609c+dirty`) predate that fix.
  - (155) found no effect on any reproducible configuration. In the `sw-*` configurations the bug fires, but those
    runs are wall-limited with 8 threads and not reproducible per seed anyway; the size of its effect there was not
    measured.
  - The main experiments run on the fixed code.
  - The full test suite on the merged tree passes: 2139 tests, 18 min.
- **Open:** none from the merge.

## 2026-12-03 (165) — Decision runs of the release norm (N5): the criterion of (151) fails; bind all — uncommitted

- **Decided (user, 2026-12-03):** copy the results of job 239007 back, evaluate the criterion of (151) as it was fixed
  before the runs, compare the solo run with its paired twin.
- **Done:** job 239007 (commit `967dcf8`, abakus21/22, two pinned lanes per node; tasks 6:22, 4:20 and 2:36 h, all
  exit 0) wrote all 21 rows. Copied to `results/norm-crit/` with the Slurm logs (`239007_*.out`, each lane saw
  `Cpus_allowed_list: 0-31`). `results/norm-crit/table.py` evaluates the criterion and writes `table.md`; the pool time
  is counted in working days from the acceptance day to the nesting day, over the orders accepted on the 5 measured
  days (warm-up 5 days).
- **Found** (`acc_tardy_days`, mean over seeds 1-5, bind all -> norm 3 d + reserve):
  - `cpsat-phantoms` 98.2 -> 71.8 (-27 %), lower in 5 of 5 seeds; `rule` 71.6 -> 58.8 (-18 %), lower in 4 of 5
    (seed 5 +6 %). Broken promises unchanged (20.6 -> 20.4, 20.4 -> 20.2). Lead time from acceptance shorter
    (11.24 -> 9.91 and 9.91 -> 8.76 days).
  - Criteria (1)-(3) hold for both policies; the guard (4) fails for both: orders wait up to 3 working days in the pool
    (cpsat-phantoms: 20 of 104 accepted orders, rule: 11 of 104; the rest 0-2).
  - **Verdict by the criterion fixed beforehand: the norm does not enter the main experiments; release "bind all".**
    The norm goes into the thesis as an explored variant, with this result: it lowers tardiness and lead time
    clearly, at the price of up to 3 working days in the pool for about a tenth to a fifth of the orders.
  - Solo against paired (norm3, cpsat-phantoms, seed 1): the same run alone on a node gave 96 tardy days, 316 replans,
    156 min; next to a second lane 67, 265, 116 min. The solo run is not better, so the neighbour lane shows no cost.
    The gap of 29 tardy days between two runs of one configuration and seed is CP-SAT's run-to-run spread (wall-clock
    limits, 8 threads), far above the 7 % assumed in (151): single CP-SAT runs per seed are noisy, so the per-seed
    counts of (2) for `cpsat-phantoms` carry little weight; the mean over 5 seeds is the firmer number.
- **Decided (user, 2026-12-03, after the result):** release "bind all" in the main experiments. Reason (user): the
  norm is a rule outside the planner that holds orders back, not part of the scheduling the thesis is about. The
  results are kept as a possible outlook (future work); most likely not used in the thesis.
- **Scenario, corrected:** `sw-daily-load95` has kind `daily`: every measured day is its own variant of order count
  and sizes (e.g. seed 4: 7, 4, 7, 0 and 2 orders; exact mean only over the 5 measured days), warm-up and run-out
  days are the mean 4 x 5. The forecast of the reserve and of the phantoms stays the mean, so it is not exact on
  the measured days. Untested: normal load (85 %).
- **Open:** the run-to-run
  spread of CP-SAT for the main experiments (more seeds or repeated runs). `results/norm-crit/` holds 336 MB (plan
  files); not committed.

## 2026-12-02 (164) — Main experiments: 60 s per full call for CP-SAT and the GA, two more undisturbed configs — uncommitted

- **Decided (user 2026-12-02, relayed by the session "Timo Vision Experimente"):**
  - every full call (start plan, nesting/arrival) gets 60 s, the same for CP-SAT and the GA; triggered calls stay
    30 s for both. This carries out "both get the same wall clock" of [14](14_genetic-algorithm.md) (2026-11-30),
    which the GA's 30 s per full call against CP-SAT's 120 s of (161) did not; it answers the open point of (161);
  - two more configurations: `main-peak-undisturbed` and `main-constant-undisturbed` (the plain schöne Welt), seeds
    1-5, same settings, 5 policies; constant/load95 not decided;
  - no portfolio (CP-SAT and GA in parallel) and no GA warm start for CP-SAT in the rolling plan.
- **Done:** `scripts/make_main_experiments.py`: `CALL_TIME_LIMIT = 60` as `call_time_limit` (CP-SAT, split over the
  levels: lexicographic 15 s, with phantoms 12 s, weighted 20 s, flow 30 s per level) and as `time_limit` (the GA per
  full call); 5 configurations, 2 x 5 x 7 + 3 x 5 x 5 = 145 runs. DRY listing (fake `lscpu`, 16 cores): every run
  once, lanes 37/36/36/36, load95 runs 14-16 and undisturbed runs 15 per lane. No code change in `src/`.
- **Found (runtime estimate, own, from the rows of job 238047 as in (160)):** load95 runs: about 20 full calls x 60 s
  (20 min) plus about 200-230 triggered calls of 30 s or less (the sweep's calls scaled by 20/9 and lowered by
  about a third through the tolerance), about 1.5-2 h per run, up to about 3.5 h; 60 runs about 100-120 run-hours.
  Undisturbed: no triggered calls, at most about 20 min per run (less where CP-SAT proves a level optimal early);
  60 runs at most about 20 run-hours. Rule runs minutes. Sum about 120-140 run-hours, with 4 lanes about 1.3-1.5
  days, more if a lane draws the long runs.
- **Open:** OBJECTIVE (flow not accepted by the user yet) and NORM (job 239007) stay placeholders; constant/load95;
  second-model review and user OK before `sbatch`.

## 2026-12-02 (163) — Best κ weightings at normal load (constant, undisturbed) — uncommitted

- **Decided (user, 2026-12-02):**
  - Check how the three best weightings of (162) do at normal load: "sw mit default orders jeden Tag und
    undisturbed. Nicht über das ganze Szenario".
  - References: the rule, the lexicographic CP-SAT objective and the flow objective (O10).
  - Run locally, not on Slurm. The cluster checkout is at `62abc4d` and lacks the uncommitted `objective` option
    of (160).
  - `results-abaki/` added to `.gitignore`.
- **Done:**
  - `scripts/make_kappa_normal_experiments.py` writes `experiments/sw-kappa-constant-undisturbed.json`. Base is
    `sw-constant-undisturbed`, shortened like the sweep to 3 measured days and 1 runout day, seeds 1-3, no
    triggers.
  - Policies: `rule`, `cpsat` (lexicographic), `cpsat-flow` (O10), `cpsat-k1-0-1`, `cpsat-k5-0-1`,
    `cpsat-k5-2-1`.
  - Every full call gets 40 s, as in the sweep: lexicographic 4 levels x 10 s, weighted 3 x 40/3 s, flow 2 x 20 s.
    This uses the policy `time_limit` of (147), not the newer `call_time_limit` of (161).
  - The 18 runs ran on the laptop one after the other with 8 threads (`6f3609c+dirty`). The log is in
    `results/kappa-sweep/log-constant-undisturbed.txt`; the rows are in
    `experiments/results/sw-kappa-constant-undisturbed/rows/`.
  - `results/kappa-sweep/table.py` got a section for normal load, outside the decision of (162), and a column for
    lead time from acceptance (calendar days).
- **Found** (means over 3 seeds; 12 orders accepted on the measured days per run):

  | policy | tardy days | overtime [min] | buffer shortfall [min] | broken promises | mill h days 1–3 | lead time [d] |
  |---|---|---|---|---|---|---|
  | rule | 0 | 0 | 0 | 2.7 | 31.9 | 3.5 |
  | cpsat (lexicographic) | 0 | 0 | 2698 | 0 | 28.1 | 5.1 |
  | cpsat-flow | 0 | 1244 | 0 | 0 | 42.7 | 2.1 |
  | cpsat-k1-0-1 | 0 | 1161 | 0 | 0 | 42.7 | 2.4 |
  | cpsat-k5-0-1 | 0 | 749 | 0 | 0 | 42.7 | 2.7 |
  | cpsat-k5-2-1 | 0 | 553 | 0 | 0 | 42.7 | 3.4 |

  - No policy has a tardy order, so at normal load overtime and lead time tell the policies apart.
  - The lexicographic objective has no reason to finish early. It finishes as late as the due date allows: lead
    time 5.1 days, no overtime, 2698 min of cutoff-buffer shortfall, the fewest mill hours.
  - Every objective with $\sum C_k$ buys overtime to finish earlier, although no order is at risk. Flow (overtime
    only as the second level) buys the most: 1244 min for the shortest lead time of 2.1 days. $\kappa_O$ prices it
    as intended: overtime 1161, 749, 553 min against lead time 2.4, 2.7, 3.4 days for k1-0-1, k5-0-1, k5-2-1.
  - Own reading: for the main experiments with flow (162), overtime at normal load is the price of short lead
    times, not a sign of overload. `main-daily-undisturbed` will show the same.
  - Effective solver time differs despite the equal 40 s per call. The lexicographic and weighted objectives solve
    their tardiness and promise levels quickly (zero tardiness), so a run took about 2 min. Flow spends its 2 x 20 s
    on two real levels and took about 8 min. Every flow call and every weighted call stopped at the wall limit
    (FEASIBLE). The lexicographic calls hit the wall limit in 4-7 of 8 reschedulings, but their start plans were
    OPTIMAL.
- **Decided (user, 2026-12-02, after these results):** "Überstunden die nur Durchlaufzeiten kaufen sollten nicht
  drinnen sein. Einen Puffer mit Überstunden aufzubauen ist okay." Overtime may buy tardiness, promises and the
  cutoff buffer, but not earlier completion alone.
- **Found (consequence, own):**
  - Flow (O10) violates this decision: $\sum C_k$ stands above overtime, so it buys overtime for lead time (1244
    min at normal load).
  - Every weighted variant (O9) with $\kappa_C > 0$ violates it as well; $\kappa_O$ only sets the price.
  - So the objective chosen by the rule of (153) in (162) is reopened by the user, not by the rule.
- **Proposal (own, not yet decided):** lex($\sum T_k$, $T^{\mathrm{pr}}$, $\sum \mathrm{sh}_k$, $\sum \mathrm{ot}$,
  $\sum C_k$).
  - The levels are tardiness, promises, cutoff-buffer shortfall, overtime and total completion, in that order.
  - Overtime may buy the buffer, which is above it, but not $\sum C_k$, which is below it. $\sum C_k$ then only
    pulls work into regular time (the idle capacity of (146)).
  - It differs from the standard lexicographic objective only in two places: the buffer and overtime levels swap,
    and $\sum C_k$ is added at the end.
  - Untested: neither in the sweep nor at normal load. More levels mean less wall time per level: at the 60 s per
    full call of (164), 12 s per level with 5 levels.
  - Variant (user: "Oder die beiden als Gewichtung. Schwer zu sagen"): buffer and overtime as one weighted level,
    lex($\sum T_k$, $T^{\mathrm{pr}}$, $\kappa_S \sum \mathrm{sh}_k + \kappa_O \sum \mathrm{ot}$, $\sum C_k$). Own
    comparison: in the lexicographic version overtime may buy any buffer at any price, so at load 95 it may use up to
    $\overline{\mathrm{ot}}$ every day (compare the 20-fold overtime of `repair_overtime`, (152)). The weighted
    version sets a price, but the ratio $\kappa_S / \kappa_O$ must be chosen. $\sum C_k$ stays a level of its own
    below, so overtime never buys lead time in either version.
- **Decided (user, 2026-12-02):** "Jegliche Ergebnisse die wir bisher haben (außer vielleicht bezüglich norm und
  phantome) sind nicht feste Ergebnisse." The objective choice of (162) is a provisional result, not a fixed one.
- **Open:**
  - The user's OK on the proposal, and a short test (normal load and load 95, 3 seeds) before the main
    experiments.
  - The implementation is in `experiment.py` and `objectives.py` (session "Experimente Slurm"); math/06 would get a
    new (O11).
  - Local laptop runs on a dirty commit: comparable only with each other.

## 2026-12-02 (162) — Evaluation of the κ-sweep (147): CP-SAT objective of the main experiments — uncommitted

- **Decided:**
  - Rule of (153), unchanged: the CP-SAT policy with the fewest tardy days, averaged over both loads and 3 seeds,
    sets the CP-SAT objective of the main experiments. If it is not clearly ahead of lex($\sum C_k$, overtime) of
    (149), lex($\sum C_k$, overtime) is used.
  - Refinement of "clearly ahead": this session proposed it, the parent session ("Timo Vision Experimente",
    2026-12-02) approved it, and the user was informed. **It was fixed after 58 of 66 rows had been seen** (interim
    leaders k1-0-1 = k5-0-1 = 17.7, rule 17.0). It was not changed after the last 8 rows came in.
    - The 57 tardy days of (149) are not comparable with the sweep. (149) had 20 orders, 5 measured days, load 95
      and phantoms, ran locally with one seed. The sweep has 12 orders, 3 measured days and no phantoms. In (149),
      lex($\sum C_k$, overtime) tied the rule (57 = 57), so the rule serves as the bridge.
    - The leader is clearly ahead only if it beats `rule` on the mean tardy days AND is lower in at least 5 of the
      6 (load, seed) pairs.
    - Ties between leaders: lower mean realized overtime, then fewer mean reschedulings, then smaller $\kappa_O$.
  - Own reading of (153), not a new decision: the dispatching rule is the reference, not a candidate, because it is
    not a CP-SAT objective.
- **Done:**
  - Rows and realized plans of Slurm job 238047 copied read-only to
    `results-abaki/experiments/results/sw-kappa-daily-load{85,95}/` (`tar` over ssh, `scripts/slurm.md`
    "Collecting"). Merged locally with `uv run experiment merge --out results-abaki/experiments/results`: no kappa run
    missing. Nothing was submitted or changed on the cluster. `results-abaki/` (434 MB) is not git-ignored and is
    not to be committed.
  - `results/kappa-sweep/table.py` writes `results/kappa-sweep/table.md`. It contains:
    - per policy and load, the mean over the seeds of tardy days, tardy orders, overtime,
      `measured_buffer_shortfall`, broken promises and reschedulings;
    - mill busy hours (mill1 + mill2, with setup and removal) in run days 1–3, from
      `plans/<policy>-<seed>-realized.jsonl`. These are warm-up days, Monday 08:00 to Thursday 08:00, as in (146);
    - the ranking over both loads, and the decision rule above as code (`decide`).
  - Tardy days are `measured_tardy_days`; the rows carry no `acc_tardy_days`. Without a release norm both metrics
    select the same orders: every row has a max pool time of 240 min, so every order is nested at 12:00 on its
    acceptance day. The script asserts this.
- **Found** (66 of 66 runs, commit `62abc4d`, mean tardy days):

  | policy | load 85 | load 95 | both | overtime 85 / 95 [min] | replans 85 / 95 | mill h days 1–3, 85 / 95 |
  |---|---|---|---|---|---|---|
  | rule (reference) | 12.0 | 22.0 | 17.0 | 92 / 299 | 43 / 50 | 35.8 / 36.9 |
  | cpsat-k1-0-1 | 15.7 | 19.7 | 17.7 | 234 / 396 | 117 / 164 | 36.9 / 39.2 |
  | cpsat-k5-0-1 | 13.7 | 21.7 | 17.7 | 253 / 304 | 143 / 187 | 38.1 / 42.4 |
  | cpsat-k5-2-1 | 13.3 | 24.3 | 18.8 | 199 / 310 | 126 / 175 | 36.9 / 38.1 |
  | cpsat-k1-2-1 | 13.7 | 24.3 | 19.0 | 398 / 177 | 128 / 233 | 35.9 / 38.0 |
  | cpsat-k25-2-1 | 17.7 | 23.0 | 20.3 | 88 / 216 | 112 / 156 | 35.9 / 40.4 |
  | cpsat-k5-2-0 | 18.0 | 30.0 | 24.0 | 110 / 334 | 108 / 128 | 30.7 / 36.1 |
  | cpsat-k25-0-1 | 25.0 | 23.3 | 24.2 | 227 / 142 | 127 / 149 | 36.9 / 36.3 |
  | cpsat-k1-2-0 | 19.7 | 30.0 | 24.8 | 266 / 282 | 109 / 172 | 30.8 / 33.9 |
  | cpsat-k25-2-0 | 21.7 | 32.7 | 27.2 | 88 / 428 | 86 / 162 | 30.8 / 31.9 |
  | cpsat (lexicographic) | 28.0 | 35.7 | 31.8 | 183 / 321 | 121 / 147 | 29.7 / 29.0 |

  - **Decision by the rule:**
    - k1-0-1 and k5-0-1 tie for the lead at 17.67 tardy days. k5-0-1 leads by lower mean overtime (278.5 against
      314.7 min).
    - k5-0-1 has more mean tardy days than the rule (17.67 against 17.00).
    - It has fewer tardy days than the rule in only 3 of the 6 (load, seed) pairs (load 85: 12/12, 11/14, 18/10;
      load 95: 30/23, 19/21, 16/22). So it is not clearly ahead.
    - **CP-SAT objective of the main experiments: lex($\sum C_k$, overtime) of (149), i.e. `{"objective": "flow"}`
      (160).**
    - The outcome does not depend on the details of the refinement: the rule's 17.0 is below the mean of every one
      of the 10 candidates, so the condition "beats the rule on the mean" fails for all of them, whatever the
      tie-break or the pair threshold.
  - The role of $\kappa_C$ (3 seeds, no statistical test):
    - Every weighted variant with $\kappa_C = 1$ beats the lexicographic objective (17.7–24.2 against 31.8 tardy
      days), and the four best variants all have $\kappa_C = 1$. The ranges overlap: k25-0-1 ($\kappa_C = 1$)
      24.2, k5-2-0 ($\kappa_C = 0$) 24.0.
    - Own reading: this fits (146) and (149), a level that rewards early completion helps CP-SAT.
    - The lexicographic objective also runs the fewest mill hours in days 1–3: 29–30 h, against 36–42 h with
      $\kappa_C = 1$.
  - The CP-SAT policies replan about 2.0 to 4.7 times as often as the rule (k25-2-0 at load 85: 85.7 against 43.3;
    k1-2-1 at load 95: 233 against 49.7). These are the cascades of (152); the sweep ran
    without the tolerance of (159).
- **Open:**
  - Fill the placeholder `OBJECTIVE` in `scripts/make_main_experiments.py` with `{"objective": "flow"}`. That script
    belongs to the session "Experimente Slurm", so this session did not edit it.
  - lex($\sum C_k$, overtime) itself was not in the sweep; the rule only bridges to it through the one (149) run.
    The main experiments measure it directly.
  - Residual risk of the metric: `measured` indexes days by nesting times, `by_acceptance` by sorted accept times.
    Backlog orders with an earlier accept time could shift that index. The window is the same for every policy, so
    the ranking is unaffected.
  - Thesis: (O9) and the κ-sweep as an explored variant, with this table.

## 2026-12-02 (161) — Main experiments: peak from measured day 3, equal CP-SAT wall clock per call — uncommitted

- **Decided (user 2026-12-02, "Peak ab Tag 3 und rechenzeit pro aufruf ausgegleichen"):** the peak of
  `main-peak-load95` covers measured days 3-7 (0-based), so two measured days follow it; every CP-SAT objective gets
  the same wall clock per full call.
- **Done:** `ExperimentConfig.call_time_limit` ([12](12_cp-sat.md) §7c): seconds per full CP-SAT call (start plan,
  nesting/arrival calls), split evenly over the levels of the policy's objective; excludes a policy `time_limit`;
  left out of the digest when None (the 22 existing configurations keep their digests, checked). The main configs
  set 120 s (the 4 levels x 30 s of the lexicographic objective): plain lexicographic 30 s per level, with phantoms
  24 s (5 levels; before (160) 150 s per call), weighted (O9) 40 s, flow (O10) 60 s. `PEAK_START = 3` in
  `scripts/make_main_experiments.py`. Tests `test_call_time_limit_is_split_over_the_levels` (4 objectives, start
  plan and planner), `test_call_time_limit_excludes_a_policy_time_limit`. DRY listing unchanged (24/24/24/23).
- **Open:** the GA keeps `time_limit` 30 s per full call against 120 s for CP-SAT (the
  comment of `make_schoene_welt_experiments.py` meant the same wall clock); user decision whether to give the GA
  120 s too. Runtime estimate of (160): phantom calls slightly shorter, otherwise unchanged.

## 2026-12-02 (160) — Main experiments prepared: three configurations, two placeholders, flow objective as an option — uncommitted

- **Decided (user 2026-12-02, relayed by the session "Timo Vision Experimente", in the user's words "GA mit Phantome,
  3 Configs mit 5 Seeds, 10 Tage"):** main experiments on daily/load95, peak/load95 and daily/undisturbed, seeds 1-5,
  10 measured days. Every policy of the schöne-Welt configurations stays, the GA with phantoms included; this revises
  (153) "the GA runs without phantoms". `overtime_tolerance` 15 in every policy (159).
- **Done:**
  - `scripts/make_main_experiments.py` writes `experiments/main-daily-load95.json`, `main-peak-load95.json`,
    `main-daily-undisturbed.json`. It takes `config()` of `make_schoene_welt_experiments.py` unchanged and sets seeds,
    `measure` 10 (warm-up and run-out 5 days as before), the tolerance and the placeholders. New names, so the
    `sw-*` rows stay. Load95: 7 policies; undisturbed: 5, since `config()` adds the two triggered-GA variants only
    under disturbance (without triggers they equal `cpsat`, `cpsat-phantoms`). 2 x 5 x 7 + 5 x 5 = 95 runs.
  - **Placeholders** (constants at the top of the script, now holding the current defaults so the files validate):
    (1) `OBJECTIVE`, by the rule of (153): the κ-sweep winner as `{"kappa": [...]}`, or `{"objective": "flow"}`;
    now `{}`, the lexicographic objective. (2) `NORM`, by the criterion of (151) on job 239007; now None, bind all.
    The digest changes when either is filled, so no row of a placeholder version is ever counted as final.
  - **Flow objective as an option** ([06](06_due-dates.md) (O10)): `PolicyConfig.objective = "flow"` gives
    lex($\sum_k C_k$, overtime) in every call (start plan, full and triggered, CP-SAT and the GA), phantoms inside
    $\sum_k C_k$, no tardiness or promise level, exactly the patch of the arm `flow` of `results/norm-sw/run.py`
    (149). Rejected with `kappa` and without scripted `days`. Left out of the digest when None: the digests of all
    24 existing configurations are unchanged (dumped before and after). Tests in
    `tests/test_experiment_schoene_welt.py`: two negative tests, the days check, and per policy kind (CP-SAT with
    phantoms and triggered CP-SAT, CP-SAT with triggered GA, the GA with phantoms) that the start plan, the full and
    the triggered planner all get it.
  - DRY listing (fake `lscpu` of 16 cores): 95 runs, each once; lanes 24/24/24/23 runs, rule 3-5 and undisturbed 5
    per lane, so the cheap runs do not gather on one lane.
- **Found (runtime estimate, own, from the κ-sweep rows of job 238047):** a CP-SAT run of the sweep (9 days, 10 s
  per level, triggered 30 s) took 33-116 min at load95 (mean about 57), almost all of it in about 90-280 triggered
  calls; the 8 full calls take about 5 min. Main experiments, 20 days: about 19 full calls at 4-5 levels x 30 s
  (40-50 min) plus the triggered calls scaled by 20/9 and lowered by about a third through the tolerance (152): about
  2-3 h per CP-SAT run, up to about 4.5 h. GA full calls have 30 s per call, not per level, so they are cheaper
  [no cluster data]. Undisturbed: no triggered calls, at most about 45 min per run; rule minutes. Sum about 150-170
  run-hours, with 4 lanes about 1.5-2 days, more if one lane draws the long runs (static split). The peer's 1.5-2
  days fits. Each task fits the 5-day limit; the weekly reservation can cut a task (`--time-min` 1 day), then
  submit again and it continues.
- **Open:**
  - Fill the placeholders by their rules; if the norm wins, `experiment.measured` must first select by acceptance
    (153) before any run.
  - Peak: the defaults put the peak on measured days 5-9, so it ends on the last measured day and the recovery after
    it falls into the unmeasured run-out. User decision whether to move it (e.g. `peak_start` 3).
  - Equal wall clock per call: the κ sweep gave every full call the same time (user 2026-12-01). With 30 s per level
    the lexicographic objective has 4 levels (5 with phantoms), the weighted 3, flow 2. Whether the policy
    `time_limit` should equalize them is a user decision; the GA has no per-policy limit.
  - Second-model review and user OK before `sbatch`.

## 2026-12-02 (159) — Overtime tolerance 15 min for the main experiments — uncommitted

- **Decided (user, 2026-12-02, "Ja, 15 setzen"):** every policy of the main experiments (CP-SAT and GA alike, the
  tolerance acts in the repair, not in the planner) sets `"overtime_tolerance": 15`. Basis: (152), seeds 1-3.
- **Done:** recorded in [05](05_rescheduling-frozen-part.md) (Shares, tolerance paragraph; change log). The code
  default stays 0: a changed default would change the meaning of every existing row under its old hash. The
  exploration configurations in `experiments/` stay unchanged (their rows and the running jobs 238047, 238413 keep
  their hashes).
- **Open:** the main-experiment configurations do not exist yet; they carry the field when written. The kappa
  sweep (147) and the norm runs (151) ran without the tolerance, so their replan counts include the cascades;
  the rule of (153) that picks the objective from the sweep compares the policies under the same condition and
  stays valid, but the absolute numbers are not those of the main experiments.

## 2026-12-02 (158) — Slurm array script: two pinned lanes per whole node — uncommitted

- **Decided (user, 2026-12-02):** rebuild `scripts/slurm-array.sh` and `scripts/slurm.md` like the norm runs of the
  session "Kapazitätssignal (N1) aus dem Plan" (commit `967dcf8`), so every allocated node is fully used.
- **Found (that session, checked here):** Abaki allocates whole nodes (`SelectType = select/linear`); every task of
  job 238047 has `AllocCPUS` 32 with 8 CPU threads used. Its runs each ran alone on a node, so they compare among
  themselves; they are not mixed with runs of two lanes per node.
- **Done:** `scripts/slurm-array.sh`: array 0-1, `--cpus-per-task=32`, no `--hint=nomultithread`; each task runs the
  lanes 2t and 2t+1 side by side, each pinned with `taskset -c` to 8 physical cores with both hardware threads
  (`cpus` from `lscpu -p=CPU,CORE`, with the cpuset check of `967dcf8`); lane l runs the indices l, l+4, ... and skips
  rows of the current hash as before; `DRY=1` lists the runs. `scripts/slurm.md` "How the array script works"
  rewritten. Checked locally with a stand-in `lscpu` of 16 cores x 2 threads: the two tasks list the 33 runs of
  `sw-kappa-daily-load85` once each, lanes on CPUs 0-7,16-23 and 8-15,24-31.
- **Open:** not yet run on the cluster; the next submission gets the second-model review (CLAUDE.md). What the
  neighbour lane costs CP-SAT: the solo run of the norm runs (protocol (151)).
## 2026-12-03 (157) — Review of the CP-SAT refactor branch; merge of main

- **Decided (user):** the frozen horizon stays one working day (open point of (156) closed); fix the test lost in
  (156); prepare the pull request.
- **Done:** `test_stability::test_an_s_batch_is_fixed_only_with_all_its_members` restored: in `c43b283` its `def`
  line was overwritten, so its body ran at the end of `test_after_a_free_operation_its_machine_stays_free` (both
  checks still ran; the rows H-sbatch and H-until of `results/mutation-cpsat/mutants.csv` name this test). Merged
  `origin/main` into the branch: its entries (146)–(153) of 2026-11-30/12-01 took the numbers of this branch, so the
  branch's entries are renumbered (146)→(154), (147)→(155), (148)→(156), (149)→(157), with their references in
  [12](12_cp-sat.md) and `results/hint-bug/measure.py`; the change-log rows of [12](12_cp-sat.md) are ordered by date.
- **Found (review):** the stop watcher's timeout ($2 T L + 1$) leaves out the hint completion's own time limit, so a
  stop in the last $T$ of such a solve is not seen (already in `main`; no wrong result, only no early end). The
  calendar `execute` test compares the break time with the default `break_latest` (13:00) as a string.
- **Open:** none.

## 2026-12-02 (156) — math/12 in line with the code; tests for the C10 capacity and the frozen horizon — `c43b283`

- **Decided (user):** fix the seven passages of [12](12_cp-sat.md) listed in (155); small hand tests for C8 and the
  C10 capacity; tighten the weak asserts; check the frozen horizon (C7$^h$) too.
- **Done:** [12](12_cp-sat.md): §2 the horizon of the static model, with pointers to §3 (cap), §7 (snapshot), §7b
  (calendar); §3 p-batch families need equal shares, the s-batch hint by rank (§6); §4 levels solved one after
  another, weights only for the reported value and bound; §6 the makespan cap guarantees "not worse than the hint";
  §7, §7b FALLBACK to the rule plan; §7a the obsolete `NotImplementedError` removed; change-log row. Tests:
  `test_batches::test_cpsat_batching_by_hand` with capacity 2 (three carriers, by hand: two in [5, 15), one in
  [15, 25), makespan 26; 27 the other way round) and the oven starts asserted in every case;
  `test_stability::test_what_no_longer_fits_the_snapshot_stays_free` (t = 1, nothing started: nothing planned at 0
  is fixed) and `test_after_a_free_operation_its_machine_stays_free` (toy-carriers, R1's setup free: R2 on the same
  printer stays free although independent); negative tests `test_an_objective_too_large_for_exact_values_is_refused`
  and `test_a_horizon_above_its_bound_is_refused`. Tightened: the calendar `execute` test allows only C14 reports of
  breaks after 13:00; the curing test asserts SPT's 35 (the comment claimed the rules agree; SPT packs first and
  misses 25); the presolve test asserts that a level was retried without presolve; the s-batch hint test asserts
  `hint_completion`; the level-without-solution test says why it may fail on another OR-Tools version; the mk10
  warm-start comment says the cap makes it hold by construction. Mutation script extended by seven mutants of the
  frozen horizon (`control/stability.py`, `sim/snapshot.py`).
- **Found:** C8 had a hand test already (`test_carriers::test_cpsat_optimum_by_hand` kills the mutant): the finding
  of (155) came from running the mutants on eight test files only; no new C8 test. The C10 capacity had none that
  binds (capacity 3 for three carriers, or none): now killed by the capacity-2 case. Frozen horizon: the code
  (`frozen_keys`, `with_frozen_horizon`) matches C7$^h$ of [05](05_rescheduling-frozen-part.md) §3; of seven mutants
  two survived all CP-SAT tests (only a prefix per machine; only what fits the started part): the `nesting` fixture
  has no machine with two independent fixed operations and no plan before $t$; both are killed by the new tests.
  The horizon is the same minute of the next working day ($t^{\mathrm{fr}}$, `same_time_working_days_later`), not
  the current shift.
- **Open:** none from (155). Whether the horizon should be the current shift instead of one working day (user).

## 2026-12-01 (155) — Effect of the hint bug; CP-SAT model against the math; mutation test of the tests — `dc8499a`

- **Decided (user):** measure the effect of the bug of (154) on a small configuration; check the CP-SAT model
  against `math/`; check whether each test tests the right thing.
- **Done:** `results/hint-bug/` (`measure.py`, `compare.py`, `probe.py`; CSV per configuration): the code before
  the fix (`git archive 5298a3a src` in front of PYTHONPATH) twice against the fixed code, one thread,
  deterministic limit. `results/mutation-cpsat/mutate.py`: 25 mutants of `cpsat.py`, each removing or weakening
  one constraint, run against the CP-SAT tests (`mutants.csv`). Read the CP-SAT tests against their claims and
  [12](12_cp-sat.md) against the code.
- **Found (bug effect):** the bug fires only when a lexicographic level has no variables (`probe.py` counts them).
  `tiny` (configuration of `tests/test_experiment.py`, no due dates): once per run, in the start plan; 30 seeds,
  all rows equal in all three variants. `arrivals-rate4` (one thread): never fires (0 of 71 solves), 10 seeds equal.
  schöne Welt (`sw-daily-undisturbed`, first 40 solves): 2 constant levels (`cpsat`), 3 (`cpsat-phantoms`), so it
  fires there; but the `sw-*` configurations use 8 threads and a wall-clock limit of 30 s per call (with
  `deterministic_time` 300 the wall clock decides; one run with work limit 5: 27 of 29 reschedulings stopped by
  the wall clock, 51 min), so their results are not reproducible per seed anyway and the random hint only adds
  to that noise; not measured further. No measured effect on any reproducible configuration.
- **Found (model against the math):** the model implements C1–C15, C6$^b$, C7, C7$^b$, C7$^o$, C14$^f$ as
  [12](12_cp-sat.md) §3, §7, §7a, §7b state. Text of [12](12_cp-sat.md) that contradicts the code or a later section
  (reported, not changed): §2 horizon without $t$, the frozen part and the calendar (§7, §7b have them); §3 hint of
  s-batches "slot of its member with the smallest index" (2026-11-19), replaced by the rank rule of §6 (2026-11-26);
  §3 p-batch families also need equal shares in the code (`_p_batch_families` key), not stated; §4 "combined as one
  weighted sum", but the levels are solved one after another ([06](06_due-dates.md) §4 states that); §6 "never worse
  than the rule ... not guaranteed, neither implemented", but for the makespan with a hint the horizon cap of §3 is
  that upper bound; §7 "the planner returns the current plan" and §7b "raises `RuntimeError`" without a solution,
  but with workers and a calendar it returns the rule plan (FALLBACK, §6); §7a "raise `NotImplementedError` until
  Task 4", obsolete. Code notes: a used p-batch slot may stay empty (C15 requires a member, C10 does not; harmless,
  it only blocks); `_add_frozen_worker_time` counts runs by object identity of the `forced_removals` entries
  (correct, since members of a run share one tuple, but fragile).
- **Found (tests):** every mutant is killed (25 of 25), so no constraint can be removed unnoticed. C8 and the C10
  capacity are killed only by large integration tests (schöne Welt s-batch hint; phantoms), not by a hand-computed
  case. Claims stronger than the asserts: `test_cpsat_calendar::test_execute_with_cpsat_rescheduling` allows every
  C14 violation (the comment: only breaks realized after 13:00); `test_worker_takes_other_work_during_the_rest` ("the
  rules agree") checks only feasibility of the rule plan; `test_later_level_survives_a_wrong_presolve_infeasible`
  does not assert that the retry ran (passes also when OR-Tools fixes presolve, then the branch is untested);
  `test_hint_with_several_s_batches_per_family_gives_a_solution_at_once` does not assert `hint_completion`;
  `test_warm_start_on_mk10_not_worse_than_the_best_rule` holds by construction (horizon cap). Fragile:
  `test_a_lexicographic_level_without_solution_keeps_the_previous_one` needs level 3 to fail at work limit 0.05
  (an OR-Tools version may solve it). Not tested: the spread `ValueError` and the horizon assert of `solve`.
- **Open:** fix the [12](12_cp-sat.md) text (user to decide); hand tests for C8 and the C10 capacity; the weak asserts
  above.

## 2026-12-01 (154) — CP-SAT: random hint between lexicographic levels; refactor of `solve` — `af74219`, `8499870`, `5d9c908`, `ae56ab4`, `a936811`

Worktree branch `worktree-cpsat-refactor` (from `5298a3a`; numbered after (145) of the main checkout).

- **Decided (user):** refactor `planners/cpsat.py` `solve` (390 lines) into named functions, behavior-preserving,
  one step at a time; first a safety net; fix the bug the safety net found before the refactor.
- **Done:** safety net (not committed, it depends on the OR-Tools version): a pytest plugin records per test every
  `CpSolver.solve` (hash of `str(model.proto)`, parameters, status, objective, hash of the solution) with 1 thread
  and a deterministic limit of 2.0, over the 29 test files that use CP-SAT (204 tests, 3039 solves); two runs are
  compared, and every refactor step must leave them unchanged. Coverage of `cpsat.py` on the CP-SAT tests 99% (not
  reached: 315 horizon assert, 326 spread error, 391 "previous level's solution is lost", 499 frozen overrun past the
  maximum overtime). Fix: the hint for the next level covers only the variables of the solved model
  ([12](12_cp-sat.md) §6). Test `test_a_level_without_variables_hints_only_solved_variables` (fails without the fix).
  Commit `af74219`. Refactor step 1: the duplicated code as `_new_solver`, `_fixed_to_hint`, `_hint_solution`; the
  golden runs before and after are equal (0 of 205 tests differ). Commit `8499870`. Step 2: the output as
  `_extract_schedule`, `_workers_of`, `_s_batch_ids`, `_extract_breaks`, `_value_and_bound`, the variables it reads in
  `_Vars`; the golden check now also compares every `CpSatResult` of `solve` (without `wall_time`): equal. Commit
  `5d9c908`. Step 3: the level loop as `_solve_levels` (outcome `_Levels`) with `_complete_hint`, `_solve_level`
  (the presolve-off retry), `_keep_previous_level` and `_start_stop_watcher`; golden check equal. The recursion for
  the capped horizon stays in `solve` (a wrapper would change which calls the check records; 10 lines). Commit
  `ae56ab4`. Step 4: the model building as builders named after their constraints, called in the former order
  (`_add_operations` C1, C2, C4, C6, C7; `_add_precedences` C3; `_add_runs` C8, C9; `_add_shares` C11;
  `_add_p_batch_slots` C10; `_s_batch_slots` C15; `_add_frozen_worker_time` C7^o; `_add_symmetry`; `_add_hints`,
  `_hint_s_batch_slots`), the snapshot's fixed part in `_Frozen`, the model and its variables in `_Build` (replaces
  `_Vars`); `_s_batch_slots` takes `_Build` instead of nine arguments and a callback. `solve` has 77 lines (was 390).
  Golden check equal. Commit `a936811`. Step 5: [12](12_cp-sat.md) §5 "Code structure" (constraint to function),
  change-log rows in [12](12_cp-sat.md) and [08](08_serial-batches.md). No new symbols ([notation](notation.md)
  unchanged).
- **Found:** two runs of the unchanged code differed in 7 `test_experiment*` tests from the second solve on. Cause:
  a lexicographic level without variables (a plain int, e.g. no tardiness terms) makes `expr <= value` the Python
  bool True, and `model.add(True)` adds a constant variable; the loop that hints the next level read `solver.value`
  of it, past the end of the response (OR-Tools does not check the index): a random hint value, so results with
  one seed could differ between runs. Affects every run with a lexicographic objective, e.g. the start plan of
  `experiment.run_one`; the size of the effect on earlier results is not measured (`test_same_seed_same_row` passed).
- **Open:** whether results in `results/` changed by the bug (rerun of a small configuration with and without the
  fix). Four lines of `cpsat.py` are still reached by no test (see Done), so the golden check does not cover them.
  Merge into `main`: the main checkout has uncommitted entries (143)–(145) above (142), so the top of this file
  conflicts. Thesis: §5 is implementation (no model change); the chapters in `../seipl27/Text` report no CP-SAT
  numbers yet (grep 2026-12-01), so the bug moved no written number, but results computed before `af74219` with a
  lexicographic objective must not go into it unchecked. Error path only: `_hinted_worker_time` now runs only with
  a calendar (before, a hint with an unknown worker raised also without one).

## 2026-12-01 (153) — Exploration of norm, phantoms and objective closed; main experiments next — uncommitted

- **Decided (user, 2026-12-01):** the exploration of release norm, phantoms and forecast has to end now, because it
  costs too much time. Next and highest priority is preparing the main experiments with CP-SAT and the GA. For every
  open thread:
  - **κ-sweep (147), Slurm job 238047:** it runs to the end. Rule fixed before the full results are seen: the policy
    with the fewest `acc_tardy_days`, averaged over both loads (85 %, 95 %) and the 3 seeds, sets the CP-SAT
    objective of the main experiments. If it is not clearly ahead of lex($\sum C_k$, overtime) of (149), that
    objective is taken instead. Limit: the (149) flow run is local, one seed, 5 measured days, so that comparison is
    rough.
  - **Norm runs (151), Slurm job 238413:** they run. Afterwards only the criterion of (151) is checked, yes or no,
    with no further exploration. If no: release "bind all", and the norm goes into the thesis as an explored variant.
  - **Phantoms (N6):** one arm in the main experiments, CP-SAT with phantoms next to CP-SAT without. It is judged by
    the broken promises (`acc_broken_promises`). The GA runs without phantoms.
- **Closed, not pursued** (thesis: as explored, with their reasons):
  - capacity signal (N7), see (150);
  - the open points of (146): repair against new plan, a term for early starts of unattended runs, the distribution
    over days and workers as an objective;
  - the open points of (149): more norm windows (4 days, no reserve), (N5) against (N7), a cascade guard, flow time
    with the norm. Only the measurement by acceptance stays (below).
- **Open:**
  - Evaluate jobs 238047 and 238413 by the rules above, once in. The results of 238413 lie in the cluster worktree
    `~/simulation/.worktrees/norm-crit` until copied back.
  - Whether `repair_overtime` enters the main experiments, see (152): a user decision, not exploration.
  - `experiment.measured` selects by release; with a norm it must select by acceptance (149). Needed only if the
    norm passes.
  - Thesis: (N5), (N6), (N7), (O9) and the trigger cascades of (149)/(152) as explored work;
    [33](33_order-release-interface.md) §6 gets the schöne-Welt result.

## 2026-12-01 (152) — Why the weighted (O9) runs replan more: replan cascades and `repair_overtime` — uncommitted

- **Decided (user, 2026-12-01):** check the hypothesis "κ_C packs the plan tight" on the plans of the kappa sweep (147),
  then test whether `repair_overtime=True` (math/05 §3) stops the cascades. No code changed.
- **Done:** diagnosis on the 7 finished runs of task 0 of Slurm job 238047 (`sw-kappa-daily-load85`), and 4 local
  test runs; scripts and results in `results/repair-overtime-test/` (`slack_diag.py`, `cascade_diag.py`,
  `tonight_diag.py`, `quick_diag.py`; `rot_test.py` patches `ReschedulingPolicy` with `repair_overtime=True` from
  outside, the arms `rot-off` / `rot-on`).
- **Found:**
  - Trigger kinds (Slurm runs): the extra complete reschedulings are `work_shift`, `night_loss` and `buffer_loss`;
    `arrival` (8) and `early_finish` (6-8) are the same in every run. Same seed 2: lexicographic 75, k5-0-1 207.
  - The κ_C hypothesis is not supported: the share of open operations without slack to the previous operation of
    their order is 48 % (lexicographic), 58-61 % (κ_C = 1), 57 % (κ_C = 0), 67 % (rule, fewest replans: 48). Slack
    approximated by the order chain (the nested instance was not rebuilt).
  - Replan cascades: the next complete rescheduling within 5 min follows 20/75 replans (lexicographic, seed 2) and
    115/207 (k5-0-1, seed 2); median time to the next one 40 vs 2 min. Before a quick one the plan has overtime on
    the same evening in 85-100 % of the cases, before a later one in 40-78 %; rule 0/6. The triggering repair itself
    is not in the plan log.
  - Local test (seed 2, 2 measured + 1 run-out day, 3 s per level, trigger 6 s, 3 workers, 4 runs in parallel):
    | policy | arm | reschedulings | within 5 min | measured tardy | overtime | buffer shortfall |
    |---|---|---|---|---|---|---|
    | cpsat | off | 33 | 3 | 8 | 6 | 1479 |
    | cpsat | on | 22 | 0 | 1 | 1372 | 2012 |
    | k5-0-1 | off | 46 | 5 | 5 | 79 | 989 |
    | k5-0-1 | on | 29 | 2 | 0 | 1725 | 2059 |
    With `repair_overtime` a third fewer reschedulings, far less tardiness, but about 20 times the realized overtime:
    a different policy, not a neutral fix. The shortened run shows few cascades already without it (3/33, 5/46), so
    it does not confirm the cascade mechanism of the Slurm runs.
- **Decided (user, 2026-12-01, later):** not `repair_overtime` ("kein Fan davon, dass der Repair die Überstunden
  plant"); instead a tolerance on planned overtime, tested on a small instance.
- **Done (tolerance):** `repair_plan(..., tolerance=...)` (`planners/repair.py`, `_calendar`): on a day with planned
  overtime of worker $z$ the window ends at $\min(e_{z,\nu} + \mathrm{tol}^{\mathrm{ot}}, h^{\mathrm{E}} +
  \overline{\mathrm{ot}})$, on a day without at $h^{\mathrm{E}}$; `ReschedulingPolicy.overtime_tolerance` (default 0,
  negative rejected), `PolicyConfig.overtime_tolerance` (None: 0, out of the digest when unset). math/05 §3 (Shares),
  notation ($\mathrm{tol}^{\mathrm{ot}}$). Tests: `tests/test_repair_calendar.py` (tolerance 0/20/25/30 on a hand
  chain, no overtime on a day without, window cap, negative rejected), `tests/test_experiment_schoene_welt.py`
  (`test_overtime_tolerance_in_the_policy`); 215 repair and rescheduling tests pass.
- **Found (tolerance, the shortened config above, arms `rot-off` rerun and `rot-tol30`):**
  | policy | arm | reschedulings | within 5 min | measured tardy | overtime | buffer shortfall |
  |---|---|---|---|---|---|---|
  | cpsat | off | 30 | 1 | 7 | 165 | 2163 |
  | cpsat | tol 30 | 28 | 1 | 8 | 53 | 257 |
  | k5-0-1 | off | 45 | 3 | 7 | 191 | 353 |
  | k5-0-1 | tol 30 | 38 | 4 | 4 | 759 | 1299 |
  Inconclusive: the same `off` arm twice gives 33/30 and 46/45 reschedulings, overtime 6/165 and 79/191, shortfall
  1479/2163 and 989/353 (wall-limited CP-SAT calls at 3 s under 4 parallel runs); the shortened config has almost
  no cascades (1-4), so it cannot show their removal.
- **Found (tolerance, full sweep configuration, user 2026-12-02 "Lokal"):** `results/repair-overtime-test/full_test.py`,
  seed 2, 6 CP-SAT workers, the two arms of a policy side by side on the laptop (12 cores), folders `full-tol0`,
  `full-tol30`:
  | policy | tol | reschedulings | within 5 min | tardy | tardy days | overtime | buffer shortfall | broken promises |
  |---|---|---|---|---|---|---|---|---|
  | cpsat | 0 | 67 | 16 | 11 | 43 | 470 | 2166 | 5 |
  | cpsat | 30 | 47 | 3 | 12 | 53 | 930 | 864 | 12 |
  | k5-0-1 | 0 | 74 | 16 | 10 | 35 | 296 | 1824 | 10 |
  | k5-0-1 | 30 | 43 | 2 | 8 | 19 | 941 | 0 | 4 |
  The cascades almost vanish (16 to 3 and 2) and the reschedulings fall by 30-42 %; the realized overtime doubles to
  triples; tardiness mixed (cpsat worse, k5-0-1 better); buffer shortfall down. One seed per arm, and the noise is
  large: the same k5-0-1 seed 2 without tolerance had 207 reschedulings on the cluster (8 workers, alone per node)
  and 74 here. Supports the cascade mechanism; the effect on tardiness and overtime is not settled.
  Correction (2026-12-02): in this table "tardy" counts the 12 measured orders (`measured_tardy`), "tardy days" all
  36 orders (`tardy_days`); the table below keeps the two apart.
- **Found (tolerance 15, seeds 1-3, user 2026-12-02 "Ja, nachrechen und Toleranz auf 15 min stellen"):** same setup
  (`full_test.py <policy> <tol> <seed>`, the tol-0 and tol-15 arms of a seed side by side), folders `full-tol0`,
  `full-tol15`. Tardy and tardy days: measured orders (12) / all orders (36); overtime and the cascade count
  (`cascade_diag.py`: next replan within 5 min) over the whole run:
  | policy | seed | tol | reschedulings | within 5 min | tardy | tardy days | total tardiness | overtime | buffer shortfall | broken promises |
  |---|---|---|---|---|---|---|---|---|---|---|
  | cpsat | 1 | 0 | 118 | 55 | 11 / 26 | 33 / 59 | 64492 | 320 | 2120 | 11 |
  | cpsat | 1 | 15 | 56 | 6 | 11 / 28 | 21 / 39 | 40680 | 1069 | 1307 | 11 |
  | cpsat | 2 | 0 | 67 | 16 | 11 / 27 | 21 / 43 | 50821 | 470 | 2166 | 5 |
  | cpsat | 2 | 15 | 43 | 5 | 8 / 22 | 12 / 26 | 30661 | 1176 | 2045 | 7 |
  | cpsat | 2 | 30 | 47 | 3 | 12 / 28 | 29 / 53 | 71522 | 930 | 864 | 12 |
  | cpsat | 3 | 0 | 62 | 14 | 12 / 35 | 37 / 84 | 99288 | 468 | 774 | 10 |
  | cpsat | 3 | 15 | 38 | 4 | 10 / 24 | 14 / 32 | 38358 | 1197 | 2499 | 2 |
  | k5-0-1 | 1 | 0 | 69 | 10 | 11 / 19 | 17 / 31 | 28835 | 102 | 2642 | 6 |
  | k5-0-1 | 1 | 15 | 57 | 7 | 10 / 16 | 14 / 20 | 22512 | 1457 | 1571 | 11 |
  | k5-0-1 | 2 | 0 | 74 | 16 | 10 / 24 | 17 / 35 | 30491 | 296 | 1824 | 10 |
  | k5-0-1 | 2 | 15 | 46 | 3 | 3 / 3 | 3 / 3 | 899 | 1546 | 438 | 4 |
  | k5-0-1 | 2 | 30 | 43 | 2 | 8 / 16 | 11 / 19 | 7421 | 941 | 0 | 4 |
  | k5-0-1 | 3 | 0 | 91 | 22 | 9 / 15 | 19 / 25 | 22183 | 120 | 1047 | 10 |
  | k5-0-1 | 3 | 15 | 49 | 7 | 1 / 3 | 1 / 3 | 403 | 1161 | 4260 | 5 |
  In all six seed pairs tolerance 15 lowers the reschedulings (by 17-53 %), the cascades (by 30-89 %), the tardy days
  and the total tardiness (by 22-98 %), and raises the realized overtime (2.3-14 times, to 1069-1546 min over the
  run). Buffer shortfall and broken promises are mixed. Tolerance 15 beats 30 on seed 2 for both policies, but one
  seed per arm cannot rank 15 against 30. The same direction in 6 of 6 pairs is the strongest finding; the size of
  the effect is not reliable (laptop runs two at a time, wall-limited CP-SAT calls, identical runs differ widely, see
  above). Reading, not yet checked on the plans: the cascades cost tardiness, and ending them is bought with overtime.
  The repair adds at most 15 min per worker and day, so most of the extra overtime is overtime CP-SAT planned that
  is now worked; without the tolerance the slipped evening share moves to the morning and the planned overtime is
  dropped by the next replan instead of worked.
- **Open:** whether tolerance 15 becomes the setting of the main experiments (user; the code default stays 0, a
  policy sets it with `overtime_tolerance`); whether the higher overtime is acceptable against the lower tardiness;
  more seeds before the tolerance enters the main experiments; whether `repair_overtime` belongs into the
  experiments stays no (user). The kappa sweep numbers (147) compare the replan counts under this effect.

## 2026-12-01 (151) — Decision criterion for the release norm (N5) and its Slurm runs — uncommitted

- **Decided (user, 2026-12-01, session "N1 Kapazitätssignal"; fixed before any further result is looked at):**
  - Candidate: norm 3 working days + reserve (arm `norm3` of (149)) against bind all (`none`), nothing else.
  - Measurement: paired (same scenario per seed), seeds 1-5, policies `rule` and `cpsat-phantoms`,
    `sw-daily-load95`, 5 measured + 2 run-out days, over the orders accepted on the measured days (`by_acceptance`).
    All 20 runs on abakus21/22 (one machine type per table); the local seed-3 runs of (149) are not mixed in.
  - Main metric: `acc_tardy_days` (the count of tardy orders saturates at load 95 %: 20 of 20 for CP-SAT in (149)).
  - The norm enters the main experiments only if all four hold:
    1. the main metric falls by at least 15 % on the mean over the seeds, for both policies (15 %: clearly above
       CP-SAT's run-to-run spread, about 7 % in (144)/(149));
    2. it is lower in at least 4 of the 5 seeds, for both policies;
    3. guard: `acc_broken_promises` does not rise on the mean;
    4. guard: `acc_max_pool_time` stays at most 2 working days in every run (else the waiting only moves from the
       shop into the pool; the seed-3 runs of (149) had 4-5 days and would fail it).
  - Otherwise: release "bind all" in the main experiments; the norm goes into the thesis as an explored variant.
  - The 15 % and the 2 days are a proposal of the session, accepted by the user; not derived.
- **Done:**
  - `results/norm-crit/run.py`: copy of `results/norm-sw/run.py` (that folder belongs to the (149) session), arms
    limited to `norm3` and `none`, the code otherwise the same; no source file changed.
  - `results/norm-crit/slurm.sh`: array 0-3 on abakus21/22, 8 CPUs per task, `--time=12:00:00`; task t runs the runs
    t, t+4, ... (CP-SAT first: 3, 3, 2, 2 CP-SAT runs per task), skips a run whose row file exists, writes one log per
    run next to the results. `DRY=1` lists the runs without running them.
  - Checked locally: the dry listing of all four tasks (20 runs, each once); `rule` with `none` and `norm3`, 1 + 1
    days, seed 1, both write their row (outputs deleted afterwards, so the cluster does not skip them).
- **Review (second model, Sonnet, 2026-12-01):** no blocker apart from the missing commit; resources as the reviewed
  `scripts/slurm-array.sh` (4 x 8 cores, 12 h against about 5.2 h worst case per task on laptop times), writes only
  in `results/norm-crit/`, no two tasks share a file, the configuration is the decided one. Fixed after it: the row
  is written atomically (temp file and rename), `DRY=1` no longer touches the logs. Kept as known limits: the skip
  ignores the commit (delete the rows before a rerun on a new commit), no claim files (check `squeue` before a
  resubmit), runtime on abakus21/22 not measured.
- **Submitted (2026-12-01):** commit `896984f`; on the cluster in its own worktree
  `~/simulation/.worktrees/norm-crit` (own `.venv`), because job 238047 of the session "Experimente Slurm" runs from
  `~/simulation` at 62abc4d and its pending tasks must not see a new checkout (second-model review of the exact
  commands: clean). Dry listing on the login node as locally. Job 238413, array 0-3, pending behind 238047. Results
  stay in the worktree's `results/norm-crit/` until copied to the laptop; do not remove the worktree before.
- **Resubmitted (2026-12-02):** Abaki allocates whole nodes (`SelectType=select/linear`: job 238047_3 asked for
  cpu=8 and holds cpu=32), so 238413 would have run one task per node on 8 of 16 cores; cancelled while pending.
  User: every allocated node is used in full. `slurm.sh` now: array 0-2, `--cpus-per-task=32`; tasks 0 and 1 run two
  lanes at once, each pinned by `taskset` to 8 physical cores with both threads (from `lscpu -p=CPU,CORE`), and check
  with `nproc` that the cpuset allows the whole mask (taskset intersects silently: `taskset -c 0,1,99 nproc` gives 2);
  task 2 runs `norm3-cpsat-phantoms-1` once more alone on a node (`RUN_SUFFIX=-solo` in `run.py`) to measure what the
  neighbour lane costs CP-SAT (one pair; confounded by CP-SAT's run-to-run spread and possibly another node). Second
  review: the bash is correct; its fixes (log dir, cpuset check, no `--hint=nomultithread`) are in. Finding sent to the
  session "Experimente Slurm" (its `scripts/slurm.md` and `slurm-array.sh` assume two tasks per node).
- **Open:** copy the results back; compare the solo run with its paired twin; after the runs, evaluate the criterion in
  `results/norm-crit/` (no table script yet).

## 2026-12-01 (150) — Capacity signal (N7) closed: explored, not pursued — uncommitted

- **Decided (user, 2026-12-01, session "N1 Kapazitätssignal"):** stop the work on the release side; (N7) is closed as
  explored, not pursued. No reserve alignment. The phantoms (N6) stay relevant for realistic completion dates
  (Fidentis). The free mill and print capacity for nesting is taken as planner-independent (aggregate, as (N5)).
- **Done:** math/33 header, (N7) status, §6 "closed" bullet with the reasons, change log. No code change; `source`
  `"plan"` in `ReleaseNorm` and `Nesting._signal` with their tests stay (default `"wip"`, the (N5) path unchanged).
- **Found (reasons, see (148)):** the reserve with phantoms depends on the truncation of (N6) (window end from the
  last call, whole days dropped in a loaded shop: 0-2060 against 5040 min), so the two arms were not comparable;
  each fix exposed a further coupling; no measured gain (smoke runs, 1 seed, 1 measured day).
- **Open:** fix beforehand the criterion by which the (N5) runs (entry (149)) decide whether a release norm enters the
  main experiments, else release "bind all"; judge phantoms by the promises (`acc_broken_promises`), not by the
  release; thesis: (N7) as an explored approach with its reasons (modeling chapter, order release).

## 2026-12-01 (149) — Release norm (N5) in the schöne Welt, sw-daily-load95 — uncommitted

**Decided (user, 2026-11-30 and 2026-12-01; answers in `results/norm-sw/decisions.md`):**
- Norm (N5) with window 2 working days and the reserve of the forecast (4 orders of 5 a day). After the smoke test
  the user added the looser 3 days + reserve.
- Held-back orders keep their due date from acceptance (as `Nesting` does). The measured orders are those
  accepted on the measured days. Lead time and pool time count from acceptance.
- Scenario `sw-daily-load95`, seed 3, 5 measured + 2 run-out days; policies `rule` and `cpsat-phantoms`. A no-norm
  reference was rerun with the same runner, because the short runs of (144) kept no schedule or instance.
- Boundary planner/nesting (user question, answered from [33](33_order-release-interface.md) §1): nesting is the
  release function above the planner. The planner's only output to it is the capacity signal (N1). Nesting in the
  experiments is the fixed stand-in (N4).
- The conflict with (124) (the same norm for every planner): keep both as variants. (N5) is the planner-independent
  reference; (N1) from each planner's own plan was built in its own session, see (148).

**Done:**
- `results/norm-sw/run.py` builds the norm variants by `model_copy` on the loaded `ExperimentConfig`. No source file
  changed. `run_one` accepts a norm together with `days` unchanged.
- Norm parameters:
  - $\overline{\mathrm{cap}} = 1500$: `average_daily_capacity(cal, 180, machines=2, overtime=False)`, with the night
    run $(160 + 200)/2$ of a 4 × 5 day, as in (118) and (122).
  - $\hat\psi = 315$: `default_order_load`, 5 telescopes nested alone.
  - `quota_size` 5: the telescopes per default order in `Nesting.budget`. Left at its default of 4, the budget in
    telescopes would be 20 % too small.
- The runner patches `execute`, `_reschedule`, `stable_planner` and `Nesting.bind`. It streams the reschedulings
  and the nesting decisions as JSONL, and measures by acceptance day (`by_acceptance`).
- `results/norm-sw/table.py` writes `table.md`. There, "held" means a pool time above 240 min, the normal wait from
  acceptance at 08:00 to nesting at 12:00.

**Found** (orders accepted on the 5 measured days, one seed):

| policy | release | tardy | tardy days | lead time [d] | broken promises | overtime [min] | held | mean / max pool [d] | replans |
|---|---|---|---|---|---|---|---|---|---|
| rule | bind all | 17 | 57 | 9.24 | 18 | 451 | 0 | 0.17 / 0.17 | 80 |
| rule | 2 d + reserve | 19 | 70 | 10.37 | 15 | 242 | 20 | 4.22 / 5.17 | 53 |
| rule | 3 d + reserve | 17 | 42 | 7.95 | 20 | 540 | 11 | 1.57 / 4.17 | 72 |
| cpsat-phantoms | bind all | 20 | 95 | 11.69 | 20 | 447 | 0 | 0.17 / 0.17 | 87 |
| cpsat-phantoms | 2 d + reserve | 20 | 102 | 13.07 | 20 | 179 | 20 | 4.57 / 5.17 | 95 |
| cpsat-phantoms | 3 d + reserve | 20 | 69 | 9.96 | 20 | 383 | 12 | 1.97 / 5.17 | 166 |

- **2 days + reserve is too tight.** The budget $3000 - 1260 - \mathrm{wip}$ is about 1000 min (16 telescopes, 3
  orders) at $\mathrm{wip} \approx 700$. The norm releases below the arrival rate, already in the warm-up. The pool
  grows, and release then comes mostly from the timing rule. The rule gets worse (57 → 70 tardy days). CP-SAT stays
  about unchanged: 95 → 102 lies within its run-to-run spread (95 here against 89 in (144); wall clock with 8 threads,
  not reproducible, (124)). Overtime halves for both: the waiting moves from the shop to the pool.
- **3 days + reserve shortens tardiness and lead time for both policies:**
  - rule: 57 → 42 tardy days, lead time 9.24 → 7.95 days;
  - cpsat-phantoms: 95 → 69 tardy days, lead time 11.69 → 9.96 days.
  - The number of tardy orders stays the same (17, 20).
- **The rule stays better than CP-SAT with phantoms in every arm** (42 against 69 tardy days with 3 d + reserve). The
  hypothesis of (144) holds only partly: the norm removes part of CP-SAT's loss, but not the gap. That fits (146):
  CP-SAT leaves capacity idle.
- **Measuring by release misleads with a norm.** `experiment.measured` selects the orders by release, so held
  orders fall out of the window. Example, rule with 2 d + reserve:
  - by release: 13 orders, 11 tardy, 18 tardy days;
  - by acceptance: 20 orders, 19 tardy, 70 tardy days.
- **Cost:** cpsat-phantoms with 3 d + reserve needed 166 reschedulings (93 min) against 87 (61 min). Almost all
  extra calls are triggers (`work_shift` 135, `night_loss` 137 against 69 and 65).
- **Limits:**
  - One seed, so not significant.
  - The arms ran on three code states (`5298a3a+dirty`, `26ff914+dirty`, `62abc4d+dirty`). Checked by diff:
    - `planners/cpsat.py` and `control/rescheduling.py` are unchanged.
    - In `experiment.py` the triggered budget `limit / len(short.levels)` still gives limit / 2 with the stability
      rule. (O9) applies only with `kappa`, (N7) only with `source="plan"`.
    - The (145) hint fix was already in the bind-all CP-SAT run: 1 FALLBACK there, against 12 in (144).
    - Only the dirty state before 26ff914 cannot be diffed exactly.
  - The (N7) smoke runs of the other session (`results/n1-sw/`, 12:24–12:49) ran at the same time as
    cpsat-phantoms with 2 d + reserve (12:15–13:20). CPU contention weakens that arm's wall-limited CP-SAT calls.
  - cpsat-phantoms with 3 d + reserve doubled the triggers. The cause is not separated: the run itself, or load on
    the laptop.
  - Lead times are in calendar days.
  - The norm counts the WIP at nominal durations, while the run realizes about × 1.22 at load 95, the same bias as
    the planner.

**Follow-up (user questions, 2026-12-01):**

- **Trigger cascades.** The extra reschedulings are cascades, not extra disturbances. Measured as reschedulings
  less than 30 min after the previous one:

  | arm | quick / all |
  |---|---|
  | cpsat-phantoms, 3 d + reserve | 101 / 166 |
  | cpsat-phantoms, bind all | 31 / 87 |
  | rule | 19 / 80 |

  Mechanism, from `norm3-cpsat-phantoms-3-decisions.jsonl`, day 9, $t = 13177$–$13198$, 11 complete reschedulings
  in 21 minutes:
  1. A running operation overruns minute by minute. Each repair then shifts the plan by 1 min.
  2. Once the delay crosses a boundary (shift end, break window, a worker share that no longer fits), the shift
     repair moves whole chains by up to 3990 min with a 160 min night loss. The repair keeps the order per machine
     and worker, so one missed slot drags the chain.
  3. `work_shift` and `night_loss` fire. The short call (real tardiness, promises; no buffer level) plans with zero
     margin again.
  4. The next overrun minute tips it again.

  Why this arm cascades more is not separated.
- **CP-SAT status** (complete reschedulings, OPTIMAL / all):

  | arm | arrival | triggered | wall-limited triggered | FALLBACK |
  |---|---|---|---|---|
  | bind all | 3 / 11 | 16 / 76 | 60 | 1 |
  | 2 d + reserve | 3 / 14 | 42 / 81 | 39 | 0 |
  | 3 d + reserve | 2 / 14 | 38 / 152 | 114 | 0 |

- **Flow time** (user: lex(sum C_k, overtime), triggered calls too, cpsat-phantoms, bind all; arm `flow` of
  `results/norm-sw/run.py`). It patches `ex.phantom_objective` and `ex.lexicographic`, with no source change.
  Phantoms count in $\sum C_k$; promises are still made and measured, but are no level.
  - Tardiness: 20 of 20 tardy (unchanged), 57 tardy days against 95 with the lexicographic objective, equal to the
    rule (57).
  - Lead time 9.32 days against 11.69; broken promises 13 against 20; overtime 141 min against 447, the lowest of
    all arms.
  - Solver: no call OPTIMAL (80 triggered, all at the wall limit). Cascades 34 of 91, so no damping.
  - Reading (own): a level that rewards finishing early helps CP-SAT more than the norm. This fits (146)/(147),
    which say nothing rewarded early work.
  - The rule with 3 d + reserve (42) stays the best arm. One seed.

**Open:**
- **For the session "Experimente Slurm":** `experiment.measured` should select by acceptance as soon as a norm is
  used.
- More seeds with 3 d + reserve. Possibly 4 days or a window without a reserve.
- The comparison (N5) against (N7) from (148) on the same arms.
- Flow time with the 3 d + reserve norm and with more seeds; a cascade guard (a minimum time between triggered
  calls, or slack in the short objective).
- The supervisor point of (144), whether the schöne-Welt runs release with a norm: suggest 3 d + reserve.
- [33](33_order-release-interface.md) §6 "Parametrization of the norm" should get the schöne-Welt result.

---

## 2026-12-01 (148) — Capacity signal (N1) from the plan as release variant (N7) — uncommitted

- **Decided (user, 2026-12-01, session "N1 Kapazitätssignal"):** (N1) becomes rule (N7) of math/33, a variant next
  to the norm (N5). Window $n^{\mathrm{win}} = 5$ working days, one sum (user: the goal is to finish an order in 5
  days; the 2 days came from the norm). Reserve with phantoms: what the phantoms of the nesting days after $\gamma$
  occupy in the window; today's phantoms do not count (replaced by the orders bound now). Without phantoms: the
  forecast of every nesting day in the window times $\hat\psi$ (4 days $\times$ 4 orders $\times$ 315 min). Printer:
  a yes/no gap of one default print run before the next nesting (user chose it over leaving the printer out); no
  gap: budget 0, only the timing rule binds. Nesting consumes the budget by (N4) unchanged. Nominal durations, the
  bias at load 95 % documented, not corrected. One line in `phantoms.py` hands the phantom planner to nesting (user
  approved; the hint handling is untouched). Smoke tests with `rule` and `rule` inside the phantom planner;
  `cpsat-phantoms` only after the (N5) runs (CPU).
- **Done:**
  - `arrival_generator.ReleaseNorm`: `source` (`"wip"` | `"plan"`), `printers`, `print_run`, validation, left out of
    the dump at `"wip"` (hashes of the (N5) configurations unchanged).
  - `control.nesting.Nesting._signal`, called by `Nesting.budget` for `"plan"`; `Nesting.phantom_planner`;
    `control.phantoms.phantom_planner` sets it (one line).
  - Tests: `tests/test_nesting.py` +11 (signal by hand: 5.76 of 12 telescopes; no print gap: 0; a gap only at night: 0; with phantoms:
    8.32 of 14.56; the norm serializes as before; four negative; a run on the dental example, every order by its
    due date, tight capacity: some held back), `tests/test_phantoms.py` +1. `test_nesting`, `test_phantoms`, `test_release`: 70 passed. The (N5)
    tests (budget by hand, bind all equals the static arrivals) pass unchanged.
  - Runner `results/n1-sw/run.py` (copy of `results/norm-sw/run.py`, arm `n1`, policy `rule-phantoms`).
  - math/33 (N7), §5, §6, change log; math/notation.md: $M^{\mathrm{gate}}$, $M^{\mathrm{prt}}$,
    $\mathrm{win}_\gamma$, $p^{\mathrm{prt}}$, $O^{\mathrm{ph}}_{>\gamma}$.
- **Found (smoke, `sw-daily-load95`, seed 3, 1 measured + 1 run-out day; $\overline{\mathrm{cap}} = 1500$,
  $\hat\psi = 315$, $p^{\mathrm{prt}} = 111$):**
  - `rule`: budget 13-25 telescopes against a capacity of 39, binds about 3 of 4 orders a day, the pool grows to 9;
    accepted on the measured day: 4 orders, 3 tardy (5 days), lead time 8148 min, mean pool time 2040 min.
  - `rule-phantoms`: the later phantoms hold 0-2060 min of the window (1690, 1175, 2055, 2060, 680, 0),
    capacity 86-119 telescopes, every order is bound at once; 4 orders, 2 tardy (2 days), lead time 5773 min,
    pool time 240 min.
  - Why the reserves differ (logged per nesting): both leave out today's nesting (its phantom block, 1010-1175
    min, is what the orders bound now replace; user: correct), so that is not a cause. The truncation "loaded" leaves out whole phantom days whose forming operations start after $t^{\mathrm{cut}}$
    (at 3120 only two phantom days in the plan of 1680, at 11760 only today's); and the phantom planner cuts at 5
    working days from its last call, the signal window counts from $\gamma$. Not a bug of (N7); one seed, one
    measured day: no conclusion on the policies.
  - Wider tests: `tests/test_experiment.py`, `test_experiment_schoene_welt.py`, `test_arrival_generator.py` 85
    passed; the run test of (N7) now asserts that the signal holds orders back (tight capacity).
- **Follow-up (user, same day):** the print gap must start within a shift: `gap` now takes the first start in
  $[h^{\mathrm{S}}, h^{\mathrm{E}})$ of a working day (`calendar.shift_window`, no overtime, setup as one minute);
  test `test_signal_print_gap_must_start_in_a_shift`. The smoke rows above are from before this fix. The reserve
  alignment is to be discussed first (user).
- **Open:** align the two reserves or not (user, discuss first); `cpsat-phantoms` with (N7) after the (N5) runs; seeds and days
  of a real comparison; `ExperimentConfig` has no own check for (N7) (it is a `ReleaseNorm`, so the hindsight check
  covers it).

## 2026-12-01 (147) — Weight sweep of (O9) in the experiment runner — uncommitted

- **Decided (user, through the other session):** a weight sweep of the weighted last level (O9) of math/06 on
  Slurm, 3 seeds only; grid $\kappa_O \in \{1, 5, 25\}$, $\kappa_S \in \{0, 2\}$, $\kappa_C \in \{0, 1\}$
  without $\kappa_S = \kappa_C = 0$ (9 variants), plus the lexicographic CP-SAT objective and the rule; plain
  CP-SAT with the stability rule and triggered CP-SAT calls, no phantoms; sw-daily-load85/95 with 3 measured days
  and 1 runout day, 10 s per CP-SAT level. The hint completion stays outside the call budget (user, 2026-12-01).
  Every call gets the same wall clock (user, after the review of the first commit 962075c found 40 s per full
  call for the lexicographic objective against 30 s for the weighted one): `PolicyConfig.time_limit`, the weighted
  policies 3 levels at $40/3$ s. Every Slurm submission is checked by a second model first (user, now in
  CLAUDE.md): no needless blocking of the university's nodes, no unusual commands or extra permissions.
- **Done:**
  - `experiment.py`: `PolicyConfig.kappa` (three integers $\ge 0$, at least one positive; needs scripted `days`;
    out of the digest while unset). With it the last levels become $f^{\mathrm{w}}$: plain
    $\operatorname{lex}(T, [T^{\mathrm{pr}}], f^{\mathrm{w}})$, with phantoms the phantom tardiness before
    $f^{\mathrm{w}}$, and the short calls $\operatorname{lex}(T, [T^{\mathrm{pr}}], f^{\mathrm{w}})$; the
    budget of a short CP-SAT call is split by its number of levels. New row column `measured_buffer_shortfall`
    (math/23 (M8'')); `PolicyConfig.time_limit` (CP-SAT seconds per level for one policy, planner `cpsat` only,
    out of the digest while unset); the realized schedule is written per run (`plans/<policy>-<seed>-realized.jsonl`) for later
    metrics such as mill hours in the first days.
  - `scripts/make_kappa_sweep_experiments.py` -> `experiments/sw-kappa-daily-load85.json`,
    `sw-kappa-daily-load95.json` (11 policies x 3 seeds each, 66 runs).
  - Tests (`tests/test_experiment_schoene_welt.py`): bad kappa rejected (three cases), kappa without scripted days
    rejected, a short run with kappa and triggered CP-SAT, digest differs from the lexicographic policy.
  - math/12 §7c, math/06 (O9) implementation note, math/23 (M8''), change logs.
- **Open:** submission on Slurm (not yet done); mill busy hours of the first 3 working days are to be computed from
  the realized schedules after the runs.

## 2026-12-01 (146) — Plan views of the short smoke runs; CP-SAT leaves capacity idle; weighted last level (O9) — uncommitted

**Decided (user):**
- The rule result is reliable (one seed, but the rule was never better than CP-SAT before): CP-SAT's loss has a cause.
- The schöne-Welt runs without a norm are an open point for the supervisor ((144)); a test of the norm runs in its own session ("Norm mit den Tagesvarianten").
- Slack matters most for rescheduling in an uncertain factory, the more so as it is a trigger.
- A weighted last level instead of the lexicographic tail, weights $(\kappa_O, \kappa_S, \kappa_C) = (5, 2, 1)$ for a first test.
- A weight sweep on a smaller instance, 3 seeds, computed on Slurm (the laptop is overloaded).

**Decided (own, reported):**
- The day views reuse `viz.shift_bars`; `Bar` gets the field `owner`, so that bars can be colored by carrier and order.

**Done:**
- `results/smoke-141/run.py` now writes the phantom part of every call (with workers), the realized plan and the final instance, under its own prefix. Short runs (5 + 2 days, sw-daily-load95, seed 3):
  - `viz-rule`;
  - `viz-cpsat-phantoms`, old hint;
  - `vizfix-cpsat-phantoms`, with the hint fix of (145);
  - `viz-cpsat`, no phantoms (counter-check).
- Plots in `results/smoke-141/fig/`:
  - `plot_plans.py`: realized plan, busy hours, planned margin, phantom plans, realized margin;
  - `plot_days.py`: a day matrix with 5 working days per image, and one image per call with 3 working days and the phantoms hatched, indexed in `calls.csv`.
- (O9) in `simulation.objectives`: `TOTAL_COMPLETION`, `weighted`, `weighted_tail`. [06](06_due-dates.md) §4, §5 and change log; [notation](notation.md) $\kappa_O, \kappa_S, \kappa_C, f^{\mathrm{w}}, \mathcal{K}^r$.
- Tests in `tests/test_worker_objective.py`: hand values, 4 negative tests of the weights, and the overtime trade-off on two orders (CP-SAT value = evaluated); 35 passed.
- The sweep was handed to the session "Experimente Slurm":
  - instance sw-daily-load95 and -load85, 3 measured days + 1 run-out day;
  - weights $\kappa_O \in \{1, 5, 25\}$, $\kappa_S \in \{0, 2\}$, $\kappa_C \in \{0, 1\}$, without $\kappa_S = \kappa_C = 0$;
  - plus the lexicographic objective and the rule;
  - plain CP-SAT, 10 s per level, 66 runs.

**Found:**

| run | tardy (of 20) | tardy days | broken promises | overtime | reschedulings | FALLBACK |
|---|---|---|---|---|---|---|
| rule | 17 | 57 | 18 | 451 | 80 | – |
| CP-SAT + phantoms, old hint | 20 | 85 | 18 | 284 | 95 | 12 |
| CP-SAT + phantoms, hint fix | 20 | 78 | 20 | 626 | 122 | 1 |
| CP-SAT, no phantoms | 20 | 88 | 20 | 608 | 129 | 3 |

The plain CP-SAT run shared the CPU with a run of the norm session from 11:13 on, so its numbers are distorted.

- **Not the phantoms:** without phantoms CP-SAT ends as badly. The phantoms do not help here either. In 27 of the 95 calls with the old hint there were none:
  - 12 FALLBACK;
  - 15 where truncation "loaded" dropped every phantom day, because the backlog pushes their print behind the window.
- **Nothing rewards early work:**
  - CP-SAT plans every order with a margin of about 0 h; under the rule the early cohorts get +50 to +90 h.
  - Up to day 10 the mills run 102 h with CP-SAT against 112 h with the rule. On days 1–3, mill1 runs 3–4.6 h a day with CP-SAT against 5–12.5 h with the rule.
  - Prints are bundled: none on day 1, over 11 h on days 2 and 15.
  - Unattended prints start late in the night (P3R1: set up at 16:42–17:05, print at 19:33; P5R1: set up Friday, printed Monday 03:16), since the removal falls on the next morning either way.
  - Phantoms use mill2 about 4 times as often as mill1, although both mills are eligible. My reading: with no reward for early work, the solver's search order decides [uncertain].
- **Why:**
  - 81 of 92 calls are triggered and run lex(real T, promises) only: no slack, no overtime.
  - In arrival calls the slack is the fifth of five levels of 30 s each (shortfall up to 6705 min).
  - With the hint fix, overtime grows from 284 to 626, since triggered calls set it freely.
- **No comparison:** `_reschedule` keeps the planner's plan without comparing it with the repaired one. The user suggests keeping the repair when it is better on the real orders.

**Open:**
- The sweep (Slurm session); the weights $\kappa$ are an own setting without a source [uncertain].
- Repair against the new plan, compared on the real orders (needs the objective from `run_one`).
- A term that rewards early starts of unattended runs (the late night print is not caught by $\sum C_k$).
- The distribution over days and workers as an objective (user: balance between flow time and a fair distribution).
- Thesis: sections that describe the objective of the rolling plan.

---

## 2026-11-30 (145) — Phantom hint without the phantoms of the last plan — uncommitted

- **Decided (user):** the phantom wrapper hints only the current plan of the real orders; the phantoms are placed by
  the hint completion (CP-SAT) or ranked last by the encoding (GA).
- **Done:** `control/phantoms.py` (`phantom_planner`: `inner(ci_all, snapshot, current)` instead of the current plan
  plus `planner.phantoms`; module docstring); test `test_the_hint_holds_the_real_orders_alone`
  (`tests/test_phantoms.py`, 19 passed); math/33 §3 item 5, §5 and change log.
- **Found:** in the short CP-SAT smoke run (protocol (144), sw-daily-load95, seed 3) all 12 FALLBACKs of the 81
  triggered calls had an INFEASIBLE hint completion, 48 of 81 had one. Cause, from the checker on the hint
  (scratchpad diagnosis, not kept): the shift repair moves only the real orders, the phantoms of the last plan
  kept their times, so the hint had machine (C9) and worker (C12) overlaps, each between a phantom and a real
  operation. With the real plan alone as hint the completion was OPTIMAL in all 3 FALLBACK cases tested (t = 6012,
  14635, 14833; levels [15, 17], [57, 57], [50, 39] instead of no plan) and in 3 early cases gave the same values as
  before. Repairing the combined plan (`repair_plan`) does not help: in 2 of 5 cases it raised "the orders per
  machine and worker contain a cycle" (the order is read from the overlapping start times), in 2 a phantom
  operation stayed inside a real run (C9), in 1 no overlap was left and the completion was still INFEASIBLE (not
  clarified; the diagnosis passed no breaks to the repair). The hint completion has its own time limit outside
  the call budget: a triggered call took about 31 s with a budget of 30 s (up to 45 s possible), while the GA
  gets exactly the budget.
- **Open:** the hint completion stays outside the call budget (user 2026-12-01: not counted in). The short smoke run again with the fix (FALLBACK count, tardiness). Arrival and nesting calls lose the
  warm start of the phantoms; effect not measured.

## 2026-11-30 (144) — Smoke runs of the new triggers; phantom due date before release — uncommitted

**Decided:** keep the triggers of (141) as they are for now (user); the time limit of triggered calls is set by the
session "Experimente Slurm" (143). Floor the moved phantom due date at the release (Claude, bug fix).

**Done:** smoke runs `results/smoke-141/run.py` on `sw-daily-load95`, seed 3, configs before (143). Fix in
`PhantomDay.truncated` (`src/simulation/control/phantoms.py`): $d^{\mathrm{ph}}_k$ is the first cutoff at or after
$\max(d_k - p^{\mathrm{tail}}_k, r_k)$ ([33](33_order-release-interface.md) §3 item 3). New test
`test_a_rest_longer_than_the_due_window_keeps_the_due_date_at_the_release`; `tests/test_phantoms.py` 18 passed.

**Found:**
- Rule: 189 complete reschedulings (29 arrival, 160 triggered; `work_shift` 150, `night_loss` 135,
  `buffer_loss` 48, `early_finish` 5), against 394 with `max_shift`. Measured: 78 of 80 orders tardy, 852 tardy
  days, 75 broken promises, overtime 773. The rule still collapses at 95 % (bias, [22](22_scenarios.md)).
  Wall time 108 min against 56 min before, with fewer reschedulings; not separated whether from CPU contention with
  the parallel CP-SAT run or from the cost of the trigger metrics at every repair.
- CP-SAT with phantoms: crashed after 237 min at $t = 25955$ (day ≈ 18) with V10 on a phantom order
  ("due date 24720 before release 26160"). With truncation "loaded" at 95 % the phantom waits behind the backlog,
  so the rest exceeds $d_k - r_k$. Up to the crash: 137 reschedulings (13 arrival, 124 triggered; `night_loss` 113,
  `work_shift` 108, `buffer_loss` 45, `early_finish` 2), ≈ 7 triggered per day, triggered calls at the 120 s wall
  limit. No final row.

- Short smoke run with the fix (user: run locally, shorter; `run.py <policy> 5 2`: 5 measured + 2 run-out days,
  configs of (143), files `results/smoke-141/short-*`): CP-SAT with phantoms 92 reschedulings (11 arrival, 81
  triggered), wall time 50 min (triggered calls 1613 s, arrival calls 974 s); 12 of the 81 triggered calls end as
  FALLBACK after ≈ 16 s (no plan within the short limit, so the rule plan of the real orders alone). Rule: 80
  reschedulings (11 arrival, 69 triggered), 6 min. Measured (20 orders, one seed): CP-SAT with phantoms 20 tardy,
  89 tardy days, 20 broken promises; rule 17 tardy, 57 tardy days, 18 broken promises. At 95 % with the bias the
  phantoms take capacity the real orders lack; one seed, not significant.

**Open:** **for the supervisor (user 2026-11-30):** the schöne-Welt runs release without a norm (nesting binds all,
`run_one`; set in the implementation of (140), not decided by the user). With a norm the backlog at 95 % would wait
before release instead of in the plan, where it competes with the phantoms; earlier runs (notebook 09): the norm
helps the rule and makes the GA worse. A test of the norm with the day variants runs in its own session.
Whether the short limit of triggered calls is too short for CP-SAT with phantoms (15 % FALLBACK; per the session
"Experimente Slurm" every FALLBACK has an infeasible hint, the hint is the cause); profile the trigger metrics if
the wall time stays doubled; Slurm runs with phantoms started on the old code must be restarted.

---

## 2026-11-30 (143) — Short reschedulings after disturbances, parallel GA, GA without generation limit — uncommitted

- **Decided (user):** a rescheduling triggered by a disturbance gets one wall-clock budget per call, the same for
  CP-SAT and the GA (30 s, after the smoke runs below; 60 s would have been allowed), with only the tardiness levels; nesting and
  arrival calls keep 30 s per level and every level. Both variants run as separate policies. The GA runs in
  parallel (master-slave, chosen after a measurement, with joblib) and stops at its time limit or after 20
  generations without improvement (patience 20, first guess) instead of a generation limit; in triggered calls also
  at value 0. Under disturbance only 10 seeds in `one_day` and `daily` (seeds 1 to 10, so `one_day` uses the first
  10 of its 20 variant days).
- **Done:**
  - `planners/ga.py`: `GaParams.workers` (master-slave ranking in joblib worker processes, only the values travel
    back), `warm_workers`, `GaResult.timed_out`; `wall_limited` of the GA planner now means "the time limit ended it".
  - `planners/by_trigger.py`: `by_trigger(planned, triggered)` by `Snapshot.triggers`.
  - `experiment.py`: `ExperimentConfig.trigger_time_limit`, `PolicyConfig.triggered` ("cpsat" or "ga"), both out
    of the hash while unset; the GA needs generations, patience or both; GA calls get `config.workers` processes;
    `_ga_start` reads `timed_out` (it compared with a generation limit that may now be None).
  - `scripts/make_schoene_welt_experiments.py`: GA policies with patience 20, no generation limit; under
    disturbance `trigger_time_limit` 30 and 10 seeds in `one_day` and `daily`, `cpsat` and `cpsat-phantoms` with `triggered: "cpsat"`, new `cpsat-ga` and
    `cpsat-phantoms-ga` with `triggered: "ga"`. `experiments/sw-*.json` regenerated (hashes changed).
  - `GaParams.target`: stop once the incumbent reaches it; 0 for the triggered GA calls (both levels are tardiness,
    so 0 is a lower bound).
  - `pyproject.toml`, `uv.lock`: joblib 1.6.0 (with cloudpickle 3.1.3).
  - `math/12_cp-sat.md` §7c, `math/14_genetic-algorithm.md` §3b, change logs.
  - Tests: parallel = serial result with a generation limit, `timed_out`, `workers` 0 rejected, the target stops
    after the seeding (`tests/test_ga.py`); planner choice by trigger (`tests/test_by_trigger.py`); triggered
    settings rejected,
    patience-only GA runs, the triggered planner runs only after disturbances, hash (`tests/test_experiment.py`).
- **Found:** the objectives hold lambdas and closures, so the standard `pickle` (spawn, forkserver) cannot send
  them; loky's cloudpickle can. On the laptop one decode costs 6 to 18 ms, a transfer to 8 workers 35 to 60 ms; 8
  workers gave 3.3 times the evaluations of the serial GA in 10 s (math/14 §3b). With the generation limit of 15 the
  GA ended long before CP-SAT's wall clock, so the old sw policies did not compare the two on the same time.
  Smoke runs of the other session (sw-daily-load95, seed 3, old configurations): the rule 160 triggered of 189
  complete reschedulings, 78 of 80 orders tardy; cpsat-phantoms until its crash at day 18 (protocol 144) about 7
  triggered calls a day, each at the old 120 s limit, FEASIBLE. Under 95 % load the value 0 is out of reach, so
  every triggered call uses its whole budget: about 200 per run, 1.7 h at 30 s.
- **Open:** the rule run took 108 min against 56 min before (other load on the laptop or the trigger metrics in
  every repair; not clarified). Speedup not measured on the cluster. The load85/95 configurations are not to be submitted yet (the
  robustness question for the supervisor, protocol (141)). Patience 20 is a guess.

## 2026-11-28 (142) — Slurm array script for 8 CPU threads per run — 5298a3a

- **Decided (user):** rebuild `scripts/slurm-array.sh` for the runs with 8 CP-SAT threads (138), for every policy
  (the start plan is CP-SAT in each).
- **Done:** `scripts/slurm-array.sh`: 4 array tasks, two per node, only `abakus21/22` (`--exclude=abakus11,abakus12`;
  `--nodelist` would demand both nodes for a one-node job), `--cpus-per-task=8 --hint=nomultithread`, no `--mem`,
  `--time=5-00:00:00 --time-min=1-00:00:00`; each task skips indices whose row file exists with the configuration's
  hash (any host), so a resubmit continues. `scripts/slurm.md` (node types, reservation, no `quota`, resubmit instead
  of rerun by index). Checked locally: syntax; the skip on a row with matching hash and the rerun on a stale hash.
- **Found:** `experiment task` does not skip finished runs, and `list --missing` counts only rows of the same host
  (abakus21 and 22 differ), so the skip lives in the script.
- **Open:** not yet run on the cluster: whether `--hint=nomultithread` gives 8 whole cores and whether `--time-min`
  fits a task before the reservation. The runs are split by index, not on demand: tasks with long runs end last.

## 2026-11-29 (141) — Triggers in working time, lost night runs, buffer trigger — 5298a3a

- **Decided (user):** under disturbance a trigger stays, but `max_shift` in calendar minutes overstates a move over
  the night (a few shift minutes count as ~15 h), while a run that loses its night really loses machine time; a
  trigger on tardiness alone is too weak (a shrinking buffer, or an early finish that the repair cannot use while an
  order is late). Triggered calls get less solver time on fewer levels (10–15 s; split by the session "Experimente
  Slurm"). The load target as a factory slower than the plan (planner on nominal durations) is a separate robustness
  experiment, to be discussed with the supervisor; it then also needs an undisturbed baseline ($\sigma = 0$, mean
  $\bar\varepsilon$).
- **Done:** `ReschedulingPolicy(max_work_shift, max_night_loss)` with $\Delta S^{\mathrm{wk}}$, $\Delta S^{\mathrm{off}}$
  ([05](05_rescheduling-frozen-part.md) §3), `calendar.working_minutes`; `PolicyConfig.max_work_shift`,
  `max_night_loss`, `early_finish`, `max_buffer_loss` ($\Delta B$: one-sided, per order still on time; replaces a first version on the summed shortfall of (O7), which would fire almost always: sum over the orders, both directions, drop at a missed cutoff; user), left out of
  the hash while unset. `scripts/make_schoene_welt_experiments.py`: under disturbance `max_work_shift` 120,
  `max_night_loss` 60, `early_finish` 30, `max_buffer_loss` 60 instead of `max_shift` 120 (first guesses);
  `experiments/sw-*.json` regenerated. `Snapshot.triggers` (the REPLAN triggers, set by the rescheduling) so a planner can shorten a triggered call (asked by the session "Experimente Slurm", which builds the split). Tests `tests/test_working_triggers.py` (12, by hand, negative tests). Smoke runs with the new triggers started and stopped (user, laptop off). Notation.
- **Found:** the planner plans with the nominal durations, the factory under `load_target` with mean
  $\bar\varepsilon > 1$: the plan is biased, which drives triggers and broken promises (smoke run of (140): 80 of 80).
- **Open:** the configurations `sw-*-load85/95` still have this bias, i.e. they are the robustness variant; whether
  the load target stays so, or the planner gets the known mean (scaled durations); the thresholds; a smoke run with
  the new triggers.

## 2026-11-28 (140) — Schöne-Welt experiments for Slurm: day scenarios, target load, phantoms and stability in the runner — 5298a3a

- **Decided (user):** experiments on the Slurm nodes with the scenarios (1) constant schöne Welt, (2) one deviating
  day (20 seeds averaging to the schöne Welt), (3) every day a variant (20 seeds), (4) new: load peak (one week 5
  instead of 4 orders a day, the phantoms' forecast stays 4); each without disturbances and with a target
  utilization of 85 % and 95 % through the mean duration factor; policies CP-SAT and the GA, each plain and with
  phantoms (loaded), and SPT + ECT, all with the stability rule; seeds 5 (scenarios 1, 4) and 20 (2, 3).
  Coordinated with the session "Experimente Slurm" (time limits by trigger, `slurm-array.sh` stay there).
- **Done:** `experiment.Days` and `ExperimentConfig.days` (nesting binds all; objective of the rolling plan
  lex(real T, [promises], [phantom T], overtime, cutoff buffer)), `load_target`, `base_load`;
  `PolicyConfig.phantoms`, `stable`; row columns `measured_orders`, `measured_tardy`, `measured_tardy_days`,
  `measured_lead_time`, `measured_broken_promises`; the hash leaves every new field out while unset.
  `sample_scenario(mean=)`. `scripts/make_schoene_welt_experiments.py` writes 12 files `experiments/sw-*.json`
  (750 runs; buffer 480, 30 s per CP-SAT level and GA call, 8 threads, deterministic limit 300 so the wall clock
  decides, GA 15 generations, under disturbance also `max_shift` 120). Docs: [07](07_order-arrivals.md) §3b,
  [22](22_scenarios.md) §3, notation ($\bar\varepsilon$, $U^{\mathrm{tgt}}$, $U^{0}$), [05](05_rescheduling-frozen-part.md)
  §3. Tests `tests/test_experiment_schoene_welt.py` (9).
- **Found:** the frozen horizon of (137) was not robust under disturbances (smoke run `sw-daily-load95`, rule):
  the current plan is not repaired at an arrival, so fixed operations could start before an overrunning
  predecessor ended, a run's removal could not fit before the next fixed operation on its mill (C9), and a fixed
  break could clash with an overrunning share or a dropped break leave no room in its window (C14). Fixed in
  `control.stability` (fit to the snapshot, per machine a prefix, breaks only if they fit). A rule run under 95 %
  load takes more than 10 minutes (every repair trigger is a complete rescheduling); CP-SAT runs with phantoms will
  take well over an hour.
- **Open:** the smoke runs of CP-SAT and the GA at full size; the run times per policy before submitting; the
  time-limit split by trigger (Slurm session); whether `max_shift` 120 is the right trigger under disturbance.

## 2026-11-28 (139) — Change budget removed; the frozen horizon keeps the breaks too — 5298a3a

- **Decided (user):** remove the stability check $\kappa$ (change budget) from [05](05_rescheduling-frozen-part.md),
  CP-SAT and the GA; the breaks in the frozen horizon are fixed too, where possible; a test that the fixed operations
  keep their workers. Own: MCTS shares the GA's rank and loses the budget as well; the MES bridge's
  `policy.change_budget` goes with it (`mes_bridge/CHANGELOG.md`).
- **Done:** `control.rescheduling`: no `change_budget`, `_reschedule` always takes the planner's plan (decision key
  `accepted` gone, `changed_assignments` kept); `metrics`: `accepted_reschedulings` gone. `cpsat.solve` without
  `reference`, `change_budget`; `cpsat_planner`, `ga_planner`, `solve_ga`, `mcts_planner`, `solve_mcts` without
  `change_budget`; `ga.budget_excess` and `over_budget` gone (the GA's rank is the objective value). Scripts
  `ga_vs_cpsat.py`, `ga_population.py`. `Snapshot.planned_breaks` (the repaired plan's breaks not started, set by
  `_reschedule`, ignored by the planners); `with_frozen_horizon` keeps those before `until` as taken (C7$^b$).
  Tests: the budget tests removed (`test_cpsat`, `test_ga`, `test_mcts`, `test_arrivals`, `test_rescheduling`; the
  CP-SAT budget table kept as `test_cpsat_rescheduling_repairs_a_weak_plan` with 14); `tests/test_stability.py`:
  workers and breaks kept by the rule and CP-SAT. Docs: [05](05_rescheduling-frozen-part.md) §3 (acceptance,
  C7$^h$ with breaks), §5, §6, sources, change log; [12](12_cp-sat.md), [14](14_genetic-algorithm.md),
  [15](15_mcts.md), [07](07_order-arrivals.md), [23](23_metrics.md), README, notation ($\kappa$, $\chi$ marked
  removed); results with $\kappa$ kept and marked historical.
- **Found:** the planner interface has no breaks of the current plan, so the frozen horizon could not see them;
  they now travel in the snapshot (`planned_breaks`), which the bridge leaves empty (its horizon keeps no breaks).
- **Open:** the experiment CSVs of `experiments/results/` still have `accepted_reschedulings` (old rows; new rows
  lack it). Thesis: no section on the change budget found (`grep` over `../seipl27/**/*.tex`).

## 2026-11-28 (138) — Several CP-SAT threads in the experiments, for the Slurm runs — 03fd1fa

- **Decided (user):** CP-SAT runs with several threads in the experiments so that it finds useful plans in a
  realistic time; the tables average over more seeds instead of repeating a seed. 8 threads (recommended: the
  smallest count that starts the full parallel portfolio according to the OR-Tools documentation; on `abakus21/22`,
  16 physical cores each, two runs per node).
- **Done:** `ExperimentConfig.workers` (default 1, left out of the hash while 1) passed to the three CP-SAT calls of
  `experiment.run_one`; `"workers": 8` in all eight `experiments/*.json` (new hashes, so new result rows);
  [07](07_order-arrivals.md) §5 and change log. Tests: `tests/test_experiment.py` (hash, a run with 2 workers,
  0 rejected); `tests/test_carrier_generator.py` compares the stored configuration hashes with `workers` reset to 1.
  Full suite: 2058 passed.
- **Found:** Slurm nodes: `abakus11/12` 4 cores (8 threads), `abakus21/22` 16 cores (32 threads); Slurm reports
  1 MB memory per node, so `--mem` in `scripts/slurm-array.sh` is probably refused. A weekly reservation of other
  users blocks all four nodes from Sunday 06:00 to Tuesday 06:00.
- **Open:** (1) which limit decides with 8 threads: the deterministic limit 5.0 stays set, but with several threads
  the result is not reproducible anyway, and whether `wall_limited` (deterministic time used below the limit) still
  means "the wall clock stopped it" is **[uncertain]**; a realistic wall-clock limit per call is to be chosen.
  (2) number of seeds per configuration. (3) `scripts/slurm-array.sh`: only `abakus21/22`, no `--mem`,
  `--cpus-per-task=8 --hint=nomultithread`, several runs per task; `slurm.md` (`quota` does not exist there).
  (4) `notebooks/phantom_runs.py` takes `os.cpu_count()` threads, on a Slurm node all CPUs of the node.

## 2026-11-28 (137) — Stability rule for every planner: frozen horizon and promises — 03fd1fa

- **Decided (user):** a stability rule before the experiment, the same for CP-SAT and the GA. Not the start-time
  deviation as a level (later operations may change); instead a soft frozen horizon (the next orders not thrown
  over; p-batches may still get further carriers, s-batches not, since a member would lengthen them) and stability
  of the delivery dates: a real order's date may move earlier, not later; the promise must come from a plan with
  the loaded phantoms. Own, accepted: one working day; the promise level right below the real tardiness. Own,
  confirmed by the user: the promise is set by the first plan holding the order and then kept fixed (a later
  earlier plan does not tighten it).
- **Done:** [05](05_rescheduling-frozen-part.md) §3 (C7$^h$), §4 (O8), §5, §6, change log; notation
  ($t^{\mathrm{fr}}$, $O^{\mathrm{fr}}_t$, $d^{\mathrm{pr}}_k$, $\mathcal{K}^{\mathrm{pr}}$, $T^{\mathrm{pr}}$);
  [33](33_order-release-interface.md) change log; README. Code: `control/stability.py`,
  `sim.snapshot.with_frozen_horizon` (moved from the MES bridge, which now calls it), `objectives.promise_tardiness`,
  `phantom_objective(promises=)`, run modes `-stable`, notebooks 10 and 11. Tests: `tests/test_stability.py` (8);
  bridge 224.
- **Found:** (1) leaving the oven open while its successors stay fixed does not work for the dispatcher and the GA:
  they plan forward, so an open oven run may end after its fixed successor (checker C3). The horizon is therefore
  closed under predecessors: what follows an open oven run stays open too. CP-SAT could keep such a deadline; the
  rule is the same for all to keep the comparison fair. (2) A bug in the dispatcher: a frozen operation whose last
  predecessor was planned in the same call was made ready and planned a second time (103 assignments for 100
  operations). A DES snapshot never has this case; fixed, the existing tests pass.
- **Found (PoC, 5 + 3 days, one run each):** no promise broken in any call of the four `-stable` runs (as expected
  without disturbances); no tardiness, no violations. Share of the open operations a call moves (per call):
  CP-SAT plain 0.01–0.21 → 0.00–0.11, phantom-loaded 0.03–1.00 → 0.00–0.16; GA plain 0.34–0.98 → 0.00–0.55,
  phantom-loaded-ga 0.43–0.99 → 0.37–0.43 (beyond the horizon the GA still reshuffles, which the rule allows as
  long as no promise is missed). Overtime of phantom-loaded 171 → 13 minutes. The horizon fixes 8–90 operations
  per call. 2058 tests pass, bridge 224.
- **Open:** fix the breaks in the horizon too, where possible, and a test that the fixed operations keep their
  workers (both done in (138)); joining further carriers to a fixed oven run (needs CP-SAT and the decoder
  to open a fixed p-batch); the length of the horizon; then the experiment design.

## 2026-11-28 (136) — Merge of origin/main (planner API, MES bridge) — uncommitted

**Decided.** User: commit everything, bring the local main up to date with origin/main (70 commits behind).

**Done.** Committed the work of (115)–(131) as `2c57ef2`, merged `origin/main` at `6fb5222`. Conflicts only where
both sides added: protocol entries (origin's (115)–(118) renumbered to (132)–(135), as the earlier merge did, with
the references in their entries, `mes_bridge/CHANGELOG.md` and `mes_bridge/PLAN.md`; the local (115)–(131) kept),
and `cpsat.py`: `solve` and `cpsat_planner` take both `symmetry` (phantoms) and `stop` (MES bridge); a call without
a solution keeps the rule fallback of (127) instead of origin's `RuntimeError`, and `planner.last` now also holds
the solver's own status (`solver_status`); the MES bridge (`mes_bridge/src/mes_bridge/config.py`) reads a
`FALLBACK` as no plan and uses its configured rule, as before. 2048 tests pass, bridge 224.

**Found.** The bridge already has a frozen horizon (`mes_bridge.state.with_frozen_horizon`, its decision 19): to be
reused for the frozen horizon of the thesis planners (next step).

**Open.** The phantom symmetry pairs and the stop hook together are not tested in one call.

## 2026-11-25 (135) — Merge of main into the planner API branch

**Decided.** User: resolve the conflicts with main.

**Done.** Merged `main` at `7a3b540` into the branch. Conflicts only where both sides added: protocol entries (this
branch's (90)–(92) renumbered to (132)–(134), main's (90)–(114) kept; references in [12](12_cp-sat.md) §change log,
`mes_bridge/CHANGELOG.md` and `mes_bridge/PLAN.md` follow) and the change log of
[05](05_rescheduling-frozen-part.md) (both rows kept). 2011 tests pass, bridge 224.

**Found.** Main's repair skip (`_unaffected`, protocol (108)) assumes the factory's current plan keeps planned times
for started operations, as the DES does. The MES bridge copied a running step's expected end into its plan, so an
overrun was skipped; fixed in the bridge (`mes_bridge/CHANGELOG.md`), no thesis code changed.

## 2026-11-25 (134) — CP-SAT stop hook: a stop between two levels — `d5427f0`

**Decided.** User (2026-11-25): fix the findings of the PR review. Own: the fix below, still an engineering hook, no
change to the model, its constraints or objectives.

**Done.** `simulation.planners.cpsat.solve`: once `stop` is set, the watcher repeats `stop_search` every 0.1 s for
10 s (`STOP_REPEATS`) instead of calling it once, and its wait counts each level twice (the presolve-off retry). A
capped first solve (makespan with a hint) that comes back `STOPPED` is returned at once instead of building the
full-horizon model. Test `tests/test_cpsat.py::test_a_stop_between_two_levels_still_ends_the_next_level` (MK10,
`lexicographic(MAKESPAN, MAKESPAN)` at 5 s per level, stop set while the second level is built): fails without the
fix (the level runs its 5 s), passes with it. Docs: [12](12_cp-sat.md) change log.

**Found.** Correction to (133): in OR-Tools 9.15 `CpSolver.stop_search` acts only while `solve()` runs (it forwards
to the active `SolveWrapper`, `None` outside a solve); a stop that arrives while the next level's objective is built
was lost, and that level ran to its `time_limit`.

**Open.** As in (133): the GA has no stop hook; the thesis experiments never pass `stop`.

## 2026-11-24 (133) — CP-SAT stop hook — `c7c7b02`

**Decided.** User (2026-11-24, `mes_bridge/PLAN.md` task 7.5a): a thorough solve in the MES may take up to 30 min, and
one whose proposal the planner discards must end at once instead of running to its limit and holding up the next
request. Own: an engineering hook in the planner interface, no change to the model, its constraints or objectives.

**Done.** `simulation.planners.cpsat.solve(stop=)` and `cpsat_planner(stop=)` take a `threading.Event`. A watcher
thread (bounded by `time_limit` x levels + 1 s) calls OR-Tools' `CpSolver.stop_search` when it is set; before and
after each level of a lexicographic objective the solve checks it and returns status `STOPPED` with an empty schedule;
`cpsat_planner` raises `Stopped` (a `RuntimeError`). Without `stop`, nothing changes. Test
`tests/test_cpsat.py::test_a_stop_from_another_thread_ends_the_solve_early` (MK10 cold at 60 s stopped after 0.5 s;
set before the call: no level solved; unset: OPTIMAL as before). Docs: [12](12_cp-sat.md) change log.

**Found.** OR-Tools 9.15 offers `stop_search` on `CpSolver`, safe from another thread; a solution callback would only
fire on solutions.

**Open.** The GA has no stop hook (its limits are short in the bridge). The thesis experiments never pass `stop`.

## 2026-11-23 (132) — Factory interface for the planning tool — `538e3c1`

**Decided.** User (2026-11-22, scheduler integration design, `mes_bridge/PLAN.md` task 2.1): the planning tool must
drive a factory other than the DES (the MES, through `mes_bridge/`, which `src/simulation` never imports). Own: a
`Protocol` with exactly the four calls `adapt_plan` already makes on the DES, no new behaviour; `arrived` keeps its
name and is documented as "the instance changed" (an arrival in the DES; any change of the set of operations
elsewhere), since the rescheduling reaction is the same.

**Done.** `simulation.control.rescheduling.Factory` (`runtime_checkable`), `adapt_plan(ci, sim: Factory, ...)`, the
docstring of `arrived`. Tests `tests/test_factory.py` (4): the DES and a recording wrapper are factories; without
disturbance the wrapper is sent nothing; a changed instance gives one accepted REPLAN through the protocol; zero
disturbance through `execute` (realized = plan). Docs: [05](05_rescheduling-frozen-part.md) §5, change log.

**Found.** Nothing in `adapt_plan` used more of `Simulation` than the four calls, so typing it changed no line of its
body.

**Open.** Whether `repair_plan` fails on a current plan holding operations missing from the instance (the bridge
assumes so and reschedules completely on any instance change; `mes_bridge/PLAN.md`, known unknowns).
## 2026-11-28 (131) — Hint completion INFEASIBLE with phantoms: symmetry pairs against the hint — uncommitted

- **Decided (user):** apply fix B (leave out the symmetry pairs the hint breaks, in `cpsat.solve`) and add the
  negative test. Variant A (drop the hints of both owners in `phantom_planner`) was tested too and not taken: it
  loses part of the warm start.
- **Done:** `src/simulation/planners/cpsat.py` (`solve`, the symmetry loop): a pair $(a, b)$ with hinted
  $S_a > S_b$ is not added. Test `test_a_hint_breaking_a_symmetry_pair_is_completed` in `tests/test_phantoms.py`
  (the rule plan of one phantom day with the times of orders 1 and 3 swapped: checker-feasible, breaks exactly the
  pair of orders 1 and 2). [12](12_cp-sat.md) §6 and change log.
- **Found:** the hint completion of `cpsat_planner` was INFEASIBLE in 1–4 calls of every rolling run with phantoms
  (`notebooks/results/10/*/calls.jsonl`, field `hint`) and never without phantoms. Reproduced on the PoC
  (`phantom-loaded`, 3 days, one thread, `deterministic_time` 10) at $t = 3120$: full hint INFEASIBLE; the same
  hint without symmetry pairs, the real orders alone, and the hint without the two owners of the broken pair are
  all OPTIMAL. Exactly one pair was broken: (F4560C1 oven) at 5864 after (F4560C2 oven) at 5813. At $t = 1680$ the
  loaded truncation had cut C2 after `recheck1` and C1 after `saw`: different signatures, no pair. At $t = 3120$
  both kept the full chain, and the pair was added against the previous plan. Real-order hints are not a cause.
  With either fix, all 7 calls of the 8-day PoC complete the hint (the stored run: INFEASIBLE at 3120 and 4560).
- **Open:** the m20 runs are not rerun. The INFEASIBLE calls under `empty` truncation are explained by the same
  mechanism only by assumption (the moving window end), not checked. The results in `notebooks/results/10/` were
  computed before the fix.

## 2026-11-27 (130) — The GA in the rolling plan with phantoms — uncommitted

- **Decided (user):** the repeated 20-day runs are an experiment; before them the GA is connected to the rolling
  plan with phantoms and tested. Own choice, to confirm: the GA gets one core and $4 \cdot$ the CP-SAT time per level
  per call (the bound of CP-SAT's four levels without its hint completion; CP-SAT runs on all threads).
- **Done:** `notebooks/phantom_runs.py`: modes `plain-ga`, `phantom-ga`, `phantom-loaded-ga` (`ga_planner` with the
  same objective, seed of the episode; logs generations and value per call); an existing result directory with
  another configuration or without a summary is no longer wiped but refused (CLAUDE.md: never lose computation
  time). Tests in `tests/test_phantoms.py` (16): the GA with phantoms gives a feasible plan of the real orders, and
  zero-disturbance with the GA as inner planner. [33](33_order-release-interface.md) §5, §6, change log;
  [14](14_genetic-algorithm.md) change log. Notebook 10 §1 (GA week) and notebook 11 (all runs with history).
  Proof-of-concept runs of the three GA modes started (5 + 3 days, 60 s per call).
- **Found:** the GA needs no change: the phantom wrapper's hint is its warm start (operations it lacks ranked last).
  Proof of concept (one run each, 20 measured orders): all six runs without tardiness and violations; the GA books
  no overtime (CP-SAT phantom-loaded 171 minutes) and ends the orders much earlier (median margin 1169 to 1518
  minutes against 66 to 92), but beyond the 60-minute buffer the objective does not tell these apart: the margin
  comes from the decoder (earliest start), not from the objective. `phantom-ga` and `phantom-loaded-ga` give the
  same orders (in this light week both cuts keep the same operations). The GA moves 35–99 % of the open operations
  at every call (CP-SAT plain 1–21 %): nothing in its objective rewards keeping the plan. Phantom against reality:
  the real carrier operations start at median 29 minutes after the phantom's with the GA (78 of 195 on time or
  earlier), 15 minutes before with CP-SAT (118 of 189).
- **Open:** a stability term or a change budget for the GA (`ga_planner(change_budget=)` exists) before the
  experiment; the PoC results of the GA reviewed by the user; then the design of the experiment (planners, repetitions, seeds, 20 + 5
  days); the points of (128) and (129).

## 2026-11-27 (129) — Notebook 11: views of the rolling plans — uncommitted

- **Decided (user):** a further notebook with other views; small multiples to see the plans develop; the phantoms
  must be visible. The INFEASIBLE hint is examined in its own session.
- **Done:** `notebooks/build_11_plan_views.py` → `11_plan_views.ipynb` on the proof-of-concept runs (plain and
  phantom-loaded, both with plan history): (1) the plan at every call side by side on the machines, phantoms
  hatched, one color per nesting day; (2) phantom against reality (start of each carrier and run operation in the
  last phantom plan against the real plan at nesting); (3) mill minutes booked per call and working day ahead, real,
  phantom and phantom share; (4) nervousness per call; (5) the planned margin of every order over the calls;
  (6) carrier life and the split of an order's flow time. The plain proof of concept rerun with history, the earlier
  run kept as `notebooks/results/10/nohistory-plain-m5-r3-s15-b60/`; notebook 10 rebuilt.
- **Found (one run each, not repeated):** of 189 carrier and run operations kept by a phantom, the real start lies
  at median 15 minutes before the phantom's, 118 on time or earlier. The phantom plan moves much more from call to
  call than plain (up to all open operations); the big moves are repairs of calls that ended FEASIBLE with tardy
  orders (day 9 pulls O21, O22 about 3 days earlier). The phantoms book most mill capacity from the 4th working
  day ahead on. The 20-day runs have no plan history: `history.jsonl` exists only since (128).
- **Open:** the views on the repeated 20-day runs once they exist; the points of (128).

## 2026-11-27 (128) — Views of the persistent batches and of the plan at every call — uncommitted

- **Decided (user):** graphs and calendar views in which the carriers (persistent batches) are visible, and the plan
  of every call of the rolling window; for later comparisons repeated runs (mean and spread) rather than one thread
  with deterministic time, which would be too slow. The smaller cutoff margins with phantoms are wanted (the
  phantoms need capacity too).
- **Done:** `simulation.viz`: `carrier_rows`, `plot_carrier_flow` (one row per run and carrier with its life from
  the first to the last operation; one row per order with the time it is bound to each carrier hatched in the
  carrier's color; now and window end; phantoms faint below), `assignments_at` (the plan at t from the plan history,
  with machines, workers and breaks), `plot_days(start=, working_days_only=)`; the squeezed calendar axis of `plot_shifts` as
  `_squeezed`/`_hour_ticks`, shared. `notebooks/phantom_runs.py`: `keep_history=True`, writes `history.jsonl`;
  `final_instance(cfg)` rebuilds the instance of all orders from the seed (checked: 0 violations against the stored
  schedule of the earlier proof of concept). Proof of concept `phantom-loaded` 5 + 3 days rerun with history; the
  earlier run kept as `notebooks/results/10/nohistory-phantom-loaded-m5-r3-s15-b60/`. Notebook 10 §3. Tests: 2 in
  `tests/test_viz.py` (carrier binding by hand on `toy-carriers.json`, plan at t).
- **Found:** the hint completion is INFEASIBLE in 1–4 calls of every phantom run and never without phantoms: the
  phantoms of the previous plan no longer fit the new cut or due date. The call still ends FEASIBLE or OPTIMAL, but
  the hint does not help then.
- **Open:** repeated runs per configuration (mean and spread) before further comparisons; the reversed objective
  (overtime before phantom tardiness); hint the phantoms only where their cut is unchanged; the points of (127).

## 2026-11-27 (127) — Higher cutoff buffer; phantom fallback; phantom runs with more time — uncommitted

- **Decided (user):** raise the cutoff buffer instead of a compaction level; more time per level for the phantom
  runs; the rest of the proposal of (126): the phantom fallback plans the real orders alone; abort the runs with the
  old objective (the laptop was off meanwhile).
- **Done:** the aborted run `phantom-loaded` 20 + 5 days (21 calls) kept as
  `notebooks/results/10/aborted-phantom-loaded-m20-r5-s15-b60/`; `phantom_planner`: a FALLBACK of the inner planner
  gives the rule plan of the real orders alone (test, 14 in `tests/test_phantoms.py`); notebook 10 lists the
  buffers and times; `notebooks/results/10/compare.py` (one line per stored full run).
- **Found (full runs without phantoms, 20 + 5 days, 15 s per level, all threads):**

  | buffer | tardy of 80 | missed cutoffs | overtime | margin p10 / median | max mill work open |
  |---|---|---|---|---|---|
  | 60 | 24 | 24 | 116 | 60 / 67 | 3733 |
  | 480 | 0 | 0 | 88 | 32 / 115 | 3106 |
  | 1380 | 2 | 2 | 0 | 68 / 118 | 2920 |

  A larger buffer pulls work forward and removes most tardiness; the buffer is mostly not reached (the third level
  stays large), so the margins grow less than the buffer. Mills about 845 minutes a working day in the shift and
  about 260 outside in all three.
- **Found (phantom runs, buffer 480, 30 s per level):** empty-shop cut: 0 of 80 tardy, overtime 190, margin p10 /
  median 53 / 131, max mill work open 2565, mills 868 / 258 minutes a working day (shift / outside), 1798 s;
  loaded cut: 0 tardy, overtime 25, margin 78 / 136, max mill work 2705, mills 880 / 272, 1830 s; no fallback in
  either. Against plain (15 s): margins larger and mill work lower; the loaded cut needs far less overtime than the
  empty one. Not separable yet: the phantoms had twice the time per level; one run each, not reproducible
  (wall-time limit, all threads).
- **Found (fair baseline, plain, buffer 480, 30 s per level):** 2 of 80 tardy (2 missed cutoffs), overtime 0,
  margin p10 / median 110 / 1110, max mill work open 2650, mills 862 / 272, 1250 s. With the same time the phantoms
  show no clear benefit: they remove the 2 tardy orders but book overtime (25 loaded, 190 empty) and end orders
  much closer to the cutoff (median 136 / 131 against 1110). Most of the gain over plain at 15 s came from the
  time per level, not from the phantoms. Single runs, not reproducible (12 threads, wall-time limit); a
  reproducible variant needs 1 thread and a deterministic limit (user), or several runs per configuration.
- **Open:** the reversed objective (overtime before phantom tardiness, user); repeated runs or a deterministic
  limit; buffer 1380 for the phantoms; seeds or a
  deterministic limit for repeatable comparisons; the GA.

## 2026-11-26 (126) — Phantom truncation from a loaded shop (variant) — uncommitted

- **Decided (user):** the empty shop is not right for the cut, the floor is blocked by the next phantoms; a cut
  from a loaded shop only as an additional option, to compare with the empty shop. Own recommendation, accepted:
  one rule plan per call of the work in progress and all phantom days (not the previous CP-SAT plan: no feedback
  of a weak plan into the next cut, the same cut for the same snapshot, and no second estimate for the newest day).
- **Done:** `phantom_planner(truncation="empty" | "loaded")`, `plan_times`, `PhantomDay.truncated(window_end,
  times)`; run mode `phantom-loaded` in `notebooks/phantom_runs.py` and notebook 10; tests (13 in
  `tests/test_phantoms.py`); [33](33_order-release-interface.md) (N6) lever 2, §5, change log; notation.
- **Found:** at $t = 0$ (4 bound orders) the loaded cut leaves days 1–2 as they are and cuts days 3 and 4 from 42 to
  37 and 30 to 25 operations each order group, the due date of day 3 one day earlier (11760 → 10320); later in a run,
  with more work in progress, the difference should grow (not measured yet). Full run plain 20 + 5 days done
  (results in `notebooks/results/10/plain-m20-r5-s15-b60/`), the phantom runs queued.
- **Found (full run plain, 20 + 5 days, lex(tardiness, overtime, cutoff buffer 60), 15 s per level):** 24 of 80
  measured orders tardy (40 missed cutoffs), all nested from day 14 on; 116 minutes of overtime; the mill work
  still to do grows from about 1000 (day 0) to 2500 (day 8) and 3700 (day 30): the planner does not keep up
  with 78 % load. From day 14 every call ends FEASIBLE, the hint completion mostly too. The run (123) with the
  active makespan as third level held the mill work at about 2000–2400. Likely cause (own, not proven): without a
  level that rewards early work, plain CP-SAT plans just in time for the known orders, leaves the mills idle and
  has no room left when the next days' orders arrive (myopic planning); the phantoms are meant to close that gap.
- **Found (full run phantom, empty-shop cut, same settings):** worse: 46 of 80 tardy (100 missed cutoffs), tardy
  from nesting day 8 on, 31 minutes of overtime, mill work up to 4000; 10 of 24 calls FALLBACK (from day 16, with
  about 90 bound orders; the completion found a hint, the first level then nothing within 15 s), and the rule
  fallback plans the phantoms like real orders. Mills in weeks 2–4 (both runs): about 850 minutes a working day in
  the shift of 2 · 570 and 210–240 outside it, about 1080 in all against a demand of about 1175: the deficit of
  about 100 minutes a day matches the growth of the mill work. The mills stand idle about a quarter of the shift
  while work waits, so the planning, not the capacity, limits (cause between time limit, missing compaction and
  attended setups not separated).
- **Open:** the comparison empty against loaded in the proof of concept and the full run; the points of (125).

## 2026-11-26 (125) — Phantom orders in the rolling CP-SAT plan; hint completion with an objective — uncommitted

- **Decided (user):** phantoms for CP-SAT and GA in the rolling window, cut at the window of 5 working days; levers
  1–4, 7, 8, 9 of the proposal (truncation by the plan alone, rest as earlier due date, no s-batch operations,
  own plates and print run, 4 phantom days, symmetry, hint from the last plan), not 5 (phantoms without workers)
  and 6 (one phantom a day); objective (real tardiness, phantom tardiness, overtime, cutoff buffer), so overtime
  may be booked for forecast orders; the buffer to be tested (60, 240, 480); a measurement window of 20 nesting
  days with a run-out, the start from the backlog kept (to see whether the norm settles); a notebook, a proof of
  concept first; and a rule: long runs store their results as they go (added to `CLAUDE.md`).
- **Decided (own, reported):** phantoms are a planner wrapper, not a format feature (the DES never sees one); the
  s-batch operations are removed and bridged instead of cutting at the first one, since `data_prep_pri` (an s-batch
  step) precedes the primary milling.
- **Done:** `control/phantoms.py` (`PhantomDay`, `phantom_planner`, `phantom_symmetry`, `is_phantom`);
  `objectives.on_orders`, `phantom_objective`; `solve(symmetry=)`, `cpsat_planner(symmetry=)`; hint completion
  minimizes the first level and reports its status; `cpsat_planner` falls back to the rule plan (FALLBACK);
  `notebooks/phantom_runs.py` (one episode, results call by call in `notebooks/results/10/`),
  `notebooks/build_10_phantoms.py` and `notebooks/10_phantoms.ipynb`; tests `tests/test_phantoms.py` (11); docs
  [33](33_order-release-interface.md) (N6), §4, §5, §6, [12](12_cp-sat.md) §6, [notation](notation.md), README.
- **Found:**
  - Both rolling runs over 25 days (15 s per level, no results stored) stopped with "CP-SAT found no plan" (plain
    at call 14, phantoms at call 9): the reason for the fallback and the storage rule.
  - The completion of a partial hint without objective placed the new orders late; with phantoms the planned real
    tardiness then grew from call to call (0, 0, 11, 26, 49, 71). With the first level in the completion: 0 in
    the first five calls (4 and 6 missed cutoffs in the run-out), plain OPTIMAL in all seven calls.
  - Proof of concept (5 + 3 days, 15 s per level, all threads): both planners 0 tardy of 20 measured orders,
    0 overtime, margin to the cutoff p10 60 / 61 minutes (the buffer is reached exactly), no violations;
    phantoms 305 s against 95 s, up to 60 s a call. One week builds up no load, so it cannot show a benefit of
    the phantoms.
  - A phantom day alone takes about 2 days (end 3300 minutes after nesting), so with a window of 5 working days
    only the last phantom day is cut.
  - The hint from the last plan's phantoms (lever 9) was once INFEASIBLE in the completion (cause not found; an
    isolated retry of the same call was OPTIMAL; runs with all threads under a wall-time limit are not
    reproducible).
- **Open:** the full run (20 + 5 days) with and without phantoms; the buffer sweep; the GA with phantoms; seeded
  scenarios (the schöne Welt forecast is perfect foresight); oven batches mixing phantom and real plates; the
  quadratic s-batch slots (user question: a window of slot candidates per operation would make them linear).

## 2026-11-26 (124) — Norm capacity per planner; slack level and phantom orders proposed — uncommitted

- **Decided (user):** the norm uses the mill capacity without overtime for every planner (rule, CP-SAT, GA); CP-SAT
  and GA may still book overtime as their reserve. Reason (own, accepted): the norm is a release decision before the
  planner, and different norms per planner would compare different release volumes. The third lexicographic level
  becomes the cutoff slack instead of the active makespan (user); phantom (forecast) orders are to be tried for
  CP-SAT and GA in the rolling window, with only part of their route (user).
- **Done:** recorded in [33](33_order-release-interface.md) §5 and its change log. No code changed.
- **Found:** design questions for the phantoms, put to the user before any code: a truncated phantom has no final
  operation, hence no tardiness; it needs a time target of its own and a level in the objective, or CP-SAT places it
  anywhere. `cutoff_slack` needs `buffer < 1440`, so it never rewards finishing days early.
- **Found (diagnosis of O57–O60 in (123)):** a rerun of the rolling CP-SAT (total tardiness, 30 s, all threads)
  gives 0 tardy orders; the one call that plans O57–O60 (t = 26160) ends OPTIMAL with them ending at or 9 min before
  their due date 34800. The 4 tardy orders of (123) came from that call ending FEASIBLE within the wall-time limit:
  the parallel search is not reproducible under a wall-time limit. The run is not steady state: arrivals stop after
  the last nesting day, and the run ends when all work is done. The orders of the last days therefore see an emptying
  shop. Warm-up before and run-out after a measured window, with arrivals going on, is the user's intent (open).
- **Open:** buffer of the slack level; level and truncation rule of the phantoms; phantoms after the last real
  nesting day; the late orders O57–O60 of (123).

## 2026-11-26 (123) — Rolling CP-SAT on the schöne Welt: hint fixes — uncommitted

**Decided.** User: rolling window for CP-SAT (days $n$ to $n + 6$, not the whole horizon at once). Own: the
rolling window is `execute` with `cpsat_planner` (each call plans the orders bound so far); fix the hint instead of
a new horizon mechanism.

**Done.** `src/simulation/planners/cpsat.py`: (1) the s-batch hint ranks the batches of a family from the front
(was the slot of the first member's position, leaving gaps against $u_j \le u_{j-1}$); (2) a partial hint is
completed by a solve with the hinted variables fixed, then every variable is hinted; (3) overtime and breaks per
worker and day are hinted from the hint's worker time; (4) a lexicographic level without solution keeps the
previous level's solution (FEASIBLE) instead of raising, the bound counting nothing for it. Tests in
`tests/test_s_batch_cpsat.py`: `test_hint_with_several_s_batches_per_family_gives_a_solution_at_once`,
`test_a_lexicographic_level_without_solution_keeps_the_previous_one` (both fail on the code before). CP-SAT,
s-batch and rescheduling tests: 241 green before (4). [12](12_cp-sat.md) §6, change log. Probes (scratchpad):
`size.py`, `hintdiag.py`, `hintgroups.py`, `schoene.py`.

**Found.**
- The rule hint was infeasible in the CP-SAT model from one day of orders on (fixed: INFEASIBLE); fixing the hint
  group by group isolated the s-batch slots $y$. One and two days were still solved from scratch (OPTIMAL), from
  three days (258 operations) not: UNKNOWN within 30 s, statically and in the rolling run.
- After (1) and (2), static, total tardiness, 30 s, all threads: 3 days OPTIMAL in 7 s, 5 days (430 operations)
  OPTIMAL in 25 s, 10 days still UNKNOWN (about 8800 slot literals: the s-batch model grows quadratically,
  [08](08_serial-batches.md) §7).
- Rolling run, 3 weeks, bind all, no disturbances ($f = 0.23$):

  | planner | tardy | max late | overtime | mill WIP day 7 / 18 | mill night per day |
  |---|---|---|---|---|---|
  | rule SPT/ECT | 6 of 60 | 240 | 0 | 1198 / 2086 (rising) | 40 |
  | CP-SAT total tardiness, 30 s | 4 | 1419 | 1387 | 1925 / 2370 | 200 |
  | CP-SAT lex(tardiness, overtime, active makespan), 20 s per level, 574 s | 4 | 1405 | 5 | 1949 / 2397 (about 2000–2400 from day 7) | 51 |

  With tardiness alone CP-SAT books overtime freely (the objective does not price it). Both CP-SAT runs are late
  on the same four orders, the last day's (O57–O60, nested Friday of week 3), by about 23 hours; the rule has them
  on time. Neither planner uses the mill nights: none of the objectives rewards finishing earlier than the due date.

**Open.** Why CP-SAT misses O57–O60 (probably the last call within its limit, not checked); the norm with or
without overtime per planner (user: only the rules need the capacity without overtime). Full suite after (4): 2022 green.

---

## 2026-11-26 (122) — Minimum worker time 5; schöne Welt with the rule at f = 0.23 — uncommitted

**Decided.** User: every worker share at least 5 minutes, adopted directly if the workers stay below 77 %; then the
rolling window for CP-SAT. User: only the rules need the capacity without overtime, CP-SAT and the GA may book
overtime (discussed, see Open).

**Done.** Scaling (`scale.py`, scratchpad) raises fixed whole-worker durations, whole-worker bases, attended mill
setups and removals and the print removal so that every share of a default order is at least 5; s-batch setups equal
the new bases, cleaning and blasting keep theirs ([V23]). Schöne-Welt files rewritten (f = 0.23), line endings LF.
[21](21_instance-generator.md) §6, change log. Tests (carrier, arrival, nesting): 126 green. Probe: 3 weeks, bind
all, rule SPT/ECT, no disturbances (scratchpad `schoene.py`); the same run with `cpsat_planner` (total tardiness,
30 s per call) started.

**Found.**
- No share below 5 left; workers 878 of 1530 (57 %), mills 1175 of 1500 (78 %) without overtime, the mills stay the
  bottleneck.
- Rule run: 6 of 60 orders tardy (at most 240 minutes), no overtime, lead time median 5.09 calendar days, in working
  days {1: 2, 2: 12, 3: 24, 4: 22}. Mill WIP at the nesting times still grows, 1018 (day 0) to 2086 (day 18), far
  slower than at $f = 0.27$ (to 4710). The mills work 1046 minutes a day between 08:00 and 19:00 and only 40 at
  night, 1086 against 1175 arriving: the rule hardly ever starts a long run last.
- `execute` with `cpsat_planner` already is the rolling window: each call plans only the orders bound so far, with
  the started part frozen; no new code needed for it.

**Open.** Result of the CP-SAT run; whether the norm of the rule experiments uses the capacity without overtime
while CP-SAT and the GA may plan overtime (then the planners are compared under different releases).

---

## 2026-11-26 (121) — Mill capacity with and without overtime; schöne Welt at f = 0.23 — uncommitted

**Decided.** User: the mills, like the workers, have two capacities, with and without overtime; the schöne Welt
needs 75–80 % without overtime; next the rolling window for CP-SAT (usable by the GA too).

**Done.** `average_daily_capacity(..., overtime=False)` (`src/simulation/control/nesting.py`): last start at shift
end; the caller passes the overnight run (a typical run without overtime, the longest operation with). Hand values
in `test_average_daily_capacity_by_hand` ($570 + 300$; $2 \cdot (570 + 195)$). Schöne-Welt files rescaled with
$f = 0.23$ (`scale.py`, calibration `calib.py`, scratchpad). [21](21_instance-generator.md) §6, change log;
[33](33_order-release-interface.md) §5, change log. Tests (carrier, arrival, nesting, math notes): 177 green.

**Found.** One regular day (4 × 5, no backlog), night run $(\text{rework} + \text{blank milling})/2$: mills
$f = 0.22$: 75 %, $0.23$: 77 % ($1156 / 1500$), $0.235$: 78 %, $0.24$: 80 % without overtime; with overtime
(last start 19:30, longest run 200) 65 % at $0.23$. Workers at $0.23$: 828 of 1530, 54 %; the worker minutes jump
with the rounding of the small shares (62 % at $0.235$).

**Open.** Rolling window for CP-SAT (next step); the 3-week stationarity run at $f = 0.23$; notebooks 08, 09 not
rerun; the release norm of an experiment must pass `overtime=False` and the typical night run explicitly.

---

## 2026-11-26 (120) — Schöne Welt at f = 0.24, plates of 10 by due date — uncommitted

**Decided.** User: $f = 0.24$; plates of 10 telescopes, filled greedily within one due date, separated otherwise;
note that notebooks 08, 09 and the results of [14](14_genetic-algorithm.md) use the old milling times.

**Done.** `CarrierGeneratorParams.carrier_by_due_date` (default off, left out of the serialized form at its default,
so earlier instances and hashes stay) and `nest` (`src/simulation/carrier_generator.py`): a new carrier for each due
date. Hand test `test_carriers_by_due_date_by_hand` (3 cases). `data/generator/fidentis-schoene-welt.json` and
`data/routes/fidentis-schoene-welt.json` rescaled from the corrected Fidentis case with $f = 0.24$,
`carrier_capacity` 10, `carrier_by_due_date` true (scratchpad script `scale.py`, not in the repository).
[21](21_instance-generator.md) §4a, §6, change log; [14](14_genetic-algorithm.md) §5a note "Outdated data", change
log.

**Found.** One regular day (4 × 5, no backlog): mill work 1220 (`mill_blank` 220, rework 4 × 170, `mill_flipped`
140, `mill_carrier` 2 × 70); capacity without overtime $2 \cdot 570 + 2 \cdot (170 + 220)/2 = 1530$, 80 %; workers
$4 \cdot 291 = 1164$ of 1530, 76 %. Backlog orders get spread due dates (`backlog_earliest_cutoff`), so with
`carrier_by_due_date` the backlog day nests into more, less full plates (one probe: 3 plates instead of 2).

**Open.** Notebooks 08, 09 and [14](14_genetic-algorithm.md) §5a–§5e not rerun with 45 and 30.
`average_daily_capacity` still has the overtime rule (last start 19:00, longest run every night); the stationarity
run of (116) at $f = 0.24$; then the window $n^{\mathrm{win}}$ and the utilization metric.

---

## 2026-11-26 (119) — Blank milling times corrected — uncommitted

**Decided.** User: the shares of `mill_blank` and `mill_flipped` were right, the time per part was too long already in
the original: 45 and 30 instead of 62 and 60.

**Done.** `data/generator/fidentis.json` (`per_carrier.mill_blank.unit_time` 45, `mill_flipped` 30);
`data/generator/fidentis-schoene-welt.json` 12 and 8 (× 0.27, rounded); hand test
`test_fidentis_mill_minutes_by_hand` (primary lane 205 + 135 = 340 instead of 528);
[21](21_instance-generator.md) table, hand values, change log. Tests (carrier, arrival generators, math notes): 159
green.

**Found.** Schöne Welt, one day, plates of 10: mill work 1361 instead of 1621 (`mill_blank` 240, `mill_flipped`
160). Typical overnight run $(190 + 240)/2 = 215$, capacity without overtime $1140 + 430 = 1570$: 87 % at
$f = 0.27$; 78 % needs $f \approx 0.27 \cdot 0.78 \cdot 1570 / 1361 \approx 0.24$ (computed, not run). Workers at
$f = 0.27$: $4 \cdot 320 = 1280$ of $3 \cdot 510 = 1530$, 84 %, now close to the mills.

**Open.** Notebooks 08 and 09 and the results in [14](14_genetic-algorithm.md) were computed with 62 and 60; they
are not rerun. The 2 per part of the mount removal: assumed inside the 45 (as before inside the 62). The factor.

---

## 2026-11-26 (118) — Schöne Welt: lead time alone, typical overnight run — uncommitted

**Decided.** User: the overnight run of the capacity is a typical schöne-Welt run, the mean of a rework run and the
other run that usually runs into the night, with plates of 2 orders × 5 telescopes.

**Done.** Probes (scratchpad, not in the repository; plates of 10 by overriding `carrier_capacity`, nesting Monday
12:00): mill operations of one day; lead time of 1, 2 and 4 orders alone in the empty shop, rule SPT/ECT and CP-SAT
(makespan, 60 s), all plans checked.

**Found.**
- Mill operations per day with plates of 10 (sum unchanged 1621): `mill_blank` 340, `mill_flipped` 320, rework runs
  4 × 190 (one per plate and round), `mill_carrier` 2 × 80, setups and removals 1–5. Typical overnight run
  $(190 + 340)/2 = 265$ (with `mill_flipped`: 255); capacity without overtime $2 \cdot 570 + 2 \cdot 265 = 1670$,
  utilization at $f = 0.27$: 97 %; 78 % needs $f \approx 0.27 \cdot 0.78 \cdot 1670 / 1621 \approx 0.22$ (computed,
  not run).
- Lead time alone (nesting Monday 12:00, due Friday 12:00): 1 order rule Tuesday 14:25, CP-SAT Tuesday 11:29
  (optimal); 2 orders rule Wednesday 10:20, CP-SAT Tuesday 17:47 (optimal); 4 orders (one day) rule Thursday 09:12,
  CP-SAT Wednesday 09:32 (feasible). So the technical lead time of a day's orders is about 2 working days, the
  rest of the 5 days is room for queues and the pool.
- Print and blank milling already cannot start before 12:00 of their nesting day (the arrival is the release).

**Open.** As (117); norm flow time between the technical lead time (about 2 days) and the 5 days.

---

## 2026-11-26 (117) — "Schöne Welt": rename, mill capacity without overtime, timing rule of the release — uncommitted

**Decided.** User: "heile Welt" is renamed "schöne Welt"; the due date is the 5th cutoff after acceptance (Monday
08:00 → Friday 12:00), nesting still bundled at 12:00; plates hold at most 10 telescopes, filled greedily among
orders of the same due date, separated by due date otherwise (not implemented yet); the schöne Welt must be reachable
without overtime; the factor stays until the open questions are settled.

**Done.** Files renamed to `data/generator/fidentis-schoene-welt.json` and `data/routes/fidentis-schoene-welt.json`
(name field and route reference too); the term replaced in [07](07_order-arrivals.md), [21](21_instance-generator.md)
and this protocol. Mill runs of one schöne-Welt week measured (scratchpad, not in the repository).

**Found.**
- Mill work per day 1621 minutes, of which four long runs (340, 320, 285, 285) make 1230. Without overtime a worker
  sets up a mill until 17:30, so a mill works 08:00–17:30 (570) plus at most one run overnight: at most
  $2 \cdot 570 + 340 + 320 = 1800$, a utilization of at least 90 %, not the 79 % of `average_daily_capacity`, which
  lets the last start lie at 19:00 and counts the longest run (340) on both mills every night. Within the shift
  alone: 1140, 142 %.
- A delayed (timer) start adds no capacity: setup and removal need the worker and the machine, so a mill still gets
  one unattended run per night.
- The timing rule of (N4) ([33](33_order-release-interface.md)) binds an order only when it would otherwise arrive
  at its due date, i.e. when it is already lost. Workload control instead sorts and forces by the planned release
  date, due date minus a norm flow time (Land & Gaalman 1996, `ZNV6S3HF`, PDF p.4 (Bechte), p.7); with a norm flow
  time close to the 5 days an order can hardly wait in the pool at all (PDF p.11: lead-time requirements restrict
  the pool).
- The CP-SAT probe of (116) solved the whole 2-week hindsight instance in one model; a rolling call per nesting
  (the bound orders only, as in `execute`) is the comparison the user asks for.

**Open.** Mill capacity definition (shift window only, or shift window plus one overnight run per mill) and then the
factor; planned release date in (N4) instead of the due date; the plate rule (10 telescopes, by due date) in the
nesting emulation ([21](21_instance-generator.md) §4a, `carrier_capacity` is 16 now); CP-SAT as the planner in the
rolling run.

---

## 2026-11-25 (116) — Scripted arrivals and day variants; schöne Welt not stationary under the rule — uncommitted

**Decided.** User: build the day-variant generator next, then the utilization metric; Poisson may be used but the
variants must average exactly to the schöne Welt; factor 0.27 accepted for now. Own: correct the totals one unit at a
time on random days and orders (not by fixing the last day); a backlog with `days` takes the first orders of the first
day (a run needs orders at t = 0; warm-up only).

**Done.** `ArrivalParams.days` (per working day the sizes of the orders accepted at shift start; replaces the rates;
validation: rates, backlog, window, sizes), `arrival_generator.day_variants`, `CarrierGeneratorParams.sizes` (omitted
at its default, so configuration hashes stay). Tests: 7 in `tests/test_arrival_generator.py` (by hand, weekend,
backlog, exact means, four negative), 3 in `tests/test_carrier_generator.py`; 180 tests of the arrival, generator,
experiment and nesting files pass. Docs: [07](07_order-arrivals.md) §3b, change log; [notation](notation.md)
$n^{\mathrm{var}}$, $\bar N$, $\bar n$. Probe (scratchpad scripts, not in the repository): schöne Welt, 3 weeks of
4 × 5 a day, bind all, SPT/ECT at every nesting, no disturbances; CP-SAT on the 2-week hindsight instance.

**Found.**
- The schöne Welt is **not stationary** under the rule: mill WIP at the nesting times grows from 1465 (day 0) over
  2318 (day 7) to 4710 minutes (day 18); 38 of 60 orders tardy, up to 7155 minutes; lead times up to 7 working days.
- Cause: the mills are busy 1168 minutes a working day between 08:00 and 19:00 (of 1320) but only 197 at night, in
  all 1365 against 1621 arriving. The calibration ((115), `average_daily_capacity`) assumes each mill runs its
  longest operation (340) over every night; the rule rarely starts a long one last. Effective utilization under the
  rule about 119 %, not 79 %.
- CP-SAT (total tardiness, 300 s, rule hint) returns UNKNOWN on the 2-week hindsight instance (40 orders): no answer
  whether a plan without tardiness exists. Rule on the same instance: 22 tardy days.

**Open.** Choose between a smaller factor calibrated to the day window (about 0.20, own estimate, not run) and 0.27
with the night use as planner quality (GA in the run); the window $n^{\mathrm{win}}$ cannot be measured until the schöne
Welt is stationary; utilization metric (next); due rule: the 5th cutoff after an acceptance at Monday 08:00 is Friday
12:00 (4 days after the nesting), to confirm.

---

## 2026-11-25 (115) — "Schöne Welt": Fidentis times shortened for the capacity and forecast experiments — uncommitted

**Decided.** User (supervisor's vision): an average day of 4 orders of 5 telescopes, 3 workers, 2 mills, 1 printer,
every order finished within 5 working days, which start when the order is ready for nesting (an order not bound
that day has one day less); the bottleneck at 75–80 % (assumed, not measured); proportions only approximately kept;
"just shorten, I will give feedback". The 5-day due rule applies to this case. Test scenarios built by hand (not the
Poisson arrivals of the generator), so that the deviating days average exactly to the schöne Welt; measurement after a
warm-up week; disturbances: longer rather than shorter durations and start deviations, capped by a total load. Own:
one factor $f$ for all times, chosen so that the mills reach about 78 %; new files instead of changing
`fidentis.json` (its tests and hand values pin it).

**Done.** `data/routes/fidentis-schoene-welt.json` and `data/generator/fidentis-schoene-welt.json`: all times
(durations, setups, removals, unit times, base and estimator, s-batch setups, worker shares) × 0.27, rounded, at
least 1; machines `print` 1, `mill` 2, `oven` 1; workers A–C. Generated by a one-off script from the original files
(not in the repository; the rule is in [21](21_instance-generator.md) §6). Load check of one day (4 × 5 nested
together) and a rule plan with the checker. Docs: [21](21_instance-generator.md) §6 "Schöne Welt" variant, change log.

**Found.**
- MES times, the new resources: mills 194 %, workers 254 % of the regular shift (206 % with overtime), printer 90 %.
  The schöne Welt is out of reach by a factor of about 2.5; rework (2 rounds × 70 per telescope) alone is 2880 of the
  6000 mill minutes.
- The capacity is not linear in $f$: shorter runs shorten the run over night (`average_daily_capacity` with the
  longest operation), so $f = 0.4$ gives 100 % on the mills, not 78 %.
- With $f = 0.27$: mills 79 % (bottleneck), workers 68 % (shift) / 55 % (with overtime), printer 36 %, oven 16 %;
  lead-time bound 496 instead of 1837 minutes; SPT/ECT plans the day without violations and overtime (makespan 3429).
- Machine utilization is not a metric yet ([23](23_metrics.md): only M9 around the clock); the norm takes a capacity
  as input, it does not measure one.

**Open.** User feedback on the factor; the hand-built arrival scenarios (schöne Welt, deviating days, sequence of the
deviating days) need a new arrival input next to the Poisson rates; a utilization metric with the same denominator as
the calibration (per machine and per worker); the norm gates only machines, while with $f = 0.27$ workers are close
behind; disturbances capped by total load (definition open); the forecast as phantom orders in the plan (for the
completion-date prediction, [33](33_order-release-interface.md), open since 2026-11-18).

---

## 2026-11-25 (114) — Merge of main into the stochastic branch

**Decided.** User: merge this branch into main, others are waiting.

**Done.** Merged `main` at `9b6151d` into the branch. Conflicts only where both sides added: protocol entries
(this branch's (88)–(110) renumbered to (91)–(113), main's (88)–(90) kept; references in
[22](22_scenarios.md) §5 and `scripts/ga_gain_generations.py` follow), the change log of
[14](14_genetic-algorithm.md), tests in `tests/test_ga.py` (both kept), and `ga_planner.last["wall_limited"]`
(main's: true without a generation limit, as CP-SAT's without a deterministic limit). 2005 tests pass.

## 2026-11-25 (113) — GA against CP-SAT in rescheduling — 6bc0434

**Decided.** User: the GA is meant mainly for rescheduling and must be fast there; does it give better plans than
CP-SAT in less time? Own: compare both on the same recorded rescheduling calls, value per level and time.

**Done.** Script `scripts/ga_vs_cpsat.py` (10 calls, GA 100×10 and 100×30, CP-SAT with deterministic time 1, 5, 20
per level; CP-SAT failures recorded instead of raised). Docs: [14](14_genetic-algorithm.md) §3b and change log.

**Found.** On dental workers (255 to 279 free operations) the GA is the fast planner: 45 s per call (tardiness 23.0)
or 120 s (20.7), against CP-SAT 475 s (20.0, the experiments' setting) or 600 s (18.6); CP-SAT with deterministic
time 1 finds no plan at all. GA 100×30 beats CP-SAT (5) in 3 of 10 calls. In `robust-start` (small free part) it was
the other way round (§4c): which planner is faster depends on the free part.

**Open.** Todo (user): scale the GA's generations and population with the size of the free part
([14](14_genetic-algorithm.md) §6). The cost of one GA evaluation; the free-part size at which CP-SAT overtakes
the GA; more seeds.

## 2026-11-24 (112) — GA population size in rescheduling — 0cf636e

**Decided.** User: try a smaller population for the rescheduling GA. Own: compare on the same rescheduling calls
(recorded snapshots), at equal generations and at equal evaluations, level by level.

**Done.** Script `scripts/ga_population.py` (10 calls of one episode, six variants). Docs:
[14](14_genetic-algorithm.md) §3b and change log.

**Found.** Time per call follows the evaluations (about 45 ms each). At equal evaluations, population 30 with 100
generations is as good as 100 with 30 (mean total tardiness 21.5 against 20.7, 5 calls better and 5 worse); every
variant with fewer evaluations loses tardiness (22.5 to 23.0). Correction to the answer given in this pass: total
tardiness is not 0 on this instance (19 to 24); it was 0 in the `robust-start` episodes (arrivals, other due dates).

**Open.** The cost of one evaluation (decode plus the five levels) as the lever for the GA's run time; more GA
seeds per variant.

## 2026-11-24 (111) — GA stagnation stop — 30a01c2

**Decided.** User: an early stop for the GA, unsure how to choose the number of generations. Own: measure first
when the GA still improves during rescheduling, then choose; keep the stop off by default.

**Done.** `GaParams.patience` ($N^{\mathrm{pat}}$, validated $\ge 1$) stops after that many generations without a
better incumbent; `PolicyConfig.patience` (GA only, left out of the hash while unset). Tests: 3 in
`tests/test_ga.py`, 2 negative in `tests/test_experiment.py`. Measurement script `scripts/ga_gain_generations.py`.
Docs: [14](14_genetic-algorithm.md) §3 and change log, [notation](notation.md).

**Found.** 30 rescheduling calls (dental workers, 30 generations): the last improvement in generation 25 or later in
22 calls; $N^{\mathrm{pat}} = 10$ saves 3 generations per call and cuts a later improvement in 7 calls,
$N^{\mathrm{pat}} = 15$ saves nothing. At this budget the stop gives no speed-up; `robust-start` (10 generations) is
left without it.

**Open.** A run with a large generation cap (100 to 200) to find where the GA converges; the cost per GA call
(population, triggers) as the lever for the run time; literature on stopping rules not checked in Zotero.

## 2026-11-23 (110) — Experiment configuration with robust start plans — uncommitted

**Decided.** User: the best way to run an experiment with the stochastic scheduler, the normal GA and CP-SAT, with
arrivals and workers. Own: start plan and robustness as policy fields, so one configuration compares them under the
same triggers and seeds; the robust GA's scenario seeds disjoint from the episode seeds.

**Done.** `experiment.PolicyConfig`: `start`, `robust`, `n_scenarios`, `alpha` with their rules; `_ga_start`;
`PLANNER_SEEDS`; the digest leaves the new fields out while unset. `experiments/robust-start.json` (four policies,
seeds 1 to 5). Tests in `tests/test_experiment.py` (+11): one negative test per rule (8), the hash of a configuration
without the new fields is unchanged, an expected-GA policy (start and rescheduling) runs and repeats, a buffered
start runs. Docs: [07](07_order-arrivals.md) §6, change log.

**Found.** The seven configurations keep their hashes (same as with the committed code); `arrivals-rate4`'s stored
rows carry an older hash (`2188cc5e86eb`, now `583b92a7a3cd`), which predates this change.

Runtime of one `robust-start` episode (seed 1, 2026-11-23, machine shared with the RL session's training):
CP-SAT 312 s, GA 3496 s, GA with buffer 3449 s; GA on $f^{\mathrm{exp}}$ with $N^{\mathrm{sc}} = 3$ unfinished when the
session ended (> 1 h). Total tardiness 0 for all three (the due dates of this configuration bind nothing); overtime
27 / 36 / 27 min; mean start deviation 175 / 150 / 95 min.

**Open.** Runtime of the expected-GA episode; due dates tight enough to measure tardiness; $\sigma$ for worker steps is still an
assumption; generation budget 10 and $N^{\mathrm{sc}} = 3$ (user, 2026-11-23, after a 10-scenario episode ran over 2 h unfinished) are guesses.

## 2026-11-23 (109) — Incremental snapshot — uncommitted

**Decided.** User: build the snapshot incrementally (rebuilding finished operations is redundant), then the
experiment config.

**Done.** `sim/snapshot.snapshot(..., finished=)` reuses and fills the entries of finished operations;
`Simulation._finished` keeps them by key (stable under `grow`). First version cached running operations too (the
builder overwrites `end` with the expected end); the equality test caught it, fixed by checking the DES state's
realized end. Test `tests/test_snapshot_cache.py` (2): at every time point the snapshot equals a fresh one, with a
repaired plan applied every fifth time point, on toy-workers and dental workers with offsets. Docs: [13](13_des.md)
change log.

**Found.** One `execute` run (dental example, repair only, profiled): 26 s → 18 s (36 s before (108)); snapshot
7 s → 3.5 s; the repair runs 724 times, the 692 other time points were on plan. The repair still rebuilds the
precedences, share intervals and worker chains of every operation, finished ones included, on each call (6 s).

**Open.** A repair over the operations not started only (finished ones enter as fixed times); the experiment
config.

## 2026-11-23 (108) — Speed of `execute` — uncommitted

**Decided.** User: speed up `execute`; Pydantic also validates, so check what it checks before dropping it; the DES
must stay independent of any planner.

**Done.**
- `replay_from` moved from `sim/des.py` to `objectives.py`: it is the planner's lookahead with its own scenarios, not
  the factory; the DES keeps only `validate_from` (check a plan against a snapshot, as for any plan update).
- Pydantic checked: `Assignment` validates field types, `start >= 0`, `end > start`, no extra fields. In the loop,
  `current_plan` and the snapshot copied validated values out of the DES state. Building them with `model_construct`
  instead was slower (Python-level, 36 s → 53 s per run) and was reverted. Instead `current_plan` is cached and
  cleared where the plan changes (`_apply`, swaps): Pydantic and the checker stay at the boundary (planner output,
  every plan update).
- Repair skipped when the factory ran as planned ([05](05_rescheduling-frozen-part.md) §5, `_unaffected`); equality
  test `tests/test_repair_skip.py` (9), mutation-checked. Docs: [05](05_rescheduling-frozen-part.md) §5,
  [13](13_des.md) change log, [14](14_genetic-algorithm.md) §5.

**Found.** One `execute` run (dental example, repair only, profiled) 36 s → 27 s with the cache, 26 s with the skip:
under $\sigma = 0.45$ nearly every time point deviates, so the repair runs anyway. Left: repair 12 s (9 ms per call,
whole plan), plan check on every update 4 s (kept: trust boundary), snapshot 7 s (rebuilt every time, although
finished operations do not change).

**Open.** Incremental snapshot (finished operations once); a repair that only touches what a deviation reaches;
fewer planning calls (e.g. only at deviations above a tolerance, a policy change, user to decide).

## 2026-11-22 (107) — Merge of the GA/MCTS branch; expected objective from a snapshot — uncommitted

**Decided.** User: commit, merge the RL session's branch (`refs/heads/claude/friendly-chandrasekhar-67ee3e` at
`d09b517`), then make the expected objective work from a snapshot before it goes into the experiments.

**Done.**
- Commit `02aa20b` (stochastic work), merge `455c600`: conflicts only in the notes; the stochastic entries renumbered
  (88)–(93) → (93)–(98) (now (101)–(106) after the later merges), the MCTS entries keep (88)–(92) (now (91)–(95)); 1937 tests pass after the merge.
- `sim/scenario.sample_planner_scenario`, `objectives.planner_scenarios`, `expected(objective, scenarios_for)` with
  `Objective.with_snapshot`; `sim/des.replay_from` and `Simulation(..., validate_from=)`; `solve_ga` binds the snapshot.
  Tests `tests/test_expected_objective.py` (11, five new; mutation-checked). Docs: [14](14_genetic-algorithm.md) §4a,
  §5, §6, change log.

**Found.** Why `execute` takes 30 to 80 s on the dental examples (profile, repair only, dental example, 36 s): the
planning tool runs at every time point (1416 calls of `adapt_plan`, 724 repairs); each call builds the whole plan and
snapshot as Pydantic objects (`current_plan`, `snapshot`: 1.8 million Pydantic validations, about 8 s), repairs the
whole plan (12 s) and checks it again (`update_plan`, 10 s). So the cost is time points × whole-plan work; Pydantic
in this loop goes against the rule "no Pydantic in the hot path" (`CLAUDE.md`).

**Open.** Speed of `execute` (no Pydantic in the loop; repair only when the plan is affected); the experiment config
with the stochastic start and rescheduling planners.

## 2026-11-22 (106) — Robust start plans with rescheduling — uncommitted

**Decided.** User: test the robust start plans inside the predictive-reactive loop, with the objective the plans are
measured on (total tardiness) in every planner (after the user pointed out the mismatch of (105): makespan
optimized, tardiness measured).

**Done.** Scratch comparison on both dental examples: four start plans (plain, buffer 0.7 and 0.8, expected) by the
GA on total tardiness, two policies (repair; repair + EDD rescheduling on a tardiness trigger), DES seeds 0 to 9;
[14](14_genetic-algorithm.md) §4c (new).

**Found.** Rescheduling lowers tardiness by 41 % (example) and 15 % (workers), more than any start plan. Without
workers and calendar the start plan hardly matters under rescheduling (the about 65 reschedulings per run replan the
buffers away). With workers and calendar the expected start plan has 10 % less tardiness than the plain one under
rescheduling (8 of 10 seeds, sign test $p \approx 0.11$, not significant). `execute` takes 30 to 80 s per run on the
dental examples (repair at every time point); this, not the GA, limits the experiments.

**Open.** More seeds and GA seeds on dental workers and on the Fidentis case (experiment); the GA as rescheduler;
the speed of `execute`; the lexicographic thesis objective; merging `cda44bd`; the (105) tardiness column is not
evidence (makespan objective).

## 2026-11-22 (105) — Buffer, plain and expected GA on stability and tardiness; papers in Zotero — uncommitted

**Decided.** User: compare the plans on stability and tardiness; the user added the Consensus papers to Zotero.

**Done.** Scratch comparison (`dental-carriers-example`, $\sigma = 0.45$, 100 evaluation seeds, 3 GA seeds, 60 s);
[14](14_genetic-algorithm.md) §4b table. Citations checked in the PDFs: Leon et al. 1994 (`7T6HU5N6`, p. 1),
Huang et al. 2024 (`LD25WQL3`, pp. 1, 3, 9), Sankary & Ostfeld 2018 (`8M4VZ6UA`, p. 4); [14](14_genetic-algorithm.md)
§6, §7 and [references](references.md) updated, the **[uncertain]** marks removed. Also in Zotero, not cited yet:
Xiao et al. 2017 (`3NVUVGJF`), 2022 (`LF57RHND`), Teck et al. 2024 (`96BQ6NNR`), Fu et al. (`4WKLMS8E`, Zotero year
2025, Consensus 2024). Not found: de Bruin et al. 2026.

**Found.** With $\varrho = 1.32$: $D_S$ 20–22 min instead of 76–83, lateness against the plan 28–33 instead of
113–127 min per order, realized tardiness against due dates higher (13472–15306 against 7861–11225). The expected
GA (0 to 2 generations on the loaded machine) is close to the plain GA on these measures. One instance, one run, no
test of significance.

**Open.** Tardiness objective in all planners for the due-date comparison; generation budgets instead of seconds;
the vectorized evaluator; Fidentis case (experiment, not tests); merging `cda44bd`.

## 2026-11-22 (104) — Time-buffer baseline — uncommitted

**Decided.** User: the buffer baseline next (before the vectorized evaluator). Own: inflate, plan, shorten back
(time buffers at the same starts) instead of executing on the inflated instance, so the DES, checker and objectives
see the nominal instance; factor $\varrho$ from the $\alpha^{\mathrm{buf}}$-quantile of the mean-one log-normal;
p-batch steps and worker share lengths not inflated.

**Done.** `planners/buffer.py` (`quantile_factor`, `inflate`, `shorten` with a checker guard); tests
`tests/test_buffer.py` (10). Docs: [14](14_genetic-algorithm.md) §4b (new), change log;
[notation](notation.md) ($\varrho$, $\alpha^{\mathrm{buf}}$, $z_\alpha$, $\Phi$).

**Found.** On `dental-carriers-example` ($\sigma = 0.45$, 100 evaluation seeds, GA 60 s, three seeds): the buffer
raises the planned and the mean realized makespan (GA 1304–1314 without, 1412–1423 with $\varrho = 1.32$) and lowers
the gap between plan and realization (17 % to 2–3 %) and the worst case (1659–1669 to 1596–1624). The GA on
$f^{\mathrm{exp}}$ has a lower mean (1316–1328) and worst case (1563–1585) than both buffered GAs. Under right-shift
a buffer cannot shorten the makespan; it is a baseline for promise-type measures (stability, tardiness against
promised dates). One instance, no test of significance.

**Open.** Compare on stability ($D_S$, [23](23_metrics.md)) and tardiness, not only makespan; the vectorized
evaluator; a fair budget (generations); merging `cda44bd`.

## 2026-11-22 (103) — Repeated start step, replay without OVERDUE — uncommitted

**Decided.** User: adopt the repeated start step (after an example of current and adjusted behavior on dental
workers, 10 seeds: makespan unchanged, up to 10 of 287 operations up to 11 min earlier, 3 other workers).

**Done.** `sim/des.py`: `start_operations` repeats `_start_pass` at $t$ until nothing starts;
`Simulation(..., overdue=False)` and `replay` without OVERDUE events. Tests `tests/test_replay_overdue.py` (6):
replay equals the full run (schedule, breaks, log) on five small instances, two plans, four seeds with offsets;
O37's design swaps to C at 612 (both fail with a single pass). 1817 tests pass, no hand value changed; the suite
takes 5.4 min instead of 9. Docs: [13](13_des.md) §3 step 3, §8, change log; [14](14_genetic-algorithm.md) §4a.

**Found.** Replay now 8 / 17 / 9 ms (dental example / dental workers / Fidentis with 10 orders; Fidentis was 150 ms
before (102)). The expected GA ($N^{\mathrm{sc}} = 10$, 60 s) runs 6 generations instead of 1, the plain GA 110;
the expected GA's plans have a slightly higher realized mean but a lower worst case (one instance, three seeds).

**Open.** Experiment results with workers and disturbances from before (102)/(103) may shift slightly (rerun before
they enter the thesis). The vectorized evaluator, the buffer baseline, merging `cda44bd`, a fair budget
(generations instead of seconds) for the comparison.

## 2026-11-22 (102) — Faster replay; two DES bugs found — uncommitted

**Decided.** User: continue the stochastic extension where the RL session left off on speed. Own (with a second
opinion): first make `replay` faster exactly, before any separate vectorized evaluator.

**Done.**
- `sim/des.py`: unfinished-predecessor counter (`open_preds`), exact; WAKE at the order release for an operation
  released early (bug fix, regression test in `tests/test_des.py`, mutation-checked). Docs: [13](13_des.md) §8,
  change log.
- Tried and reverted: a candidate filter in the start step (no gain); replay without OVERDUE events (5 to 10 times
  faster, but not equal on instances with workers, see Found).

**Found.**
- Cost per evaluation (decode / replay, ms, scratch script, one run): dental example 15 / 21, dental workers 71 / 72,
  Fidentis with 10 orders 28 / 80 (before the counter 33 / 150). Replay, not decode, dominates the expected
  objective on every instance; $N^{\mathrm{sc}} = 10$ still costs 11 to 29 times a plain evaluation.
- Without OVERDUE events a replay takes 14 / 29 / 17 ms. Equal on toy-dag (after the release fix), toy-carriers,
  toy-workers and the dental example, not on dental workers: the swap rule depends on incidental time points
  ([13](13_des.md) §8).
- The RL session's commit `cda44bd` (cached weights of lexicographic objectives, 350 ms to 8 ms per evaluation) is
  on `refs/heads/claude/friendly-chandrasekhar-67ee3e`, cut from `043ee7f`, not merged here; its protocol entry is
  numbered (86) like main's. Matters for $f^{\mathrm{exp}}$ with a lexicographic objective (it calls `evaluate`
  $N^{\mathrm{sc}}$ times).

**Open.** User decision: fixed-point start step (repeat at $t$ until nothing starts; changes realized schedules)
to remove the time-point dependence and allow replay without OVERDUE; merging `cda44bd`; then re-measure the
expected GA.

## 2026-11-22 (101) — Company duration data; expected objective for the GA — uncommitted

**Decided.** User (2026-11-20): for the thesis, synthesize duration data from cleaned Fidentis data or generate it,
instead of using the MES p80 estimates; count the clean samples per step on a backup (not the production database).
User (2026-11-22): go ahead with the stochastic extension; literature also via Consensus. Own: step 1 is an
objective, not a model change (format, checker, DES, CP-SAT unchanged, so the Definition of Done does not apply);
the planner's scenarios have seeds disjoint from the evaluation seeds (no leakage). Branch fast-forwarded to
`main` (`2031859`) to have the GA.

**Done.**
- MES backup of 2026-11-10 restored into a separate database `mes_backup_20261110` (local Docker; `mes_db` and
  `mes_test_db` untouched); counts per task type and per run kind, own SQL, not stored in the repo.
- `objectives.expected(objective, scenarios)`: sample mean of the objective over the plan's realized schedules
  (`replay`), rounded half up, no CP-SAT model. Tests `tests/test_expected_objective.py` (6): zero disturbance on the
  toy plan and on dental workers with breaks, hand example (mean 14), empty scenario list rejected, no CP-SAT model,
  the GA on the toy instance not worse than any rule. 1810 tests pass.
- Docs: [14](14_genetic-algorithm.md) §4a (new), §5, §6, §7, change log; [22](22_scenarios.md) §5;
  [notation](notation.md) ($f^{\mathrm{exp}}$, $\mathcal{S}^{\mathrm{pl}}$, $N^{\mathrm{sc}}$).

**Found.**
- Data: worker-step times are not usable per step (214 of 672 done tasks under 30 s, 109 of them within 2 minutes
  of the same worker's previous task; tasks left open overnight). `task_duration_estimate` is empty. Machine runs,
  realized / estimated, kept in 0.33 to 3: milling 58 runs, median 1.14, sd of the log ratio 0.45; printing 7 runs,
  1.25 and 0.65; one machine each; 73 milling runs with an empty success field counted as successful.
- Cost: on `dental-carriers-example` an evaluation of the expected objective ($N^{\mathrm{sc}} = 10$) costs about 27
  times a plain one; within 60 s the GA ran 1 generation instead of 59 to 73 and was not better under realization
  (scratch script, 3 seeds, 100 evaluation seeds; [14](14_genetic-algorithm.md) §4a).
- Literature (Consensus, abstracts only, not in Zotero, **[uncertain]**): Leon, Wu & Storer (1994) robustness under
  right-shift in a GA; Xiao et al. (2017, 2022) surrogate robustness measures instead of simulation; Huang et al.
  (2024) BRKGA with scenario populations; Fu et al. (2024), Teck et al. (2024) simulation inside the fitness with
  variance reduction; de Bruin et al. (2026) t-tests to limit simulations.

**Open.** Step 2: fast evaluator (vectorized forward pass, equality with `replay`); step 3: quantile buffer
baseline (plan with inflated durations); choice of $N^{\mathrm{sc}}$; snapshot support for the rescheduling planner;
sensitivity of $\sigma$ to the cutoff; add the Consensus papers to Zotero. Thesis: GA chapter not written yet.

## 2026-11-23 (100) — RL step R2b; RL work paused — uncommitted

- **Decided (user):**
  - Improve the training (R2b).
  - Then pause the RL work: no end in sight within two days. Commit, take notes, and have the main session merge this
    branch.
  - Questions answered:
    - The network is fully connected and scores each candidate separately.
    - No pickle: CLAUDE.md, and loading a pickle can run arbitrary code.
    - Training already draws a new instance per step, but from one factory layout.
  - The user proposed imitation learning from CP-SAT plans on generated instances with varied setups; it is
    recorded as the next step R2c.
- **Decided (Claude):**
  - With a lexicographic objective, the advantage comes from the first level on which the samples differ.
  - 20 validation instances.
  - A second yardstick: the best of the rule plans and of 5 joint rules that take overtime when their operation can
    use it.
  - Return the best checkpoint by that yardstick, the untrained network included.
- **Done:**
  - `rl_train.py`: `overtime_rule_plans`, `levels`, `advantages`, the checkpoint, and the log row of iteration −1.
  - `tests/test_rl.py`: 13 tests, among them the advantage by hand and the overtime rule on `late_pack`.
  - [16](16_rl.md) §3, §5d.
- **Found:**
  - A 1000-step run per objective was stopped unfinished, so there are no R2b numbers. The models are those of (99).
  - No source on imitation learning for scheduling is in the library.
- **Open** ([16](16_rl.md) §5d):
  - R2c, imitation pretraining from CP-SAT or GA plans on generated instances with varied setups;
  - RL fine-tuning;
  - attention across the candidates;
  - R3 (`rl_planner`, `PolicyConfig "rl"`), R4 (evaluation).
  - Thesis sections affected: none written yet.

## 2026-11-23 (99) — RL step R2: policy and training — uncommitted

- **Decided (user):** do R2.
- **Decided (Claude):**
  - An MLP of 2×64 ReLU units scores each candidate, then a softmax over the candidates.
  - REINFORCE with the mean of 8 samples as the baseline. After the first runs the advantage is divided by the
    samples' standard deviation instead of their mean.
  - Training instances from `dental-carriers-workers.json` (seeds from 10000, 10–40 orders); validation seeds
    9000–9002.
  - Partners ranked by SPT.
  - `.npz` + `.json`, no pickle.
- **Done:**
  - `planners/rl.py`, `rl_train.py` (command line).
  - `tests/test_rl.py` (11 tests, among them training to the optimum on toy-dag-3x4).
  - Models `models/rl-makespan`, `models/rl-worker`.
  - Docs: [16](16_rl.md) §3–§5c; [notation.md](notation.md) (sc, Pr, $N^{\mathrm{upd}}$, $N^{\mathrm{smp}}$, adv,
    $\mathrm{sd}_f$).
- **Found:**
  - The untrained network already beats every rule on validation: makespan 0.985, worker objective 0.722. That
    comes from the overtime candidates, which the rules never use.
  - On one instance training reaches the optimum, so the pipeline learns.
  - On the instance distribution, 300 steps × 8 plans give no stable gain over the untrained network: makespan 0.981;
    worker objective best 0.573 after 100 steps, 0.876 at the end.
  - With the mean as divisor nothing was learned at all. The makespan of the generated instances hardly reacts to
    the choices.
- **Open (R2b):**
  - Best checkpoint by validation; more validation instances; a longer run (Kaggle).
  - A fair yardstick: the untrained network, and a rule that takes overtime.
  - A reward per level of the worker objective.
  - Thesis sections affected: none written yet.

## 2026-11-23 (98) — RL step R1: features — uncommitted

- **Decided (user):** do R1. Training may move to Kaggle if it takes long.
- **Decided (Claude):**
  - 18 scale-free features per candidate: times in units of $\bar p$, loads relative to their mean, some values
    relative to the other candidates, two global values.
  - No order or step identity, so the policy can transfer across instances.
  - `DispatchState.worker_load` shares the dispatcher's own list.
  - Symbols $\mathcal{C}_\zeta$, $\bar p$, $\mathrm{ft}$. Policy and parameter symbols come with R2: $\pi$ (plan),
    $\theta$ (lexicographic weights), $\omega$ and $\phi$ are taken.
- **Done:**
  - `planners/rl_features.py` (`Featurizer`, `NAMES`, `FEATURE_VERSION`).
  - `DispatchState.worker_load`.
  - `tests/test_rl_features.py` (7 tests).
  - Docs: [16](16_rl.md) new; [11](11_dispatching-rules.md) §5; [notation.md](notation.md); README;
    [references.md](references.md).
- **Found:** `dispatch_speed.py` gives all 1710 plans equal; a resumed run sees the same worker loads as the
  uninterrupted one; 1930 tests pass.
- **Open:**
  - R2: policy and training. A script that runs standalone, so it can also run on Kaggle (`uv sync`, CPU or GPU).
  - Thesis sections affected: none written yet.

## 2026-11-23 (97) — RL step R0: PyTorch as a dependency — uncommitted

- **Decided (user):**
  - Move to RL.
  - No time-based commitment for MCTS: the cut runs of (96) came from the load on the laptop.
  - Add PyTorch.
- **Decided (Claude, stated to the user):**
  - The RL plan: a policy on the `choose` hook that scores each eligible candidate with a small MLP, then a softmax.
    REINFORCE or PPO; reward relative to the best rule plan.
  - Training instances from the generator, disjoint from the evaluation instances (dental examples, Fidentis).
  - Weights as `.npz` with `allow_pickle=False`, no `torch.save` (pickle).
  - torch pinned to the CPU index on every platform. The PyPI build pulled 15 CUDA packages for Linux (Slurm);
    the policy is small.
- **Done:** `uv add torch` (2.15.0, `+cpu`); `[tool.uv.sources]` / `[[tool.uv.index]]` "pytorch-cpu" (explicit) in
  `pyproject.toml` as in the uv guide "Using uv with PyTorch"; `uv.lock`.
- **Found:** torch 2.15.0 has wheels for Python 3.14 on win-amd64; the lock has no CUDA package any more.
- **Open:**
  - R1: features, worker loads in `DispatchState`.
  - R2: policy and training.
  - R3: `rl_planner`, `PolicyConfig "rl"`, tests.
  - R4: evaluation, `math/16_rl.md`.
  - Thesis sections affected: none written yet.

## 2026-11-22 (96) — MCTS step M4: overtime in the action — uncommitted

- **Decided (user):** do overtime in the action.
- **Decided (Claude):**
  - An overtime allowance only matters through the earliest start it allows. So the dispatcher offers each waiting
    candidate a second time with its earliest start under the calendar's maximum overtime, if that is earlier and
    within the reach.
  - The reach stays the one without overtime.
  - One level, $\overline{\mathrm{ot}}$; rollouts never use overtime; `MctsParams.overtime = True` by default, on a
    par with the GA's overtime keys.
- **Done:**
  - `dispatching.py`: `overtime_option` (candidates $(t', o, m, p, L)$, allowance per operation in the checkpoint).
  - `mcts.py`: keys with the allowance; overtime variants ranked right after their own candidate; rollouts without
    overtime.
  - `notebooks/mcts_compare.py`: MCTS with and without overtime; $N^{\mathrm{it}}$ from half a decode.
  - Tests: hand case `late_pack` in `tests/test_dispatch_choose.py` and `tests/test_mcts.py`; feasibility and
    resume on dental workers; negative tests.
  - Docs: [11](11_dispatching-rules.md) §5, [15](15_mcts.md) §2, §3, §5b, §6.
- **Found:**
  - Without the option, `dispatch_speed.py` gives all 1710 plans equal.
  - Overtime improves MCTS where it was not cut: worker objective on dental workers 1.679 against 1.736 for the
    rule; balanced 24510 against 24640.
  - On dental example and Fidentis the predicted $N^{\mathrm{it}}$ was too high. The time limit cut the search
    (51 of 132, 29 of 90 decisions), so those rows do not measure overtime.
  - The GA stays far ahead on the worker instances. MCTS is limited by its budget there (1–2 iterations per decision).
- **Open:**
  - Time-based commitment instead of a predicted $N^{\mathrm{it}}$.
  - Cheaper rollouts.
  - Whether MCTS should stay a planner of the thesis or become a baseline next to the GA (user).
  - Thesis sections affected: none written yet.

---

## 2026-11-22 (95) — Resumable dispatcher; MCTS resumes at the root — uncommitted

- **Decided (user):** the resumable dispatcher first, then overtime in the MCTS action. Claude had recommended
  overtime first and measured the expected gain beforehand: about 2× on the worker instances.
- **Decided (Claude):**
  - Keep `dispatch_plan`'s nested functions and gather the mutable state in a `Checkpoint`, instead of rewriting
    the dispatcher as a class; that is the smaller diff.
  - The pause lies before an iteration's choice, which reruns on resume.
  - A resume checks that the arguments are identical.
- **Done:**
  - `planners/dispatching.py`: `Checkpoint`, `dispatch_until`, `dispatch_plan(..., resume=)`; core `_dispatch`; the
    setup runs only without `resume`.
  - `planners/mcts.py`: the root's checkpoint; rollouts resume from it.
  - Tests in `tests/test_dispatch_choose.py`.
  - [11](11_dispatching-rules.md) §5, [15](15_mcts.md) §5, both change logs.
- **Found:**
  - `notebooks/dispatch_speed.py` against the version before: all 1710 plans equal, decode time unchanged.
  - Resuming at any decision gives the uninterrupted plan, also from a DES snapshot with GA keys.
  - MCTS gives the same plans as before on dental example, Fidentis and dental workers, 1.9–2.1× faster. The
    estimate from the share of a decode spent before a decision was 2.0–3.3×.
- **Open:**
  - Overtime in the MCTS action (M4). The overtime list is read when an operation is placed, so the tree can set it
    per decision; with a checkpoint it must be copied with the state.
  - Rerunning `notebooks/mcts_compare.py` after M4.
  - Thesis sections affected: none written yet.

## 2026-11-22 (94) — MCTS step M3: comparison at equal wall time — uncommitted

- **Decided (user):** do M3.
- **Decided (Claude, stated to the user):**
  - 60 s and one core per run.
  - Makespan on four cases; the worker objective only on dental workers, because Fidentis has no due dates.
  - GA in three variants (all keys / no overtime / no overtime and no delay), the overtime keys zeroed in the script
    around `decode`, with no change in `src`, to see whether overtime explains the GA's lead.
  - MCTS $N^{\mathrm{it}}$ derived from the budget.
- **Done:** `notebooks/mcts_compare.py`, `notebooks/results/mcts_compare.json`, [15](15_mcts.md) §5a.
- **Found** (details in [15](15_mcts.md) §5a):
  - MCTS is best on dental example (1122 against GA 1126–1130).
  - Overtime explains most of the GA's lead on the worker instances. Without overtime the GA is behind MCTS on
    dental workers (makespan).
  - In the same action class the GA stays clearly ahead on balanced: join and partner steering, or the search; this run does not separate them.
  - MCTS on dental workers gets 1–2 iterations per decision (0.2 s per rollout).
  - CP-SAT on one thread: no plan for Fidentis in 60 s. On dental workers it does not improve the hinted rule
    plan; once it was worse than the hint, once a level failed under load.
  - The first rerun crashed on that failure; the script now records it.
- **Open:**
  - M4: overtime as part of the action (this comparison supports it), and/or a resumable dispatcher (cheaper rollouts).
  - A GA "no overtime, no delay, greedy join" variant would separate join steering from search on balanced.
  - The CP-SAT hint with lexicographic levels.
  - Thesis sections affected: none written yet.

---

## 2026-11-22 (93) — MCTS step M2: the planner — uncommitted

- **Decided (user):** do M2.
- **Decided (Claude, stated to the user):**
  - Root commitment as in Li et al. 2021 (`7VCTD9GM`, p. 4).
  - UCB selection on values normalized over the search.
  - Fixed-width expansion ($N^{\mathrm{wid}}$) in rollout-rule order; rollout with the best joint rule.
  - Commitment to the child with the best value seen.
  - Incumbent from the warm start and the 15 rule plans.
  - No randomness, and the iteration limit decides the result, as with the GA's generations.
  - Default $\beta = \sqrt 2$ (UCB1 form) after a sweep; the UCB1 source is not in the library, **[uncertain]**.
- **Done:**
  - `planners/mcts.py`.
  - `ga.budget_excess` extracted and shared with the GA.
  - Planner `"mcts"` with `PolicyConfig.iterations`; the digest leaves it out where unset (all 7 configuration
    hashes unchanged).
  - `tests/test_mcts.py` (23 tests) and two more in `tests/test_experiment.py`.
  - [15](15_mcts.md) new; [notation.md](notation.md) ($\mathcal{U}$, $\vartheta$, $N^{\mathrm{it}}$, $N^{\mathrm{wid}}$,
    $N^{\mathrm{vis}}$, $\bar f$, $f^{\min}$, $f^{\max}$, $\beta$; $\omega$ and $c$ were taken).
  - [references.md](references.md) (Lv et al. 2025; Li et al. 2021 usage); README; [07](07_order-arrivals.md) §6.
- **Found:**
  - At $\beta = 0.5$ the search never left the rule's first decision on toy-dag-3x4 within 200 iterations: one
    makespan unit spans the whole normalized range. At $\beta = \sqrt 2$ it found the optimum 11 with 100 iterations.
  - Hand case: all rule plans 12; 108 non-delay plans enumerated, best 11 = CP-SAT optimum.
  - On toy-3x3 the optimum 10 needs a delay: the best of all 174 non-delay plans is 11.
  - Dental example (makespan, $N^{\mathrm{it}} = 10$): MCTS 1122 against the best rule 1138 and CP-SAT 1251 at
    10 s, in 10 s and 1336 evaluations.
  - mk01: 42, as the rules (CP-SAT 40).
- **Open:**
  - M3, the comparison at equal wall time against the GA and CP-SAT with the worker objective, including tuning
    $N^{\mathrm{it}}$, $N^{\mathrm{wid}}$, $\beta$.
  - M4 (overtime in the action) after M3.
  - Thesis sections affected: none written yet.

---

## 2026-11-22 (92) — MCTS step M1: candidate hook in the dispatcher — uncommitted

- **Decided (user):** merge the main session's branch (`2031859`, join key) into this worktree, then start M1.
  **Decided (Claude):**
  - The hook also gets `DispatchState`: the equivalence test needs it for fifo/mwkr/lrp, and a learned policy needs it
    for its features.
  - Load and s-batch partners stay with the sequencing rule.
- **Done:**
  - Merge with the conflicts in [14](14_genetic-algorithm.md) (change log) and this protocol resolved; (86) of this
    session renumbered (91).
  - `dispatch_plan(..., choose=)`.
  - `tests/test_dispatch_choose.py` (69 tests).
  - [11](11_dispatching-rules.md) §5 and change log.
- **Found:**
  - Decision depth (iterations with more than one candidate) is 133 on dental example and 174 on dental workers, not
    the about 290 assumed in (91). Mean candidates per decision: 3.9 and 8.8; maximum 12 and 39.
  - So at about 0.1 s per rollout on dental workers, 60 s gives about 3 iterations per decision and 300 s about 17.
  - The width cap ω matters there.
- **Open:**
  - M2 (`planners/mcts.py`) waits for approval.
  - The uncommitted changes in the main session's worktree (objectives, DES, `test_expected_objective.py`) are not
    merged.

## 2026-11-22 (91) — RL/MCTS discussion, GA evaluation cost, planner "ga" in the experiments — uncommitted

- **Decided (user):**
  - An RL planner should be an alternative to CP-SAT and the GA that builds the plan step by step from the snapshot.
  - Order: an MCTS planner first, then an RL policy on the same step interface.
  - Profile the GA before the MCTS step.
  - Add the GA as a planner to the experiment configuration.
- **Decided (Claude, stated to the user):**
  - The MCTS plan:
    - M1: a candidate hook `choose` in `dispatch_plan`;
    - M2: `planners/mcts.py`, a root-commit UCT as in Li et al. 2021 (Zotero `7VCTD9GM`, p.4), with the rule plans as incumbent;
    - M3: a comparison at equal wall time;
    - M4: overtime in the action, only if M3 needs it.
  - RL starts only after a dependency decision (PyTorch on Python 3.14) and stores models without pickle.
  - For the GA in experiments, a generation limit decides the result, so runs are reproducible as with CP-SAT's
    deterministic limit. `time_limit` is the safety net.
- **Done:**
  - `objectives._over`: the weight of a lexicographic level is cached per instance (one entry, by identity).
  - `PolicyConfig.planner` gains `"ga"`, and `PolicyConfig.generations` is required for it.
  - `run_one` builds `ga_planner(objective, GaParams(generations, time_limit, seed))`.
  - `ExperimentConfig.digest` leaves out an unset `generations`.
  - `ga_planner` reports `wall_limited`.
  - Tests: `test_lexicographic_weight_follows_the_instance`, `test_ga_policy_runs_and_repeats`,
    `test_generations_only_and_always_for_ga` (3 negative cases).
  - Docs: [14](14_genetic-algorithm.md) §3b and change log, [07](07_order-arrivals.md) §6 and change log.
- **Found:**
  - On the dental workers instance a 10 s GA spent about 6.7 s recomputing `horizon_bound` / `serial_end` in
    every `evaluate`. Without the profiler it did 72 evaluations and 0 generations; after the fix, 152
    evaluations (machine loaded, times vary). That is still 0 generations, because seeding alone needs 100 decodes.
  - The remaining cost is `dispatch_plan` (worker gap search, `earliest`).
  - Rollout cost per decision for MCTS on that instance: about 0.2 iterations per decision at 10 s, about 1 at 60 s.
    So MCTS v1 needs minutes or a faster decoder to beat its rollout rule there.
  - The digests of all 7 configurations in `experiments/` are unchanged; checked against the version before.
- **Open:**
  - The GA's generation limit and time budget for the experiments (start plan vs rescheduling); no configuration uses `"ga"` yet.
  - MCTS step M1 waits for approval. `"mcts"` joins `PolicyConfig` with M2.
  - Thesis sections affected: none written yet.

---

## 2026-11-24 (90) — Endless loop in the calendar repair for long shares (found by the drift trigger) — commit 4bc202c

**Decided.** User: run notebook 09 §8 (rescheduling on drift, `max_objective_change=1`) on the home PC; after it was
killed, find the memory growth first, at most 3.5 GHz, a 500 MB limit per probe; then a guard in the repair, and
for the bug: the break behind the share plus overtime for a long share (2026-11-24). Own: probe each episode in its
own process with a memory limit and a stack dump instead of the notebook's process pool.

**Done.** Probes (scripts in the session scratchpad, not in the repository): 21 of the 24 drift episodes one per
process with peak memory, every CP-SAT model exported before its solve, the Python stack dumped twice at the
limit. Fix in `planners/repair.py` (`_calendar.fit`): the pending break moves behind a share that would leave the
day behind it (within the window, clear of the frozen part); a share longer than every part without overtime gets
overtime up to the window; the inner loop over days stops after two weeks with `ValueError`. Four tests in
`tests/test_repair_calendar.py` (break behind the share, overtime for 330 minutes, a 200-minute share keeps its
break, the guard on a calendar outside the validation); the 300-minute case hung before the fix. Docs:
[05](05_rescheduling-frozen-part.md) §2 "Long shares", change log.

**Found.**
- The 9.3 GB that the kernel's OOM killer stopped (home PC, 2026-11-22 20:27) was no leak and not CP-SAT: in
  CP-SAT, seed 4, bind all, the repair after a rescheduling looped over days without end, `break_at` adding a break
  per new day (≈ 8 MB/s at a standing DES clock). Both stack dumps: `repair_plan` → `shift_repair` → `fit` →
  `break_at`. The trapped CP-SAT model (20,799 variables, 5th lexicographic level) solves alone in 48 s at 266 MB.
- Cause: the validation admits shares up to 390 minutes (longest share, [04](04_workers.md)), the repair's `fit`
  only 270 (break at 12:00, no overtime on a day without planned overtime). The guard of two weeks sat only in the
  outer loop.
- Every other probed episode peaks at 105–281 MB. The episode is not reproducible across runs and machines: CP-SAT,
  seed 1, bind all had 14 reschedulings on the home PC (Linux) and 49 on the laptop (Windows), no wall limit hit;
  seed 4 blew up at the 36th, 41st and 15th rescheduling in three runs, even on one machine. Source not found:
  CP-SAT's search, or an iteration order that depends on Python's hash seed **[uncertain]**.

**Open.** §8 of notebook 09 must be rerun with the fix (all episodes, including the 21 probed ones, since the
repair changed); the diagnostic run with the guard named the real share: `O4/grind`, 280 minutes, worker B, from
t = 36105 (within 271–300, so rule "break behind the share"); the episode's run with the fix (module override from `/tmp`) was stopped
for a shutdown at 33 reschedulings, t = 25047, 246 MB, no error (logs: home `~/probe-2026-11-24/diag2.log`); a
second run with the fix finished: 43 reschedulings, 32 tardy days, last decision at t = 36232, peak 314 MB, no
error (home `/tmp/probe/diag3.log`); since episodes are not reproducible, this does not show that the run met the
O4/grind share again; the probes `CP-SAT_3_4` (stopped unfinished), `GA_3_1`–`GA_3_4` and `GA_all_4`
(done, 155–210 MB, old repair) are in the same folder; the dispatching rule's
`next_start` rejects the same shares ("longer than both parts") instead of planning them; `scripts/home-run.sh`
asks `systemd-inhibit` for `sleep:idle`, which polkit refuses over SSH without sudo (only `idle` works; with sudo it
worked, user); math/14 §5f and the §8 findings. Reproducibility across machines: not pursued, all experiments run
on the home PC (user, 2026-11-24). Rerun (own choice): §6 `rescheduling.json` and §7 `history.json` are recomputed
together with §8, since both go through the repair and §8 compares with §6; the old caches are kept in home
`~/probe-2026-11-24/old09/` (and in Git at `4c1f3cd`). Rebuild done on the home PC (2026-11-24, §6 20 min, §7 12
min, §8 4 h): §6 differs from the old cache in 26 of 48 episodes (e.g. rate 0.6, bind all, CP-SAT, seed 4: 15 → 55
tardy days). Not the fix: four of these episodes rerun on the PC in one process with the old `repair.py`
(`a21aa76`) give exactly the new values, objective included, and the same four rerun with the fix reproduce the
new cache; the old cache came from another machine (same OR-Tools 9.15.6755 and NumPy 2.5.4, Python 3.14.3 vs
3.14.10, Windows vs Linux), and even a rule episode differs, so the start plan or the DES already differs across
machines (cause not pursued, see above). Pitfall: a module override does not reach `ProcessPoolExecutor` workers
under Python 3.14 (`forkserver`), so such checks must run in one process. §8, rate 1.0, mean tardy days over 4
seeds without / with the trigger: bind all CP-SAT 35.0 / 25.8, GA 16.8 / 4.8, rule 40.5 / 39.5; norm 3 d CP-SAT
32.8 / 19.0, GA 27.5 / 19.8, rule 36.2 / 32.8; reschedulings up to 187 instead of 5 and planner time about 10–30
times as high for CP-SAT and the GA.

---

## 2026-11-22 (89) — The plan over time: animation and metric history (notebook 09 §7) — uncommitted

**Decided.** User: use the plan history for visualizations first, an animation of the evolving plan including the
finished operations, and plots of the metrics over time. Own: rows per order (a carrier or run operation in the row of
every order it serves), finished operations as realized, the part after the due date in orange (planned) or light
orange (finished); one frame per day at 12:01 (after the nesting batch); GA against CP-SAT on seed 1, bind all, rate
1.0 (where they differ most); metric histories for rate 1.0, seeds 1 and 4, both releases, all planners.

**Done.** `viz.plan_at(history, t)` and `viz.plot_plan_state(ci, plan, realized, t, ax, t_max)` with two tests
(`tests/test_viz.py`: change sets applied up to t; split at the due date, finished as realized, late finished light
orange). `resched_run(..., history=True)` returns the plan history, the final instance and the realized schedule.
Notebook 09 §7: cached histories (`notebooks/results/09/history.json`, 4.5 MB; full change sets only for the two
animated episodes), the animation as an embedded player (25 frames), step plots of planned tardy days and makespan,
findings. Docs: [14](14_genetic-algorithm.md) §5e, change log.

**Found.** Seed 1, bind all: the GA's plan holds 1 planned tardy day from day 2 on; the rule's climbs to 22 by day
10.4; CP-SAT's reschedulings lower it (3 at days 9.2 and 10.2), but the repairs right after raise it again (9, then 14
at day 15.4 and 18 at day 17.4), since disturbances trigger no rescheduling. Under the norm the planners stay close
(at most 3) until the late bindings around day 15; then the GA's plan has the fewest.

**Open.** A rescheduling trigger on the objective (`max_objective_change`) would catch the drift between nesting
times; the animation shows only two episodes; no machine or worker view of the history.

## 2026-11-22 (88) — GA rescheduling with arrivals in the DES (notebook 09 §6) — uncommitted

**Decided.** User: add rescheduling runs to notebook 09 (after finding that no GA run used arrivals or forecasts).
Own (advisor-checked): the arrival episodes of notebook 08 (nesting, bind all or norm 3 d with forecast), rates 0.6
and 1.0, 4 seeds; the same CP-SAT start plan for all planners of a seed; rule SPT/ECT, CP-SAT as in the experiments
(one thread, 5 deterministic seconds per level), GA with 30 generations per rescheduling (generation limit, so
reproducible; 35 to 57 s per call, within CP-SAT's 27 to 176 s); worker objective with a 60-minute buffer; own cache key.

**Done.** `ga_planner.last["wall_limited"]` (`run_metrics` needed it; a missing key crashed the metrics,
mutation-checked); `horizon_bound` computed once per instance object (`objectives.py`; it took 98 % of a lexicographic
evaluation); test `test_ga_reschedules_arrivals_with_nesting` (dental example). `notebooks/ga_runs.py`:
`resched_run`, norm as in notebook 08. `notebooks/build_09_ga.py` §6 (table, tardy-days figure, findings);
`cached` takes a digest. Cell timeout of the notebook runner (`build_08_s_batches_and_forecast.run`) raised from 30
min to 4 h (the rescheduling cell runs about 40 min without output). 1805 tests pass.
Docs: [14](14_genetic-algorithm.md) §5d, change log.

**Found.** Tardy days, means over 4 seeds (rule / CP-SAT / GA): rate 0.6 bind all 12.8 / 5.5 / 1.8, norm 9.0 / 8.8 /
4.0; rate 1.0 bind all 41.5 / 50.0 / 17.8, norm 36.2 / 38.2 / 28.8. The GA is best in every setting, with the
shortest makespan too. CP-SAT is stopped by its deterministic budget (never by the wall clock) and is no better than
the rule above capacity. The norm helps the rule, but makes the GA worse.

**Open.** More seeds and longer episodes (4 to 11 orders); CP-SAT with a larger budget or the GA's plan as hint; the
GA in the experiment CLI (a new policy field changes every configuration hash, handle deliberately); the thesis GA
chapter is not written yet.

## 2026-11-20 (87) — NSGA-II and the join key: four seeds — uncommitted

**Decided.** User: check whether the join key hurts NSGA-II (the fidentis overtime front had got worse in (86)).

**Done.** `NsgaParams.join` (False ignores the join keys, as `GaParams.join`), test
`test_join_keys_reach_the_declined_batch` (hand example 3: front {(15, 0)} with, {(18, 0)} without join keys).
`notebooks/nsga_join_check.py`: fidentis with s-batches, (makespan, overtime), 120 s, seeds 1 to 4, join keys used and
ignored; results in `notebooks/results/nsga_join_check.json`. Docs: [14](14_genetic-algorithm.md) §5b, §5c (new),
§6, change log.

**Found.** With join keys every seed stays on the slower working day (24520 to 24560 fastest); without, seed 1
reaches the faster day (23180), seeds 2 to 4 do not. The earlier 23200 was that seed. On the slower day the fronts
with join keys need less overtime. So no evidence that the join key hurts; NSGA-II at 120 s mostly misses the day
the BRKGA reaches in 60 s. The threshold 1/2 stays.

**Open.** If the fronts go into the thesis: seed NSGA-II with the BRKGA's best plan, or more time and seeds.

## 2026-11-20 (86) — GA join key: a partner may decline an s-batch — uncommitted

**Decided.** User: add the join key (2026-11-20, after notebook 09 showed that s-batches lengthened the balanced
makespan under the greedy join). Own: one key per operation, $\upsilon^{\mathrm{join}}_o \ge 1/2$ keeps $o$ out of
other operations' s-batches, key 0 joins (as encoded, so rule plans keep their batches); the lead's own key is not
asked; p-batches unchanged (a partner adds no length). Not a model change: format, checker, DES and CP-SAT unchanged,
so the Definition of Done does not apply. `GaParams(join=False)` ignores the keys, for the comparison.

**Done.** `dispatch_plan(..., join=None)` (`planners/dispatching.py`: the flag filters the s-batch candidates);
`planners/ga.py`: `N_KEYS = 5`, `decode` reads the join keys (and the overtime keys only from their own slice),
`encode` writes 0, `GaParams.join`. Tests (`tests/test_ga.py`): hand example 3 `join_hurts` (every rule 18, CP-SAT
proves 15, a hand chromosome with J2 declining gives the hand plan, a declining lead changes nothing, the GA finds 15,
with `join=False` 18), all-join equals the greedy plan, all-decline gives no batch of two and replays unchanged,
random join keys change the plan, pass the checker and replay unchanged. Without the filter four of the five new tests
fail (mutation check). 1803 tests pass. Notebook 09 rerun with a third setting "GA greedy join"; tick labels wrapped,
greedy join dotted in the convergence plot, fronts legend moved. Docs: [14](14_genetic-algorithm.md) §2, §3
(join key), §3a ($1/(5\lvert O \rvert)$), §3b, §5 (hand example 3), §5b (new table), §6, change log;
[notation](notation.md) (υ with five parts).

**Found.** Balanced with s-batches: GA 22170 to 22230 on every seed against 23080 to 23130 with the greedy join and
23680 for CP-SAT, level with the GA without s-batches (22180); the GA forms fewer batches (20 against 34). So
s-batches no longer cost makespan, but do not shorten it either; their saving is worker minutes. Fidentis: no clear
effect. NSGA-II's fidentis overtime front got worse in this run (24540 at 50 against 23200 at 10 with four keys).

**Open.** Whether the declining half of random vectors hurts NSGA-II (several seeds, or a lower threshold); a
join decision per pair or per lead; the warm start does not encode declines; the lexicographic objective and the DES
comparison as before. Thesis: the GA chapter is not written yet, nothing to update.

## 2026-11-20 (85) — Decoder: fewer calls in the gap search — uncommitted

- **Decided (user):** try both follow-ups from (83): `part_fits` called less often, and a fast path for
  `calendar.shift_window` (the user approved the change outside `dispatching.py`).
- **Done:**
  - `planners/dispatching.py`: `part_fits` cached; the `window` wrapper removed.
  - `calendar.shift_window`: `day_index`, `day_start` and `is_working_day` inlined, the day's 00:00 carried
    forward; the same loop, results and errors.
  - `notebooks/dispatch_speed.py`: also loads the old calendar and compares 200,000 random `shift_window` calls.
  - [11](11_dispatching-rules.md) §5 "Speed" item 3, timing table and change log.
- **Found:**
  - All 1710 plans are still identical to the version before (83), and the 200,000 calls to the old
    `shift_window`; 1798 tests pass.
  - Gain over (83): about 1.2× on dental workers and 1.3× on Fidentis, of which about 1.1× comes from `part_fits`.
    Against the version before (83): dental workers 4.9×, Fidentis 2.4×, Brandimarte 1.5–1.8×.
  - Absolute times varied up to twofold between runs (machine loaded), ratios within a run did not.
  - `map` would not help: every hot loop calls a Python function, and there `map` is slower than a comprehension
    on Python 3.14.
- **Open:** nothing for the decoder. Thesis sections affected: none written yet.

---

## 2026-11-20 (84) — Delay map, stability objective, balanced instance, notebook 09 — uncommitted

- **Decided (user):** decoder speed-up in its own session (done there, (83)); a delay of median about 10 and maximum
  about 100 minutes; an instance without one clear bottleneck; a notebook with convergence and Pareto fronts.
  **Decided (Claude, stated to the user):** $D_\zeta = \operatorname{round}((D^{\max}+1)^{\upsilon^{\mathrm{del}}_\zeta}
  - 1)$ with $D^{\max} = 100$ (median key 9 minutes); the balanced instance as the Fidentis case with a third
  worker, built in the notebook (no new data file); stability for NSGA-II as `start_deviation(reference)`.
- **Done:** `ga.delay`, `GaParams.delay_max`, `NsgaParams.delay_max` (replace `delay_unit` and the factor);
  `objectives.start_deviation`; tests (delay map by hand, start deviation by hand, stability front);
  `tests/test_math_notes.py` reads raw bytes (a lone `\r` from a mangled `\rvert` slipped through `read_text`;
  mutation-checked); `notebooks/ga_runs.py`, `notebooks/build_09_ga.py`, `notebooks/09_ga.ipynb`. Deb et al.
  (2002) checked: test functions SCH, FON, POL, KUR, ZDT, real- and binary-coded variants (pp. 187–189); their
  operators still not legible. Wu et al. (1993) read (efficient frontier, pp. 4–7). [14](14_genetic-algorithm.md)
  §3, §3a, §5b, §6; [08](08_serial-batches.md) (bottleneck claim corrected, CP-SAT hint); notation ($D^{\max}$
  replaces $\alpha^{\mathrm{del}}$, $p^{\max}$); references. 1798 tests pass.
- **Found:** the mill is not the only bottleneck of the Fidentis case: the workers need more calendar days (12.2
  against 9.5); the earlier reason in [08](08_serial-batches.md) came from SPT/ECT, the weakest rule. CP-SAT with
  s-batches depends on its hint (23110 with the best rule plan, 24500 with SPT/ECT). GA level with CP-SAT on fidentis,
  better on balanced with s-batches, worse on balanced without. s-batches lengthen the balanced makespan for both
  planners. The logarithmic delay no longer hurts, but gains nothing under makespan.
- **Open:** the greedy join (a join key, or declining partners) on instances like balanced; GA and CP-SAT under the
  lexicographic objective and in the DES; overlapping labels in `plot_days`; `shift_window` as the next decoder
  cost ((83)). Thesis sections affected: none written yet.

---

## 2026-11-20 (83) — Faster dispatching rule and GA decoder, plans unchanged — uncommitted

- **Decided (user, via the GA session):** make `dispatch_plan` faster without changing any plan it produces.
  **Decided (Claude):** two changes, measured one at a time. A cached start is reused only where the
  monotonicity argument in [11](11_dispatching-rules.md) §5 "Speed" shows it to be exact; otherwise it is
  recomputed.
- **Done:** `planners/dispatching.py`:
  - `busy_clash` (bisection, bounded by the longest booking per worker);
  - the break tested on its own;
  - a running latest end for `worker_start`'s limit;
  - `earliest` caches each candidate's start and recomputes it when its base leaves the range from the cached base
    to the cached start, or when a new booking of a qualified worker overlaps one of its shares at the cached start.

  Also `notebooks/dispatch_speed.py`, the equality check and timing against a copy of the old module, and
  [11](11_dispatching-rules.md) §5 (paragraph, timing table) and its change log.
- **Found:** all 1710 compared plans are identical, and so are the errors. They cover 18 instances: toys, mk01–mk10,
  both dental examples, the s-batch instance; each with the rules, random chromosomes, and 3 disturbed DES
  snapshots. Per decode, dental workers went from 143 to 35 ms (4.1×), Fidentis from 38.6 to 19.0 ms (2.0×),
  Brandimarte 1.6–1.9×. A cache invalidated by any booking of a candidate's workers barely hit on the dental
  example (4 workers shared by nearly all operations). Only the overlap test pays off.
- **Open:** `calendar.shift_window` is now the largest single cost on worker instances (about a quarter of the
  decode on dental workers). Not touched: it is shared with the repair. Thesis sections affected: none written yet.

---

## 2026-11-20 (82) — GA questions answered; one source claim corrected — uncommitted

- **Found (Claude):** the claim in [14](14_genetic-algorithm.md) §3a and `planners/nsga2.py` that Deb et al.
  (2002) use real-coded and binary operators was written from memory; Zotero was offline, so it could not be
  checked. Now marked **[uncertain]**.
- **Decided:** nothing new; the answers (change budget, Pareto front, decoder speed, operators, stability objective,
  delay scale) are in the session. Proposals for the user: incremental candidate starts in the decoder; a
  logarithmic delay map with a shorter maximum.
- **Open:** check Deb et al.'s operators in the text when Zotero runs; decision on decoder speed-up and delay map.

---

## 2026-11-19 (81) — GA against rule and CP-SAT on the Fidentis case — uncommitted

- **Decided (user):** compare GA, rule and CP-SAT on the Fidentis case. **Decided (Claude):** static, makespan,
  10 orders, 60 s per GA run as CP-SAT in notebook 08, 6 seeds in parallel, with and without the delay window;
  results stored in `notebooks/results/ga_compare.json` (digest, `RECOMPUTE=1`), CP-SAT and SPT/ECT from notebook
  08's stored run.
- **Done:** `notebooks/ga_compare.py`; [14](14_genetic-algorithm.md) §5a (table, findings, limits), change log.
- **Found:** with s-batches the GA without delay reaches 23100–23460 on all 6 seeds against CP-SAT's 24500 (one
  core against 12 threads); without s-batches its best run (23100) is level with CP-SAT (23080). The delay window
  with $\alpha^{\mathrm{del}} p^{\max}$ = 2853 minutes makes the GA worse in both variants. The makespan moves in
  steps of about a working day. Only 3–11 generations ran (12 parallel runs slowed each decode about threefold),
  and several runs were still improving. SPT/ECT is the worst of the 15 rules (best LRP 25980, MWKR 24850).
- **Open:** delay scale (logarithmic or per step) before the experiments; longer runs or fewer parallel runs;
  the comparison under the lexicographic objective and in the DES. Thesis sections affected: none written yet.

---

## 2026-11-19 (80) — GA steps 3 and 4: rescheduling planner, NSGA-II — uncommitted

- **Decided (user):** do steps 3 and 4, then summarize. **Decided (Claude, stated in the summary):** the change
  budget as a rank (changes beyond $\kappa$ first, then the objective), not as a penalty weight; warm start = the
  current plan encoded and decoded first; no population kept between reschedulings; the time limit checked after
  every decode (a cut generation does not count); NSGA-II as its own module over the GA's keys and decoder, with
  uniform crossover and key mutation (own operators for random keys), no change budget, not a DES planner.
- **Done:** `solve_ga(..., snapshot, current, change_budget)`, `ga_planner`, `encode` for plans that lack arrived
  operations, `rule_plans` lazy; `planners/nsga2.py` (`dominates`, `non_dominated_fronts`, `crowding_distances`,
  `nsga2`). Tests: zero disturbance of GA plans (toy, toy-workers, s-batches), GA reschedulings in the DES from
  snapshots, change budget 0 keeps every machine where the unbudgeted GA moves two (mutation-checked), warm start
  decoded first under a time limit; NSGA-II fronts and crowding by hand, the (makespan, overtime) front
  $\{(600, 30), (1530, 0)\}$ of the late pack, feasible and mutually non-dominated fronts.
  [14](14_genetic-algorithm.md) §3, §3a, §3b, §5, §6, §7, change log; [05](05_rescheduling-frozen-part.md)
  (budget for the GA); [references.md](references.md) (Deb et al. 2002 now read: pp. 183–186, 192); README.
- **Found:** the first budget test passed with the budget ignored (on b1 × 2 the GA keeps every machine anyway);
  with b1 × 3 the unbudgeted GA moves two machines, so the test now shows both sides. The infinite crowding
  distance of the extremes is not legible in the extracted text of Deb et al. **[uncertain]**.
- **Open:** run GA and NSGA-II on the Fidentis case (experiments: time limit per rescheduling, delay scale,
  parameters, parallel evaluation); stability as an NSGA-II objective (needs a reference plan as an `Objective`);
  decoder speed. Thesis sections affected: none written yet.

---

## 2026-11-19 (79) — `experiment run`: one run per worker at a time — uncommitted

- **Found (user, home PC):** after 7.5 h only 2 of 4 workers busy for 3 h, 18 runs left, almost all
  `hindsight+thresholds`. Cause: `Pool.starmap` default chunksize (ceil(n / (4 · processes)), 7 for 110 runs) gives
  each worker a block of neighbouring indices; the hindsight runs are neighbours in `tasks`, so a few workers hold
  them in sequence while the others are done.
- **Done (Claude):** `simulation.experiment.run` passes `chunksize=1`. Results unchanged (runs are independent);
  only the order of work across workers changes. `tests/test_experiment.py` 5 passed.
- **Open:** the PC run started with commit 9532032 keeps the old chunking until restarted.

## 2026-11-19 (78) — GA step 2: overtime key — uncommitted

- **Decided (user):** continue with step 2; NSGA-II as an offline trade-off analysis (step 4); a logarithmic map of
  the delay key as one option for the delay scale. **Decided (Claude, stated to the user):** the decoder stays one
  function (`dispatch_plan` with optional `delay` and `overtime`; `ga.decode` is the GA's thin front end) instead
  of a copy for the GA, so rules and GA share every constraint; the overtime key is an allowance per operation,
  $\mathrm{ot}^{\mathrm{al}}_o = \operatorname{round}(\upsilon^{\mathrm{ot}}_o \overline{\mathrm{ot}})$, not per
  worker and day (own); an s-batch is booked with the chosen operation's allowance.
- **Done:** `dispatch_plan(..., overtime=None)` (`ot_of`, `part_fits`, `free_from` with the extended shift end,
  `pick`/`take_workers` with the allowance; rejected above $\overline{\mathrm{ot}}$); chromosome with
  `N_KEYS = 4`; tests: `late_pack` by hand (allowance 30 ends Monday 18:00, 29 waits for Tuesday, 0 = rule plan),
  GA under makespan takes the overtime, under the overtime objective avoids it; s-batch instance with calendar
  where random chromosomes plan overtime next to batches, checker clean; mutation check of the batch allowance
  (two tests fail without the fix). [14](14_genetic-algorithm.md) (keys, decoding, objective, hand example 2,
  open points, change log), [11](11_dispatching-rules.md), [notation.md](notation.md)
  ($\mathrm{ot}^{\mathrm{al}}_o$, $\upsilon^{\mathrm{ot}}$), README.
- **Found:** a profile of one decode: the dental workers example (40 orders, 14 machines, 4 workers) calls the
  worker gap search `free_from` 17496 times, the Fidentis case (10 orders, 3 machines, 2 workers) 2562 times: the
  decoder recomputes the earliest start of every ready candidate in every iteration, so its cost grows with the
  number of orders in parallel, not with the number of operations. $p^{\max}$ on the Fidentis case is the print
  (1902 minutes).
- **Open:** step 3 `ga_planner` (snapshot, warm start, change budget, time check during seeding); step 4 NSGA-II;
  delay scale (per step, per machine, logarithmic); decoder speed-up (incremental candidate starts) if the
  experiments need it. Thesis sections affected: none written yet.

---

## 2026-11-19 (77) — GA step 1: BRKGA with priority, machine and delay keys — uncommitted

- **Decided (user):** start the GA; machine keys for every operation with a choice (also for future machine
  set-ups, not only Brandimarte); the delay key in step 1 (waiting to assemble batches), not as a later option;
  measurements on the Fidentis case postponed to the experiments; the run time noted for them. **Decided (Claude,
  stated to the user):** random keys decoded by the existing dispatcher (no second schedule builder); BRKGA
  generation scheme and its parameter values from Gonçalves et al. (2011); the delay per scheduling iteration as
  in Gonçalves et al. (2005); a single lexicographic objective in the DES, NSGA-II only as a possible offline
  analysis (pending the user's view); overtime as a separate key in step 2 (a delay alone never plans overtime).
- **Done:** `dispatch_plan(..., delay=None)` with the delay window; `planners/ga.py` (`GaParams`, `decode`,
  `encode`, `rule_plans`, `solve_ga`); `tests/test_ga.py` (zero delay = non-delay plan on toy, mk01 and dental
  instances; hand instance `wait_for_batch`: every rule 11, CP-SAT and GA 10, hand chromosome batch at $[2, 10)$;
  checker on GA plans and on random chromosomes; GA never worse than the best rule; same seed same plan; machine
  key; encode; negative tests of `GaParams`). [14](14_genetic-algorithm.md) new; [11](11_dispatching-rules.md)
  §1 and change log; [notation.md](notation.md) (υ, ζ, $D_\zeta$, $p^{\max}$, $\alpha^{\mathrm{del}}$,
  $\alpha^{\mathrm{in}}$, $N^{\mathrm{pop}}$, $N^{\mathrm{el}}$, $N^{\mathrm{mut}}$); [references.md](references.md)
  (Bean 1994, Deb et al. 2002, Defersha & Rooyani 2020, Gonçalves et al. 2005 and 2011, Zotero key of Lunardi et
  al. 2021); README.
- **Found:** a decode costs 20 ms on the Fidentis case (10 orders) and 150 ms on the dental workers example (the
  rule plan alone takes as long; the delay adds nothing). 30 random chromosomes without the GA reach 24970–32170
  on the Fidentis case against 30730 for the rule (non-delay, before the delay key). $\alpha^{\mathrm{del}}
  p^{\max}$ is 2853 minutes on the Fidentis case: a random delay key looks up to two days ahead. Bean (1994) has
  text only after the user's OCR.
- **Open:** step 2 overtime key; step 3 `ga_planner` (snapshot, warm start, change budget); delay scale on our
  durations and GA parameters in the experiments; waiting reaches only ready partners, membership stays greedy
  ([14](14_genetic-algorithm.md) §6); NSGA-II decision (user). Thesis sections affected: none written yet.

---

## 2026-11-19 (76) — CP-SAT horizon and batch hint, norm retuned, route diagram — uncommitted

- **Decided (user):** of the proposals (horizon, hint of batches, caps, pairing restriction, norm), do the
  horizon, the hint and the norm; caps and pairing restriction not now; then the GA.
- **Done:** `solve` caps the horizon at the hint's end for makespan, with a fallback to the full horizon
  if the capped model has no solution; the hint's s-batches go into the slots ($y$ hints)
  ([12](12_cp-sat.md) §3, tests `test_the_hint_caps_the_horizon...`, `test_an_infeasible_hint_falls_back...`,
  fallback mutation-checked). Notebook 08: forecast = arrival rate, windows 2, 3, 5 days, 16 episodes in a
  process pool; overtime per worker. `diagrams/fidentis-route.mmd` generated by `diagrams/fidentis_route.py`
  (route with the durations of one order of 4 telescopes). `notation.md` and [33](33_order-release-interface.md)
  (N5) no longer say "not implemented" (implemented in step B3, `Nesting.budget`).
- **Found:** horizon and hint change little (CP-SAT with s-batches 24700 → 24500, without 23080; bounds about
  14000). The norm with the rate as forecast cuts tardy days in some episodes (rate 0.6, seed 2: 15 → 6) but tardy
  orders rise and orders wait in the pool; a 2-day window above capacity is worse than binding all. Two seeds are
  too few.
- **Open:** s-batch caps (user, list in the session); CP-SAT slot model; rate sweep for the norm. Next: the GA.

---

## 2026-11-19 (75) — s-batches step 8 and notebook 08: s-batches and forecast on the Fidentis case — uncommitted

- **Decided (user):** step 8 and a notebook showing s-batches and the forecast, with the viz adjusted.
  **Decided (Claude):** the notebook is built and executed by `notebooks/build_08_s_batches_and_forecast.py`
  (jupyter_client; no nbconvert in the project). **Decided (user):** results stored in between, only the plots
  rerun (`notebooks/results/08/*.json` with a digest of the Fidentis parameters, `RECOMPUTE` flag); all cores
  (CP-SAT 12 threads, the 8 episodes in a process pool, `notebooks/forecast_episode.py`): 3:40 min, from the
  stored results 6 s.
- **Done:** `data/generator/fidentis.json` with 12 `s_batch_steps` ([21](21_instance-generator.md) §6);
  `viz.py`: Gantt per machine groups p- and s-batches by `batch_key` and skips worker-only operations (a KeyError
  before), worker rows show one bar per s-batch labelled with all orders, order rows show the batch's worker time
  on every member (`tests/test_viz.py` +1); rule: a batch fits one shift part (`free_from` raised on the Fidentis
  case; test on the tiny instance). [08](08_serial-batches.md) status, §6, §7a; [11](11_dispatching-rules.md)
  §3; [33](33_order-release-interface.md) §6, change log.
- **Found:** s-batches save 675 setup minutes (8 % worker time) with the rule but hardly change the makespan (mill
  bottleneck); CP-SAT is worse with the slots (24700 against 23080 on 12 threads; one thread 26020 against
  22055). The bounds (about 14000) are close to the mill's pure processing time (13732), so the gap is mostly the
  bound (own assessment). The norm with a reserve of one
  default order a day (above the mill's 0.76) and a 2-day window holds orders for up to 13 days and does not
  reduce tardiness; a parametrization issue to be swept.
- **Open:** CP-SAT slot count or hint of batches; norm settings (reserve below capacity, longer window) in the rate
  sweep; overlapping labels of short bars in `plot_days`. Thesis sections that use the s-batch or norm results:
  none written yet.

---

## 2026-11-19 (74) — Experiment command line: continue missing runs per host — uncommitted

- **Decided (user):** after an interrupted run on the home PC, continue only what this machine has not done, with
  a parameter to rerun everything and a selection by name instead of index. **Decided (Claude, stated to the
  user):** `run` continues by default and `--restart` reruns; "done" means row file with the current configuration
  hash and this host name, the commit does not count; a row of another host is rerun and overwritten.
- **Done:** `simulation.experiment.done`, `select`; `run --restart`, `list --missing`, `--policy` and `--seed` on
  `list` and `run` (unknown names rejected). `scripts/home-run.sh` now calls `experiment run` (continues by itself),
  `scripts/home-pc.md` §8 and `scripts/slurm.md` updated. Test
  `tests/test_experiment.py::test_cli_run_continues_missing_runs_of_this_host`; 5 tests in the file pass. `math/07`
  §5 and change log.
- **Found:** on Slurm every compute node has its own host name, so `list --missing` does not apply there; the
  guide uses the `merge` report instead.
- **Open:** rows are still one file per run, not per host, so results of two machines must stay in separate
  result folders (scripts/README.md rule 3).

## 2026-11-18 (73) — s-batches step 6: CP-SAT forms s-batches — uncommitted

- **Decided (Claude, per spec §4 (b)):** slots per family (step, shares, with or without machine), the length
  $C^{\mathrm{slot}}_j = S^{\mathrm{slot}}_j + p^{\mathrm{su}}_s u_j + \sum_o c_{o,j}$ with reified $c_{o,j}$
  (no product $y \cdot x$), one share set per slot, units capacity; batch id = the member with the smallest index.
  No hint of the current plan's batch structure (starts, ends, machines only).
- **Done:** `_s_batch_slots` in `planners/cpsat.py`; members without own C2, machine interval and shares.
  [12](12_cp-sat.md) §3, change log; [08](08_serial-batches.md) status, §5, §6, change log. Tests
  `tests/test_s_batch_cpsat.py` (8); `tiny` takes the number of orders and the plate size.
- **Found:** on three plates (ready 6, 11, 16, setup 9) the optimum 117 batches only O2 + O3; waiting for all
  three costs one minute more (118), all alone 126; the rule finds 117 as well. Worker A is the bottleneck, so
  waiting rarely pays here. Without the slots 6 of 8 CP-SAT tests fail (mutation check).
- **Open:** step 8, measurement on the Fidentis case (s-batch steps in `data/generator/fidentis.json`, digests
  change); the notebook s-batches and forecast with the viz (batch bars without the step in `viz.py`); slot count
  bound (spec §4 (b), [uncertain]) and bound quality on larger instances.

## 2026-11-18 (72) — s-batches step 5: the rule forms s-batches — uncommitted

- **Decided (Claude, per spec §4 (b)):** greedy join without waiting; a mate that does not fit (units, shift) is
  skipped, a later one may still join; batch id = key of the member with the smallest index (unique across
  replans: a started member is never replanned).
- **Done:** `dispatch_plan` joins ready operations of the chosen operation's step on its machine while $n_o$ fits
  $c_s$ and `worker_start` finds the worker free for the batch length at $t$; members get the batch interval, one
  share, the id; machine load counts each member's own work. [11](11_dispatching-rules.md) §3, change log;
  [08](08_serial-batches.md) status, §5, §6, change log. Tests `tests/test_s_batch_rule.py` (21).
- **Found:** with an assignment rule (ECT) the machine is fixed before batching, so two polishings on two tools
  never join; joint selection forms the batch. Same as for the oven p-batch; noted as a limit of the rule.
- **Open:** step 6 (CP-SAT slots with variable length and worker per slot).

## 2026-11-18 (71) — s-batches step 4: DES, snapshot, repair, frozen part — uncommitted

- **Decided (Claude, per spec §4 (b)):** realized batch length = setup with the factor of the first member plus
  each member without setup with its own factor; a batch of one member as before. The batch length is reported as
  C2 (like any duration; a realized schedule deviates there), not as C15.
- **Done:** `s_batch_length`, `batch_key` (`model/compiled.py`); DES `batch_id` state, grouping by id, realized
  and planned batch length (expected end, shift fit), id in `current_plan()`, `realized()`, `grow`; snapshot
  `FrozenOperation.batch` and the batch's expected end; C7 compares the id; rule and CP-SAT keep a frozen batch
  once and with its id; `shift_repair` and the calendar fit with the batch length (`planned_durations`).
  [08](08_serial-batches.md) §5, §6, status, change log; [13](13_des.md) §3; [22](22_scenarios.md) §3. Tests
  `tests/test_s_batch_des.py` (10), C15 length test now C2.
- **Found:** a complete rescheduling before a planned batch starts dissolves it (the rule and CP-SAT form no
  batches until steps 5, 6); a started batch stays. Without the batch id in the snapshot four tests fail
  (mutation check).
- **Open:** step 5 (the rule forms batches: greedy join with units and shift fit; unique batch ids).

## 2026-11-18 (70) — s-batches step 3: checker C15 — uncommitted

- **Decided (user):** steps per secondary part (support removal, grinding, steam, polish_sec) stay per secondary
  part, not per telescope (MES table, [21](21_instance-generator.md) §4a); the telescope count enters only the
  carrier steps (mill, QM, rework) through the part times. Units serve the capacity only, never a duration: a
  batch's length uses each member's own $p_{o,m}$.
- **Done:** `CompiledInstance.s_setup`, `s_capacity`, `units`; C15 `s_batch_violations` (one step, machine,
  workers, start, end; length $p^{\mathrm{su}}_s + \sum (p_{o,m} - p^{\mathrm{su}}_s)$; units $\le c_s$; batch id
  only on s-batch steps); C2 skips members; one machine interval (C5) and one worker share (C12, C13) per batch.
  [08](08_serial-batches.md) §2, §3 (C15), §5, §6, change log; `notation.md` $O_j$, $C^{\mathrm{slot}}_j$. Tests
  `tests/test_s_batch_checker.py` (11, hand batch 55 against 60, makespan 81 against 86); `tiny` in
  `tests/test_s_batch_format.py` takes polishing tools. Mutation checks of the worker and machine dedupe.
- **Found:** non-anticipatory setup needs no constraint of its own: batch availability plus C3, C4. The batch
  symbol $B$ of the step-2 text clashed with the carriers $\mathcal{B}$; replaced by the slot symbols.
- **Open:** step 4 (DES, repair): realized batch lengths, frozen part and forced removals for s-batches.

## 2026-11-18 (69) — s-batches step 2: format, V23, Assignment.batch — uncommitted

- **Decided (user):** `clean` and `blast` take at most 4 plates per s-batch; the other free steps have no
  capacity (answer to the contradiction in spec §0). **Decided (Claude, to confirm):** the duration of an operation
  of an s-batch step stays its singleton time with the setup inside (spec §4 (b) stores it without), so a batch
  lasts $p^{\mathrm{su}}_s + \sum (p_o - p^{\mathrm{su}}_s)$ and nothing existing changes (confirmed by the user,
  name "step" kept); no units $n_o$ (capacity in members); the Fidentis configuration gets its s-batch steps only
  once planners form batches. **Decided (user):** the capacity counts parts, not members: units $n_o$ (part
  operation: its parts; order and carrier operation: 1, the factors of the generator), V23 rejects
  $n_o > c_s$, `instance.units`, tests `test_units_by_hand`, `test_capacity_in_parts`. **Decided (user):** machines allowed (option A): one whole share with or without
  machine, or a machine without worker; no prefix or suffix (that is a run). Steps 3–6 cover machine-bound batches.
- **Done:** new [08](08_serial-batches.md) (prose, durations, V23, implementation, assumptions, sources);
  `SBatchStep`, `Instance.s_batch_steps`, V23 (`_check_s_batch_steps`, `longest_share`),
  `Assignment.batch`, all omitted at their defaults; `CarrierGeneratorParams.s_batch_steps` (pass-through, unknown
  steps rejected); schema 0.8 regenerated. [02](02_instance-validation.md) V23, `notation.md` $c_s$ extended,
  `terminology.md` p-batch / s-batch, README. Tests `tests/test_s_batch_format.py` (15). Mutation check of step 1:
  without the same-step clause in the rule's greedy join, `test_planners_keep_two_steps_apart[rule]` fails.
- **Found:** no existing rule checked that a whole share fits a shift part; V23 does it for s-batch steps only.
  V22 (carrier steps without machine) is in the code but missing in [02](02_instance-validation.md).
- **Open:** step 3 (checker C15). Is schema 0.8 still open, or does the Definition of Done want 0.9 (user)?
  V22 into 02.

## 2026-11-18 (68) — s-batches step 1: batches only within one step — uncommitted

- **Decided (user):** free s-batches across orders are not implemented yet (only the carrier-bound base of
  protocols (62), (63)); implement them along the spec `docs/superpowers/specs/2026-11-17-s-batches-design.md`
  §7, one step at a time. Commit of the nesting work first by the user (`530e309`).
- **Done:** step 1 of §7 (the todo "batches only within one step" of [03](03_carriers.md) §6): $s(o)$ as
  `CompiledInstance.step` (`Node.step` in `operation_graph`); the step in every batch key of the checker
  (`check/feasibility.py`), DES (`planned_batches`), repair, the rule (greedy join, frozen batches) and CP-SAT
  (families, frozen batches). [03](03_carriers.md) C10, §5, §6, status and change log; `notation.md` $s(o)$.
  Tests (`tests/test_batches.py`, +5): step per operation; oven and temper as two batch steps on one oven, where
  a mixed run would pay (41 against 42): the mixed hand plan is C5, rule and CP-SAT keep the steps apart (CP-SAT
  optimum 42), zero-disturbance. The new tests fail on the old code.
- **Found:** the spec named only checker, rule and CP-SAT; the DES, repair and the frozen-part handling of the
  rule and CP-SAT used the same `(machine, start, end)` key and needed the step too.
- **Open:** before step 2, two questions for the user: (1) the spec contradicts itself on capacity ($c_s = \infty$
  in §0, but 4 plates for `clean` and `blast` in the second round; both are carrier steps, so p-batch capacity or
  s-batch capacity?); (2) the spec's migration test on the Fidentis file conflicts with the test rule of
  `CLAUDE.md`, proposed: a dental example, Fidentis only for the measurement (step 8). Step 2 changes the
  generator (`base_durations` split into setup and per unit), so the Fidentis data and pinned digests change.
  `viz.py` still draws batch bars by `(machine, start, end)` (display only).

## 2026-11-18 (67) — Checks of the notes in math/ — uncommitted

- **Decided (user):** an automatic check of the notes instead of a knowledge graph (Claude's recommendation; a
  visual graph is available by opening `math/` in Obsidian).
- **Done:** `tests/test_math_notes.py` (43 cases, 0.3 s): every Markdown link to a file in every note points to an
  existing file; no control characters (tabs, mangled escapes); no symbol registered twice in the own tables of
  `notation.md` (correspondence tables excluded). All pass on the current notes. A planted tab, dead link and
  duplicate symbol each made the matching test fail.
- **Open:** symbols used in formulas but missing in `notation.md` are not checked (too many false positives for a
  pattern match: indices, local symbols, LaTeX commands); section references (§) are not checked.

## 2026-11-18 (66) — Release step B1: keyed scenario streams — uncommitted

- **Decided (user):** implement the norm (N5) first, phantoms later; step B in parts B1–B4, stop after each
  (plan stated by Claude). Commit before step B by the user (`96b5099`).
- **Done:** `sample_scenario(..., keyed=False)` (`src/simulation/sim/scenario.py`): with `keyed=True` every
  operation draws factor and offset from streams seeded by (seed, owner, operation); default unchanged.
  `math/22` §3 (keyed streams, limit of common random numbers for carrier and run operations), §4, change log.
  Tests in `tests/test_scenario.py` (+2): shared operations of Fidentis instances with 3 and 9 orders get the same
  draws (not so for the default stream); mean one, seed dependence, $\sigma = 0$.
- **B2 done (user: "continue with B2"):** `Simulation.grow(ci, scenario, visible)` (`src/simulation/sim/des.py`):
  per-operation state, sets, dicts and the event heap moved by key to the new indices, derived orders rebuilt with
  `_apply`; `math/13` §4, change log. Tests `tests/test_des_grow.py` (7): a run on the instance known before $t$,
  grown at $t$, equals the run on the full instance (realized schedule, log, breaks, snapshot) for two toy packages
  (arrival 10; arrival 3 during a running operation) and the Fidentis route with workers and calendar (seeds 2–5,
  each with an operation running at $t$); two negative tests. Mutation check: dropping the remap of `released`
  fails a test; the remap of ARRIVAL events is not covered (in the release flow no arrival of a known order is
  pending when the instance grows). Found: the growth time must be a time point of the run (execute sets a wake at
  each nesting time, B3).
- **B3 done (user: window $n^{\mathrm{win}}$ as a required parameter):** release during the run with the (N5)
  budget; details and tests in `math/33` §5; `math/07` §3a, `math/23` (M8') pool time, change logs. Code:
  `arrival_generator` (`ReleaseNorm`, `ArrivalParams.norm`, `arrival_orders`, `assemble`), `control/nesting.py`
  (new), `release.release(..., capacity=)`, `execute(..., nesting=, scenario_for=)`, `experiment.run_one`,
  `metrics.run_metrics` (empty start plan), `_change` and the REPLAN record with empty plans.
- **Decided (user, same day): no tests or sweeps of new functionality on the Fidentis case** ("big, only in
  experiments or notebooks"); the tests of this pass moved to the small dental examples (`test_nesting`,
  `test_des_grow`, `test_release`, `test_carrier_runs`, `test_scenario`); `test_nesting` went from 6.5 min to 13 s.
  The data-file checks of the Fidentis case in `test_carrier_generator.py` remain, to be decided by the user.
- **Found:** comparing decisions needs to ignore `planner_time` (wall clock). The CP-SAT shortcut error ("level
  ...: no solution within the time limit") appeared once in a run under CPU load from a parallel test run; it did
  not reproduce alone (a known wall-clock dependence, `math/07` §5).
- **Open:** B4 left: nothing beyond the notes above; the Fidentis data-file tests; the rate sweep and load levels
  before the experiments; phantom orders.

## 2026-11-18 (65) — Arrival rates for the Fidentis route; C13 bug from a snapshot — uncommitted

- **Decided (user):** arrival rates for the Fidentis route before step B of the release interface; merge the
  s-batch branch (`claude/competent-sinoussi-91ba08`, entries (62)–(64)) into main (fast-forward to `e9604c3`).
- **Found (bug, fixed):** a rate sweep (rule at arrivals) crashed with `PlanNotExecutable: [C13] ... outside the shift
  window`. Cause in the checker, not in the repair: from a snapshot, C13 checked shares that had already started; a
  running share stretched by a disturbance past shift end + max overtime (expected end $t + 1$) made every plan
  update at that time infeasible. Deterministic cases from a search (rule start plan, rule at arrivals, 24
  episodes, data before the merge): rate 0.8 seed 1 (`recheck1` [3480, 3571) at $t = 3570$), rate 1.2 seed 5
  (`mill_blank/setup` at $t = 65490$). The first crash (CP-SAT start plan) did not reproduce in three reruns, most
  likely a wall-limited start plan under CPU load from the parallel session. **Done:**
  `check.feasibility.outside_shift(..., snapshot)` skips shares that started before $t$; `math/04` (C13), change
  log; regression test in `tests/test_snapshot_breaks.py` (fails without the fix).
- **Found (not fixed):** `run_one` crashes with `backlog = 0`: no order is visible at $t = 0$ and `horizon_bound`
  takes the max of an empty set; all existing configurations have a backlog.
- **Decided (user, same day):** two full rework rounds and powder removal as the print removal confirmed; the print
  setup is calculated, not fixed. **Done:** `CarrierStep.setup_per_carrier`, `removal_per_carrier`
  (`model/instance.py`, compile only), generator parameters of the same names, Fidentis setup $90 + 5$ and removal
  $15 + 5$ per plate, `due_dates.py` (one carrier), schema 0.8 regenerated, three tests, `math/03` §6, `math/21`
  §4a, §6. Full suite 1605 green; instance digests of all other configurations unchanged. The sweep and the fault
  search now run in parallel (10 processes of 12 cores; before: one process, the reason it was slow).
- **Decided (user, same day):** the rate sweep is postponed until everything is implemented, but done before the
  experiments (arrival rates and load levels follow from it). Script kept outside the project (scratch); only the two
  episodes that crashed before the C13 fix are rerun as a check: both run through (rate 0.8 seed 1, rate 1.2
  seed 5, merged Fidentis data with the per-plate print setup).
- **Decided (user, same day), release budget:** step A had only the fixed quota; the plan-based budget is step B.
  User's advisor: average daily mill capacity from the month; the user decided it is compared against **the work
  still to be milled** (released, not finished), not against what was released per day: a workload norm, closed
  loop on the actual load, from the snapshot, no planner needed. Mill capacity of a day: from shift start to the last
  start at 19:30 plus the longest mill operation (user). Printer the same way; worker capacity for metrics and
  experiments. **Done:** (N5) in `math/33` §3 with the reserve $\tilde\mu(w')\hat\psi$ for the forecast orders of
  the next nesting day; symbols in `notation.md`. Not implemented.
- **User question:** reserve as phantom orders planned by the planning tool (more precise timing); if fewer orders
  come, waiting orders should be pulled forward and planned operations moved into the free slots. **Clarified
  (Claude):** in (N5) the reserve lasts only until the next nesting, where the real pool replaces it, and the planner
  never plans around it, so no slot stays empty; the earlier statement "reserved capacity stays unused" was
  imprecise. Phantom variant written down in `math/33` §3 as an open alternative.
- **Open:** (N5) or phantom orders, or both as compared variants; rate sweep and load levels before the experiments;
  `backlog = 0` crash; window $n^{\mathrm{win}}$ of the norm; implementation of (N5) (needs the step-B infrastructure: release inside the run, growing DES).

## 2026-11-17 (64) — Carrier steps without machine; share with a fixed rest

- **Decided (user):** do both format changes, so the stand-in pool `hand` goes and Gegenbetten needs the worker only
  for $5 + 5n$. **Decided (Claude, stated, reviewed):** (1) a carrier step without machine has `duration` instead of
  `options`; its operations compile to operations without machine and without a machine group (C8, C9 do not
  apply), so no given runs, batch, setup or removal ([V22]) and a worker share is required ([V6]). (2) A share
  kind `rest` $p^{\mathrm{rest}}_o$: attended from the start except a fixed unattended rest at the end; only
  without machine, where the duration is one number, so the compilation turns it into the prefix
  $p_o - p^{\mathrm{rest}}_o$ and no consumer changes ([V4], [V5]). Schema 0.8 regenerated twice with `--force`:
  it has not left this branch.
- **Done:** `CarrierStep.duration`, `CarrierStep.constant`, `WorkerShare.rest` (both omitted in the serialized
  form when unset), `_shares` with the rest, `operation_graph` for machine-less carrier steps
  (`src/simulation/model/instance.py`); `lead_time_bound` with the constant of a machine-less step
  (`src/simulation/due_dates.py`); generator: `no_machine` also for carrier steps (not the run step or batch
  steps). Fidentis: `hand` removed, cleaning, blasting, QM, recheck, sawing, Gegenbetten, separation without
  machine; Gegenbetten base 20 (5 + 15), `rest: 15`. Tests: negative tests for every new rule
  (`tests/test_worker_format.py`, `tests/test_carrier_generator.py`); hand case `test_worker_takes_other_work_during_the_rest`
  (`tests/test_cpsat_workers.py`): one worker, an operation of 25 with rest 15 and a manual one of 10: CP-SAT
  optimum 25 (35 with a whole share), checker, zero-disturbance replay and the rule agree; Fidentis: compiled
  Gegenbetten share prefix 25 for 4 parts. 1601 tests pass. `math/03`, `math/04` (kinds table, change log),
  `math/21`, `math/notation.md` ($p^{\mathrm{rest}}_o$).
- **Found:** consumers needed no change for either feature: they read the compiled form, where a machine-less
  carrier operation looks like a machine-less order operation and a rest is a prefix.
- **Open:** the DES scales shares with the disturbance factor, so a rest scales with it too (the curing would
  realistically stay 15); implementing s-batches (spec §7).

## 2026-11-17 (63) — Base once per run inside the main operation

- **Decided (user):** the first version of (62) put the base of the carrier-bound steps into a separate setup
  operation; another worker could then continue after a gap ("not realistic"). The base goes into the main
  operation: one share, one worker. **Decided (Claude, stated):** a base $p^{\mathrm{su}}_s$ added after the clamp
  of the run estimator (the fixed part $p^0$ is clamped away at $\lambda = 1$); the symbol proposed for the s-batch
  setup is the same quantity (time once per batch or run), so it is introduced here.
- **Done:** `RunEstimator.base` and `estimate_run_duration(..., base)` (`src/simulation/model/instance.py`),
  omitted from the serialized form at 0; schema 0.8 (`schemas/instance-0.8.json`, toy instances, generators,
  tests); `PerCarrierStep.base` (generator); `data/routes/fidentis.json` without the attended setups,
  `data/generator/fidentis.json` with `base`; tests `test_run_base_is_added_after_the_clamp`,
  `test_negative_run_base_rejected`, the Fidentis hand test now also counts one operation per carrier and round;
  the instance digest tests (generator, release) compare with schema 0.7 put back (content unchanged); 1590 tests pass. `math/03` step 4 formula,
  implementation, change log; `math/notation.md` $p^{\mathrm{su}}_s$; `math/21` §4a, §6, change log.
- **Found:** same totals as (62) by hand (QM 75, recheck 150, saw 30, Gegenbetten 40, separation 50 for one order
  of 4 telescopes), one setup operation fewer per carrier and round (six for one plate and one blank).
- **Open:** Gegenbetten curing still as the unattended removal on the stand-in machine; prefix growing with the
  parts and carrier steps without machine (format changes, next).

## 2026-11-17 (62) — s-batch design; Fidentis carrier-bound times

- **Decided (user):** s-batches move on together (batch availability); no setup carried across a break or the
  night, so one batch is one whole worker share; no own capacity except cleaning and blasting (4 plates); the
  maxBatch values of the MES are hopes, real batches are smaller. Two kinds of "base + per unit" steps: **free
  s-batches** (planner picks members: data prep primary, primary polishing and finishing, support removal, grind,
  steam, polish, inspection, documentation, packaging, cleaning, blasting) and **carrier-bound** steps (members
  fixed by the persistent carrier: QM, recheck, sawing, Gegenbetten, separation). QM is REWORK_CHECKOUT
  ($15 + 15$ per telescope), alternating with REWORK; recheck is the same step. Times: cleaning $15 + 10$, blasting
  $5 + 5$ per plate; Gegenbetten $5 + 5n$ attended, then 15 unattended; separation $10 + 10n$; sawing 15 + 15 per
  secondary part. **Decided (Claude, stated):** recommend explicit serial slots per step in CP-SAT (option (b1));
  the base of a carrier-bound step as the setup of its per-carrier run (the estimator clamps a fixed part away);
  cleaning and blasting with the full base per plate until s-batches exist (as `base_durations`).
- **Done:** spec `docs/superpowers/specs/2026-11-17-s-batches-design.md` (options (a) family setups, (b) slots,
  (c) rule only; sources checked in Zotero). `PerCarrierStep.part_base` (left out of the serialized form at 0, so
  the configuration hashes stay unchanged) and the check part time > 0 (`src/simulation/carrier_generator.py`);
  `data/routes/fidentis.json` (setup attended for QM, recheck, saw, Gegenbetten, separation),
  `data/generator/fidentis.json`; tests `test_fidentis_worker_carrier_steps_by_hand` (one order of 4 telescopes:
  clean 25, blast 10, QM 75, recheck 150, saw 30, Gegenbetten 40, separation 50) and
  `test_per_carrier_part_time_must_be_positive`; `math/21` §4a table, §5, §6, change log.
- **Found:** Potts & Kovalyov 2000 (`26Z9YF55`, pp. 228–230, 238) and Allahverdi et al. 2008 (`WVMP38QA`,
  pp. 987–988) define family setups, batch versus job availability and anticipatory setups; Huertas & Van
  Hentenryck 2025 (`V2UY34XA`) give CP models for s-batches with CP Optimizer globals that CP-SAT lacks; CP-SAT
  models transition times only with `add_circuit` (OR-Tools docs), which does not scale over all shares of a
  worker. The amortized carrier times were optimistic (e.g. QM 16 instead of $15 + 15$ per telescope, so 75 against
  64 at 4 telescopes); the hand test fixes the new values. The MES rule (per-unit time > 0 and maxBatch > 1) also
  marks cleaning, QM and the order steps; the user settled them as listed above.
- **Open:** Gegenbetten prefix growing with the parts and carrier steps without machine (both format changes;
  until then the curing is the unattended removal on the stand-in machine); setup and main of a carrier-bound step
  are two shares (another worker and a gap allowed, shortcut; fixed in (63)); implementing s-batches (spec §7); spec §9 Q5–Q8;
  `references.md` entries for `WVMP38QA` and `V2UY34XA` with the implementation; terminology "s-batch" with it.

## 2026-11-17 (61) — Release interface, step A: release rule and quota — uncommitted

- **Decided (user):** start the release interface. **Decided (Claude, stated):** step A first (open loop, in the
  arrival generator), the rule as a pure function so step B (closed loop, budget from the plan) reuses it; budget in
  telescopes per nesting batch and weekday (the mill and print load scale with telescopes; the user's advisor speaks
  of a "default amount of orders", so the unit is put back to the user); strict priority (no overtaking); timing
  override $d_k \le \gamma'$ so no order arrives after its due date (V10); an order larger than the budget is bound
  alone; backlog stays bound at 0; quota only with `due_working_days`.
- **Done:** `src/simulation/release.py` (`PoolOrder`, `release`); `ArrivalParams.quota` and
  `_release_by_quota`, `_nesting_stream` (`src/simulation/arrival_generator.py`); `tests/test_release.py` (25,
  see `math/33` §5); `math/33` (N4), §5, status, change log; `math/07` §3a (general arrival rule), change log;
  symbols $Q^{\mathrm{nest}}_w$, $\mathcal{P}(t)$ in `notation.md`; `math/21` §6: blanks err in both directions
  (user asked whether per-order milling would be more pessimistic: with amortized setups it is optimistic, with a
  full setup per order the most pessimistic).
- **Found:** without quota all seven experiment instances and configuration hashes are unchanged. Fidentis case
  (seed 3, 1.2 orders per working day, 5 days, quota 6 telescopes): the quota binds strongly near capacity, the last
  order waits from day 4 to day 14 and is released by the timing override (forced), so a quota near the mean load
  turns into a long pool time. Not an experiment result (one seed, no metrics compared).
- **Decided (user, same day):** smaller later orders may overtake one that does not fit; the quota is in orders,
  counted as default orders of 4 telescopes (`quota_size`); quota values come from Fidentis and from the
  experiments. **Done:** `release.release` (forced orders first, then first fit in nesting order, starvation
  guard), `ArrivalParams.quota` (default orders, float) and `quota_size`, tests (26), `math/33` (N4) and §5,
  `notation.md` ($n^{\mathrm{def}}$). Related tests (release, arrivals, generator) green.
- **Decided (user, third round):** an order larger than the budget is bound, taking the whole budget, as soon as it
  alone has the earliest due date (not "waits for smaller ones"); order and part operations pay the full setup per
  order instead of the amortized share; s-batches across orders are needed and must be formed by the planner
  (formulation open). **Done:** `release.release` (large-order rule), `CarrierGeneratorParams.base_durations`
  (unset: instances and hashes unchanged), `data/generator/fidentis.json` (setup per order for 10 steps), tests
  (`test_release.py`, `test_carrier_generator.py`: 94 green), `math/33` (N4), `math/21` §4a, §6, change log,
  `math/32` §2 (s-batches).
- **Open:** s-batches across orders (design, then the full Definition of Done); arrival rates for the Fidentis route; step B (budget from the plan: NESTING event in
  `execute`, growing instance in the DES, scenario factors keyed by operation, spec Q3).

## 2026-11-16 (60) — Fidentis route from the MES; generator options — uncommitted

- **Decided (user):** build the Fidentis case before the release interface, from the MES route
  (`seed_routes.py`) and the seed times (`services/kpi/capacity.py`, `SEED_STEPS`), with corrections: each of
  the two primary mill passes takes 60 per part (the seed still has 120 each), QM does not occupy the mill, COM
  is no machine (only "a worker"), the secondary mill job is not split (per telescope is fine); rework as an
  expected share of 2 for now, stochastic rounds later; telescopes per order log-normal, default 4; plate 16 and
  print 40 telescopes, at most 4 plates, all adjustable; 2 workers, 1 printer, 1 mill, 1 oven; the MES machine
  hours only say that a worker starts a machine, which then runs unattended (matches the model). The print of
  40 telescopes (about 45 h) is possible, e.g. on a weekend, but not wanted now; hence daily nesting.
- **Done:** `CarrierGeneratorParams` options `count_lognormal`, `run_capacity`, `unit_base`, `no_machine`
  (`src/simulation/carrier_generator.py`; at their default left out of the serialized form);
  `data/routes/fidentis.json`, `data/generator/fidentis.json`; `math/21` §4a (mapping table), §6, change log;
  symbols $n^{\mathrm{med}}$, $\xi$, $Q^{\mathrm{run}}$ in `notation.md`. Tests in `tests/test_carrier_generator.py`
  (+12): instances of both parameter files and three experiment hashes unchanged (digests from before the change),
  run capacity by hand, part time with base, log-normal median and clipping, machine-less steps solvable, seven
  negative tests, Fidentis mill minutes by hand (one order of 4 telescopes: primary 528, secondary 740), Fidentis
  file solved by rule and CP-SAT, checked and replayed unchanged. Full suite green.
- **Found:** without the serializer the new defaults changed every experiment configuration hash, so rows of the
  running experiments would have been reported stale by `merge`; fixed and tested. With 2 rework passes the
  secondary lane needs more mill time than the primary one (740 against 528 for 4 telescopes): the precondition
  $\psi^{\mathrm{II}} > \psi^{\mathrm{I}}$ of the toy model of `math/33` (N2) holds, conditional on the assumed
  rework share (1 pass: 440 against 528); the toy model's split into a day-1 and a day-2 load does not fit an order
  needing more than a day of milling. One mill bounds the case at about one order per working day (10 orders:
  CP-SAT makespan 17.4 days, feasible, not optimal). One order alone (CP-SAT, optimal): 2 and 4 telescopes 3
  working days, 8 telescopes 5, against the company's 4 working days from acceptance to shipping (minus the wait for
  the daily nesting). Smoke episode (rate 0.7 per working day, 5 days, backlog 1, $\sigma = 0.2$, seeds 1, 2; rule
  and CP-SAT at arrivals, not saved): runs through without errors; with the due rule of 4 working days every order
  late (seed 2: 4 of 4, 17–20 missed shipping days). A whole share must fit one part of the shift (max 270 min):
  QM per plate set to 16 per telescope (16.5).
- **Second round (user, same day):** the company case ships **10 working days** after acceptance (the 4 was the
  old default); order size **2 to 8** telescopes; 510 worker minutes per day (08:00–17:30, break 60) is right;
  primary polishing is an s-batch over parts; the rework share stays a parameter to work out with the advisor in
  the experiments; blanks are composed by a worker at milling time from parts of several orders (does not match
  the model). User asked about the print discount (it is the estimator share $\lambda = 0.8$) and why the print
  setup is fixed; suggested a normal distribution for the size. **Decided (Claude, stated):** log-normal kept with
  $\xi = 0.35$ in $[2, 8]$ (skewed range), print setup 95 (one plate). **Done:** `data/generator/fidentis.json`
  (count range, $\xi$, setup), `math/21` §4a, §6. **Found:** smoke episode again with 10 working days (backlog
  cutoffs from the 5th): 0 tardy orders, mean lead time from acceptance 6.4–9.6 calendar days.
- **Decided (user):** blanks stay per package (more realistic than per-order milling without blanks); fixed print
  setup acceptable for now, noted as a todo in `math/03` §6 (setup and removal depending on the plates of a run).
- **Open:** confirm the own choices in `math/21` §6 (two rework rounds, stand-in pool `hand`, powder removal as run
  removal); arrival rates for this route; then the release interface
  (`docs/superpowers/specs/2026-11-16-order-release-design.md`).

## 2026-11-16 (59) — Forecast and capacity reserve: interface to order release — uncommitted

- **Decided (user):** the arrival forecast and the reserve of the advisor's vision are documented as an external
  input of the release level (nesting), with their goal, in `math/` and in the modeling chapter; the planning tool
  does not form carriers (beyond scope and time budget). Influence that keeps the model: the planning tool reports
  the capacity signal; choosing the carriers of a print run or holding a package back is outlook. Plate sets
  ignored for now (enough available).
- **Done:** `math/33_order-release-interface.md` (new: placement, capacity signal (N1), toy model (N2), (N3),
  sources, scope); symbols in `notation.md`; five sources in `references.md`; index in `README.md`; pointer in
  `math/32` §2. No code, no tests.
- **Found:** in the toy model greedy, mill-gated nesting multiplies a deviation by $-\psi^{\mathrm{II}} /
  \psi^{\mathrm{I}}$ per day, so it is unstable when secondary milling outweighs primary milling (the case at the
  company, user); a reserve from the forecast equals a fixed quota in the stationary case (own derivation, no
  source). The current experiments cannot show the advisor's pattern: nesting ignores the plan
  (`math/07` §3a). Library (Zotero, checked in the text): Land & Gaalman 1996 (`ZNV6S3HF`), Stevenson et al. 2005
  (`KGNSGYS8`), Van der Zee 2003 (`CWYKJI6K`), Oh et al. 2020 (`V72H58FM`), Pinto et al. 2024 (`UWF679PX`).
- **Open:** Thürer et al. (2021, workload control for AM post-processing, cited by Pinto et al.) is not in the
  library; Kingsman 2000 (`5ENPAG8F`) not read; printed pages of Stevenson and Pinto; proceedings name of Van der
  Zee in Zotero contradicts its DOI. Questions for the advisor in `math/33` §6. Quota experiment not decided
  (needs routes close to the real process). Thesis: `../seipl27/Text/kapitel2.tex` describes nesting; check it
  against `math/33` and add the interface subsection to the modeling chapter (not written).

## 2026-11-16 (58) — Wall limit per CP-SAT call raised to 120 s — uncommitted

- **Decided (user):** raise `time_limit` from 30 s to 120 s; keep `deterministic_time` 5.0 (lowering it would
  weaken every plan of every policy).
- **Done:** default in `ExperimentConfig` (`src/simulation/experiment.py`); `math/07` §5 and change log. The digest
  covers the defaults, so all rows from before are stale for `merge`.
- **Found:** rerun hindsight+thresholds, seed 1 of `arrivals-rate4` (commit `ca7081a`, 54 min wall time, 3176 s
  planner time): $N_C^{\mathrm{wall}} = 22$ of $N_C = 189$, all FEASIBLE; the start plan not wall-limited. The plan
  history has 78 REPLAN entries for 189 reschedulings, and its 5 wall-limited entries carry identical CP-SAT reports
  (levels, bound). Both explained, no bug: `_record` skips unchanged plans (189 accepted reschedulings at 77 time
  points, about 111 returned the plan already sent), and the reports differ in status between entries, so
  `planner.last` is not stale; the level values repeat because the plan barely changes (makespan 21720, tardiness 0).
  The row counts calls ($N_C$), the history only plans that changed something.
- **Decided (user):** planning keeps taking no simulated time (`math/05` §6); revisit with bigger instances and
  the GA. If modelled: plan valid from $t + \delta$ with $\delta$ from the deterministic time, not the wall clock.
  Numbering: two entries carried (56); the one on the home PC and Slurm scripts is now (57).
- **Open:** check $N_C^{\mathrm{wall}} = 0$ in the full run; planning delay with bigger instances and the GA.

## 2026-11-13 (57) — Runs off the laptop: home PC and Slurm scripts — uncommitted

- **Decided (user):** plan runs on the home PC (i7-6700K, CachyOS) and, once access is granted, on the IfI Abaki
  partition. **Decided (Claude, stated in `scripts/README.md`):** 4 parallel runs on the home PC (physical cores,
  not 8 threads); 15 Slurm array tasks that each take every 15th index; one results folder per machine, merged
  separately; no change to `src/`.
- **Done:** `scripts/README.md` (index and shared rules), `scripts/home-pc.md` (step-by-step guide with laptop
  setup, Tailscale, sshd hardening and security checks), `scripts/wake-on-lan.md` (Wake-on-LAN with tests, router
  and switch check, alternatives), `scripts/slurm.md` (Abaki guide);
  `scripts/home-run.sh` (`experiment task` per index via `xargs -P`, wrapped in `systemd-inhibit`);
  `scripts/home/idle-suspend.{sh,service,timer}` (suspend after 30 min without a run, SSH connection or desktop
  session); `scripts/slurm-array.sh`; `slurm-logs/` in `.gitignore`. Scripts only syntax-checked (`bash -n`), not
  run on Linux or Slurm.
- **Found:** the RBG page limits users to 15 running and 30 submitted jobs, so one array element per run (110)
  does not fit if array elements count. It asks for a supervisor's confirmation only for higher priority, not for
  Abaki access itself. CP-SAT's 30 s wall-clock safety net can fire before the deterministic limit on slower or
  shared CPUs, so a new machine can change results, not only timings.
- **Open:** CLI from (55) must be committed and pushed before any remote clone; per-machine check that 2–3 seeds
  reproduce the laptop's rows; `--mem` and the Abaki node type to be set after the first job; Wake-on-LAN sender
  (router or always-on device) to be checked by the user.

## 2026-11-16 (56) — Which limit stopped CP-SAT; plan metrics in the history — uncommitted

- **Decided (user):** check the wall-clock limit before the full run; metrics per plan of the history (user wish
  from step 5). **Decided (Claude):** the CP-SAT report reaches the rescheduling as `planner.last` (an attribute of
  the planner function) instead of a third field of `Plan`, because every caller unpacks `Plan` into two values.
- **Done:** `CpSatResult.wall_limited` (`planners/cpsat.py`: unproven level with deterministic time below its limit,
  or no deterministic limit); `cpsat_planner` reports status, levels, bound, `wall_limited`; `_reschedule` stores
  it in the decision as `planner`, `_record` in the history entry, together with `metrics` (`metrics.plan_metrics`,
  (M10)); `run_metrics` counts `wall_limited_reschedulings`; experiment row `start_wall_limited`; the commit is read
  at the start of `run_one`. Tests: `plan_metrics` by hand, partial plan (`tests/test_metrics.py`); work limit vs
  wall clock on the 40-order example (`tests/test_cpsat.py`); history metrics and report
  (`tests/test_arrivals.py`); row columns (`tests/test_experiment.py`). `math/23` (M10), `math/07` §5, `notation.md`
  ($\bar C_k$, $\mathcal{K}_\pi$, $N_C^{\mathrm{wall}}$).
- **Found:** in `arrivals-rate4` (commit `0bd8faf`) hindsight reschedulings averaged 22 s against the 30 s wall
  limit, so some may have been stopped by the clock; not decidable from those rows (rerun needed).
  The rows marked `+dirty` ran clean `0bd8faf` code: the flag was read at the end of the run.
- **Found (labels):** `math/23` used M7 twice, for the worker metrics (2026-11-06) and for the lead time
  (entry (52)); lead time and bottleneck load renumbered to (M8), (M9), plan metrics (M10). Entry (52) keeps the
  old labels.
- **Open:** rerun `arrivals-rate4` and check $N_C^{\mathrm{wall}}$; if $> 0$, raise `time_limit` (at least for
  hindsight) or lower `deterministic_time`.

## 2026-11-13 (55) — Command line for the experiments, runs on separate machines — uncommitted

- **Decided (user):** a small command line instead of the long `python -m` call, usable for remote runs. Remote
  machine still open (IfI Slurm needs an LMU supervisor for the Abaki partition; TUM options and cloud credits to be
  checked by the user).
- **Done:** `uv run experiment list | run | task | merge` (`simulation.experiment.main`, script entry in
  `pyproject.toml`); every run writes its own row file, `merge` builds the CSV per configuration (rows of another
  configuration hash are not merged); `task --index` or `SLURM_ARRAY_TASK_ID` runs one run; `host` column in the
  rows. Two tests in `tests/test_experiment.py`; notebook 07 command; `math/07` §5.
- **Found:** 110 runs in the seven configurations.
- **Open:** a Slurm batch script and the setup on the remote machine (once one is chosen); skipping runs whose row
  already exists (resume) not built.

## 2026-11-13 (54) — Route files referenced instead of copied — uncommitted

- **Decided (user):** a route is referenced instead of written into every file, so it can be switched and updated
  in one place. **Decided (Claude, stated to the user):** the reference lives in the generator parameters and the
  experiment configurations, not in the instance format: an instance is the record of an experiment and must not
  change when a route file changes.
- **Done:** `simulation.io.json_loader.resolve_reference` (a string field value is a JSON file path relative to the
  file being read) and `read_model` passing the folder as validation context; `CarrierGeneratorParams.route`
  accepts it. Routes moved to `data/routes/dental.json` and `data/routes/dental-workers.json`; the two generator
  files and the seven experiment configurations reference them (1158 lines removed). `tests/test_experiment.py`
  loads the generator file with `read_model`. Four tests in `tests/test_carrier_generator.py` (two negative).
  `math/21` §6 and change log.
- **Found:** all nine files resolve to byte-identical models (checked against dumps before the change), so the config
  digests are unchanged. Two route files are needed because worker shares without workers are rejected ([V7]).
- **Open:** other shared parts of the configurations (machines, durations) are still copied per configuration.

## 2026-11-13 (53) — Shift repair and plan comparison: performance, results unchanged — `048d94c`, `4a6589b`

- **Decided (parent session, task):** speed up the shift repair without changing any result; candidate "skip the
  repair when nothing happened" not taken (see found).
- **Done:** `simulation.planners.repair.shift_repair`: worker time of the frozen shares computed once per call and
  only for shares ending after $t$ + the smallest share offset (a share of an operation not started lies from
  $S_o \ge t$ on, so earlier ones cannot overlap it); share offsets and $\beta_o$ (plan only) computed once instead
  of per pass; share blockers $\operatorname{bl}(\eta)$ by a backward scan that stops at the nearest not started
  share instead of a list of all earlier shares per share (was quadratic in the worker's history); `_overlap` removed.
  `share_interval` takes an optional `length` (replaces `Share._replace` in `shift_repair`, `owe`,
  `_frozen_worker_time`); worker index by dict in `_frozen_worker_time`. Checker and dispatching untouched (the
  checker stays independent). Change log [05](05_rescheduling-frozen-part.md).
- **Found (scratchpad scripts, not in the repo):** one-week arrival episode (`ArrivalParams` on
  `dental-carriers-workers.json`, 4 orders per working day, `window_days` 7, backlog 4), CP-SAT makespan with
  `deterministic_time` (2 s per rescheduling, 5 s start plan, 1 thread) instead of `cpsat_planner`'s wall-clock limit,
  so old and new runs are reproducible and comparable. Every `repair_plan` call recorded and replayed through the
  HEAD copy and the new code: all 5,200 calls (seeds 1, 2, 3; σ 0.2, 0.6, 0.2) give equal assignments (incl.
  `share_lengths`) and breaks; decisions, realized schedules and breaks of the three episodes byte-identical.
  Seed 1 (σ 0.2, 217 operations, 1,360 calls), clean sequential runs: repair 7.3 s → 2.9 s (5.4 → 2.2 ms per call),
  episode 13.9 s → 8.8 s; replay alone 1.9–2.9× faster over the three seeds. Remaining repair cost is spread
  (Pydantic output, `_calendar` setup, `fit`).
- **Found:** 937 of the 1,360 calls (seed 1) return the plan unchanged; skipping them needs an exact predicate
  (due pending breaks move to $\max(\mathrm{br}, t)$, the DES may give a share to another worker at a start,
  `early_finish` reads the repaired plan), so not done.
- **Decided (user):** refactor `adapt_plan._same` as well, the next visible cost outside the repair (≈ 4.7 s
  cumulative in the profiled seed-1 run with recording on).
- **Done:** `control.rescheduling._same` compares the fields of each assignment pair directly (every field of
  `Assignment.model_fields` but `share_lengths`, read from the model so a new field is compared too, stops at the
  first difference) instead of one `model_copy` per assignment and a list comparison. Same semantics: Pydantic's `==`
  compares the field values, `Assignment` has no extra or private attributes.
- **Found:** on the recorded plan pairs (both calls per `adapt_plan` step, incl. pairs that differ only in
  `share_lengths`) the same answer on all 10,400 calls, 2.3–3.3 s → 0.3 s per episode (≈ 9×); decisions, realized
  schedules and breaks of the three episodes byte-identical again. Episode wall clocks of this second round are not
  comparable (machine under other load: the unchanged repair took 5.6 s instead of 2.9 s on seed 1).
- **Open:** none from this pass.

## 2026-11-13 (52) — Order arrivals step 5: experiment runner, plan history, metrics — `ef52b1e`

- **Decided (user):** experiment plan approved (load levels 4/6/8 and 8 with doubled resources, an undisturbed level,
  daily vs. weekly nesting, four policies, 5 seeds); runner plus CSV, notebook as reader; plans of repairs and
  reschedulings saved per run (later: a timeline and animation of the changing plan); steps 2–4 committed by the user
  (c72a018).
- **Done:** `simulation.experiment` (`ExperimentConfig`, `PolicyConfig`, `run_one`, `run`, CLI);
  `execute(..., keep_history=)` and `ExecutionResult.history` (change sets per plan update);
  `cpsat_planner(..., deterministic_time=)`; `CompiledInstance.accepted`; `run_metrics` with arrivals ((M3), (M4) over
  the start-plan operations — before, a `KeyError` for arrived operations; (M7) `mean_lead_time`,
  `arrival_reschedulings`); `bottleneck_load` (M8). Seven configurations in `experiments/*.json`; notebook
  `notebooks/07_arrivals.ipynb` (reader, not executed yet: no results); `.gitignore` for the plan histories.
  [07](07_order-arrivals.md) §5, [23](23_metrics.md), `notation.md` ($\bar F^{\mathrm{acc}}$, $N_C^{\mathrm{arr}}$).
  Tests: `tests/test_experiment.py` (2), `tests/test_arrivals.py` (+2: history, metrics by hand); 1527 tests pass
  (256 s).
- **Found:** a profile of a one-week episode: 74 % of the wall clock in shift repair (about 1,700 calls of 22 ms;
  `clear_of_frozen`, `NamedTuple._replace`), CP-SAT about 0.1–0.3 s per call but called only at arrivals and
  thresholds. Smoke run (7 orders, 4 policies): 45 s; hindsight+thresholds reschedules 42 times against 16 online.
- **Open:** the full run (about 1 h, after a commit so that rows carry a clean hash); observations in notebook 07;
  repair speed-up (user question; separate task); timeline and animation of the plan history (later).

## 2026-11-12 (51) — Order arrivals step 4: arrival sampler and instances with arrivals — uncommitted

- **Decided (user):** see (50) (backlog spread, offset check instead of relaxing V10); the generation half of the
  experiment configuration now, policy and seeds in step 5.
- **Done:** `simulation.arrival_generator` (`ArrivalParams`, `sample_arrivals`, `nth_cutoff`, `nesting_times`,
  `generate_arrival_instance`); `carrier_generator.nest` extracted (output unchanged, dumps of four parameter sets).
  [07](07_order-arrivals.md) §2, §3a, §5; [21](21_instance-generator.md) §4b; `notation.md` $\mu(w)$,
  $H^{\mathrm{arr}}$, $\Gamma^{\mathrm{nest}}$, $n^{\mathrm{due}}$ (checked: $\lambda$ is the estimator share,
  $\mathcal{N}$ the normal distribution). Tests `tests/test_arrival_generator.py` (25); 1522 tests pass.
- **Found (end-to-end, scratchpad script):** dental example with workers, 4 orders per working day for 2 weeks plus a
  backlog of 4, daily nesting at 12:00, due 4 cutoffs after acceptance, σ = 0.2, CP-SAT (total tardiness, 30 s, 8
  threads) at every arrival: 50 orders, 412 operations, 12 batches; 11 arrival reschedulings at 0.1–0.3 s each
  (visible instance 63 → 412 operations, but most of it frozen by then); episode 166 s wall clock; realized total
  tardiness 2. The volume is a guess and probably light; CP-SAT is no bottleneck at this load.
- **Found:** with the backlog rule a backlog order may be due at the first cutoff (Monday 12:00, 4 h after t = 0)
  although it starts from scratch at 0 (its route still begins with design); the start plan already has tardiness
  2. **Decided (user):** the spread starts at the third cutoff, written down: `backlog_earliest_cutoff = 3`
  ($n^{\mathrm{bl}}$, [07](07_order-arrivals.md) §3a, `notation.md`; validation $n^{\mathrm{bl}} \le n^{\mathrm{due}}$, test).
- **Noted (user):** orders, workers and machines will grow; scaling (rates, machine and worker counts) belongs in
  the experiments of step 5, where CP-SAT may stop being fast (cf. the 40-order gap in (50)).
- **Open:** realistic rates (MES); notebook for the arrival experiments (user asked; with the
  generator scaling of (50)); step 5 (hindsight comparison, metrics, experiment config).

## 2026-11-12 (50) — Step 4b: workers and calendar in the carrier generator — uncommitted

- **Decided (user):** workers and calendar in the generator before the arrival sampler and before any thesis
  numbers; experiments must make sense (an honest comparison that could disprove the planner, plus settings where it
  excels); design stays in the example route (finishing the dental route is a separate todo); due dates of a backlog
  spread as if accepted over the previous working days (for step 4); the sampler rejects a due-date offset in working
  days that is not longer than the longest wait of the nesting cycle, V10 unchanged; "4 days with weekly nesting" is
  not a case to build.
- **Found:** `carrier_generator` predates the workers component (2026-11-02 vs. 2026-11-05) and had no worker shares:
  with the default calendar 35 of 66 operations of 6 generated orders started outside 08:00–17:30 (CP-SAT makespan
  13.3 h), i.e. about 3.5 times the weekly capacity; tardiness would mostly vanish. The example route schedules
  design, which in the real process precedes nesting (user: todo of the dental route).
- **Done:** `RouteOperation.worker`, `.attended`; `CarrierGeneratorParams.workers`, `.calendar`; a carrier
  operation's share goes to its carrier step, `attended` sets `setup_attended` / `removal_attended`; due dates on the
  next cutoff with a calendar; validation "attended only for carrier operations". Example
  `data/generator/dental-carriers-workers.json` (workers A–D, default calendar, placeholder shares). Without the new
  parameters the output is identical (dumps of four parameter sets before and after, scratchpad).
  [21](21_instance-generator.md) §4a, §5, §6, change log. Tests `tests/test_carrier_generator.py` (+5): shares and
  calendar in the instance, cutoffs; CP-SAT plan checked, replayed unchanged, every whole share inside a shift on a
  working day; attended on an order operation rejected; shares without workers rejected ([V7]); example file;
  1497 tests pass.
- **Found (example with workers):** 40 orders, 287 operations: CP-SAT (60 s, 8 threads) only FEASIBLE, makespan
  3043 against bound 1552, total tardiness 43 against bound 0 — first sign that CP-SAT alone does not settle
  realistic sizes (relevant for the GA question).
- **Open:** step 4 (arrival sampler); worker counts and shares per step are placeholders (company data).

## 2026-11-12 (49) — Order arrivals step 3: arrival trigger in the planning tool — uncommitted

- **Decided (user, design D8–D11):** a complete rescheduling at every arrival in v1; insertion with the old
  operations fixed kept for later.
- **Done:** `execute(..., visible=)`; `adapt_plan(..., arrived=)`: at an arrival no repair, complete rescheduling
  (trigger `arrival`), accepted regardless of the change budget, new anchor; `_reschedule`: the budget counts only
  operations planned before, arrived ones recorded as `inserted`; CP-SAT change budget skips operations not in the
  reference (`machine_before.get`); arrivals without a planner rejected (`ValueError`). [05](05_rescheduling-frozen-part.md)
  §3 and change log, [07](07_order-arrivals.md) §5, [12](12_cp-sat.md) change log, module docstring of
  `control/rescheduling.py`. Tests `tests/test_arrivals.py` (+10, the step-2 tests now run through `execute`):
  CP-SAT, rule SPT + ECT, budget 0, no planner (2), four disturbed runs, hand-computed mini instance (b1 on M1 at
  [4, 6), makespan 6 = hindsight optimum); 1492 tests pass.
- **Found:** with the repair skipped at an arrival, the `KeyError` in `_change` (review point 1) cannot occur; only
  `_reschedule` and the CP-SAT budget needed the fix. Disturbed runs (σ = 0.3, seeds 0–3): 18–32 repairs, 5–12
  shift reschedulings and one arrival rescheduling each.
- **Open:** step 4 (arrival sampler with nesting cycle and due-date rule, experiment config), step 5 (hindsight
  comparison, metrics); a replan that moves an operation released at the same time point (not tested).

## 2026-11-12 (48) — Catalogue of instance validation rules V0–V21 — uncommitted

- **Decided (user):** instance validation rules are defined and numbered (useful for replication); formulas only
  where they would go into the thesis; error messages carry their rule (`[Vn]`).
- **Decided (own, user agreed):** the letter V for validation of the input, C for plan constraints; V0 groups the
  structural checks (well-formed file), V1–V21 are the semantic rules; one central file instead of rules spread over
  the component files, because the checks are one validator and rules span components.
- **Done:** [02](02_instance-validation.md) (new): V0–V21 with formulas for V5, V8, V10, V11, V18, V20, V21, the
  mapping rule → code → negative tests; all 64 `ValueError`s of `src/simulation/model/instance.py` start with
  `[Vn]` (message text otherwise unchanged); test `test_every_instance_check_names_its_rule`
  (`tests/test_instance_model.py`); 1482 tests pass. [07](07_order-arrivals.md): V1, V2 → V20, V21; V3 → definition of the visible
  sub-instance (§2). README row.
- **Found:** every one of the 64 checks has a negative test (throwaway pytest plugin recording the `[Vn]` tags caught
  by `pytest.raises`, scratchpad, not kept). Pydantic's own field checks (ranges, `extra="forbid"`, schema version)
  belong to V0 but carry no tag.
- **Open:** whether the thesis shows the catalogue (appendix) or only V20/V21 and the formulas; step 3.

## 2026-11-12 (47) — Order arrivals step 2: DES event, unplanned operations inert — uncommitted

- **Decided (user):** step 2 incl. two cases: carriers shared across orders (packages with their own carriers and
  runs) and an arrival during a run or at a planned start.
- **Done:**
  - `CompiledInstance.arrival` (per order), `compile_visible(inst)` (t → compiled visible sub-instance, cached per set
    of known orders). DES ([13](13_des.md) §3): event ARRIVAL (a time point for the planning tool, no effect in the
    factory), the set of planned operations $O^{\mathrm{pl}}$ (`Simulation.planned`): others are inert (no
    PLANNED_START, not in the order per machine or worker, not in batches, not in `current_plan()` / `realized()`);
    `update_plan` gives a newly placed operation its PLANNED_START; plans checked against `visible(t)`
    (`Simulation(..., visible=)`, default the whole instance); `planned_batches(..., planned)`.
    [07](07_order-arrivals.md) §5, `notation.md` $O^{\mathrm{pl}}$.
  - Tests `tests/test_arrivals.py` (+6): hindsight plan with arrivals replays unchanged (zero disturbance); an
    unplanned package stays idle, run ends with "operations never completed"; a plan holding an unknown order is
    rejected (C0); two packages replanned at the arrival with CP-SAT; arrival inside print run R1 (R1 unchanged, C8/C9);
    arrival at a planned start; 1481 tests pass. The tests carry a minimal planning tool (complete rescheduling when the visible
    instance grows); step 3 moves it into `execute`.
  - `notebooks/06_workers.ipynb`: inline schema 0.6 → 0.7 (not re-executed).
- **Found:** at the arrival at a planned start (t = 2) CP-SAT kept the operations released at t; not tested: a replan
  that moves an operation already released at t (exists independent of arrivals: `update_plan` does not move
  released operations).
- **Open:** step 3 (trigger in `execute`, the `KeyError`s in `_change` / `_reschedule`, change budget at an arrival,
  arrivals without a planner rejected); V1–V3 in [07](07_order-arrivals.md) are input validation, not plan
  constraints (naming, user question).

## 2026-11-12 (46) — Order arrivals: design, DES spike, step 1 (format and visibility) — uncommitted

- **Decided (user):** order of work arrivals → expected orders → GA; arrival = end of a nesting batch (sales releases
  for design, orders are prioritized and nested with MES capacities, then reach the planning tool); nesting cycle
  (daily or on given weekdays, the advisor's idea, not decided at the company) as an experiment setting; due date as
  fixed working days (default 4, configurable) or from the lead time, both selectable; complete rescheduling at every
  arrival in v1, CP-SAT insertion (old machines and order fixed) kept in mind for large instances; arrival window up
  to 2 weeks; parameter files as one experiment config later; carriers shared across orders and arrivals during a run
  must be tested (step 2).
- **Decided (own, user agreed):** three times per order (accepted ≤ arrival ≤ release); packages: a carrier and a run
  never span arrivals; instance = hindsight container, planner sees only the visible sub-instance; the DES masks
  unplanned operations. Design: `docs/superpowers/specs/2026-11-11-order-arrivals-design.md` (D1–D13).
- **Done:**
  - Spike (throwaway, scratchpad, not kept): a copy of `des.py` in which operations without an assignment are inert;
    arrivals with CP-SAT replanning on toy-3x3, toy-workers, toy-workshop, σ ∈ {0, 0.2, 0.3}: every operation done,
    arrived orders start at or after their arrival, realized schedules violate only C2 (durations), as without
    arrivals. About 8 touch points in `des.py`.
  - Step 1: `Order.accepted`, `Order.arrival` (schema 0.7, `schemas/instance-0.7.json`; data, generators, loader and
    tests on 0.7), validation (V1) and (V2), `visible_instance(inst, t)` (V3) ([07](07_order-arrivals.md), new;
    `notation.md` $A_k$, $A^{\mathrm{acc}}_k$, $\mathcal{K}(t)$; README; references Song et al. 2025).
    Tests `tests/test_arrivals.py` (13); 1475 tests pass (261 s).
- **Found:**
  - The DES needs no notion of "known", only of "planned"; visibility lives in the planning tool. Rebuilding the
    simulation with state transfer is not needed.
  - In `rescheduling.py`, `_change` and `_reschedule` look up every unstarted operation in the previous plan
    (`KeyError` for new orders), and the change budget can reject a plan that is the only one holding the new order
    (step 3).
  - C9 (a run blocks its machine from setup to removal) holds in checker, CP-SAT, rules and DES ([03](03_carriers.md)
    §3–4); relevant for a frozen horizon later.
  - Literature (Zotero, added by the user): Yang & Geunes 2008 (`E4JW2F97`) planned idle time for uncertain future
    jobs; Song et al. 2025 (`999TFMAJ`) insertion at every arrival, no threshold (PDF p. 14–15); Zhang et al. 2026
    (`UTY4Q8FP`, preprint) episode with an arrival window and baselines Myopic, Rolling, MSA, SAA, EV (p. 6–7).
    No source for weekday arrival rates **[uncertain]**.
- **Open:** `notebooks/06_workers.ipynb` still writes schema 0.6 inline (left alone, another session edits it; one
  string to change to 0.7); steps 2–5; whether nesting may top up an existing carrier; utilization and order volume
  per day (company data).

## 2026-11-11 (16) — [thesis] Outline: flow shop vs. FJSP with the full route — uncommitted

- **Decided (user):** the FJSP definition with eligible machine sets is cited from Dauzère-Pérès et al. (2024,
  §2, p. 410); 2.3 states that the literature's "job" is an order here. Today every mill can do blank and
  carrier milling; after an expansion some mills may do only one (user requirement).
- **Found (user, route facts not yet in `math/`):** QM is a checkout with an optional rework loop on the mill,
  repeated until every part passes. Design comes first and is needed before nesting; it creates the two part
  kinds. After QM the primary parts go to a part-scope step, the carrier goes to sawing; an order-scope
  inspection later needs every part of the order (join → split → join). My earlier reading of
  [03](03_carriers.md) ("QM manual, no split after QM") was wrong because the route there is incomplete.
- **Found (me):** a rework loop "until pass" is a cycle and does not fit the acyclic route of
  [03](03_carriers.md); it needs a dynamic event that inserts rework operations, or a bounded unrolling.
  Consensus search: Mlekusch et al. 2024 (dual-resource re-entrant flexible flow shop, CP + hybrid GA) is the
  closest related work so far; Lee et al. 2020 and Sim et al. 2025 (multi-fixturing pallets, in Zotero) are
  analogues of carriers. Abstracts only.
- **Open:** document the full Fidentis route in [03](03_carriers.md) (checkout and rework loop, part-scope step
  after QM, order-scope inspection); decide how rework is modeled; add the flow-shop and related-work
  candidates to Zotero.


## 2026-11-11 (45) — Repair: tight through the calendar — uncommitted

- **Decided (user):** trace why repair with overtime misses more cutoffs than no tool (cutoff-slack start plan);
  then change the tight rule.
- **Found (trace, seeds 2 and 8):** the repair pushed shares behind a break (or to the next morning) while a blocker
  was expected to end late; the share then started at 13:00, not at its blocker's end, counted as planned with a
  gap and stayed there when the blocker ended early (seed 2: k7's QM planned 150, real 75; k8's QM and B's packings
  stayed at 13:00, k3 and k4 late). Without a tool the factory starts them at once and takes the break late.
- **Done:** tight also if $\bar S_o = \operatorname{fit}_o(\beta_o)$, the earliest calendar start after the blocker
  (`shift_repair.candidate`, `math/05` §3). Test `test_a_share_behind_the_break_comes_back_when_its_blocker_ends_early`.
  1462 tests pass. Notebook 06 re-run: $\theta_O$ start plan: repair only 20 → 16 days, CP-SAT 6 → 5, every 15 min
  5 → 4; slack start plan: repair with overtime 6 → 4 (no tool 3), CP-SAT 2 (unchanged). Seed 2 now equals no tool.
- **Decided (user, after the trace):** the swap case of seed 8 (a DES swap changes the blocker set, the share behind
  the break stays) and postponing a break to keep a cutoff are not added to the repair: "A repair tool should not be
  too complicated." Complete rescheduling covers both (`math/05` §6).

## 2026-11-11 (44) — Early-finish trigger, every start an event — uncommitted

- **Decided (user):** buffer size, $\theta_O$ and the stochastic FJSP are todos for later; now the early-finish trigger
  (an early finish triggers a complete rescheduling if tardiness or overtime is above 0) and the DES events (a worker
  swap and every start and finish reach the planning tool, independent of the plan). Next: GA or expected orders.
- **Done:**
  - `ReschedulingPolicy(early_finish=δ_E)`: trigger `early_finish` if the earliness $\Delta E$ of the operations
    completed at $t$ against the current plan is at least $\delta_E$ and the repaired plan has $\sum T > 0$ or
    $\sum \mathrm{ot} > 0$; also when the repair changes nothing; once per time point (`math/05` §3, `notation.md`
    $\Delta E$, $\delta_E$). Tests `tests/test_early_finish_trigger.py` (gap plan: b1 20 → 5 with the trigger; none
    without it, with $\delta_E$ above the earliness, or with nothing to gain; validation).
  - Every start is an event: `Simulation.start_operations()` returns the number of starts (operations, removals,
    breaks; a swap happens at such a start), and `execute` calls the planning tool again at the same time point,
    then starts what a new plan released (`math/13` §3). Test: an early start at 2 gives a REPAIR at 2 (before: 10).
  - 1461 tests pass (288 s, before 283 s).
- **Found:** finishes were already events (COMPLETE, SHARE_END); only starts (incl. swaps, removals, breaks) reached
  the tool late, at the next event time.
- **Notebook 06** (user: show the trigger and the repair option): execution with 8 policies, start plan now one
  thread with a deterministic limit (reproducible). Days late over 10 runs / overtime minutes per run: no tool 2 /
  46.3; repair only 20 / 11.4; repair with overtime 3 / 48.4; rule 13 / 9.6; CP-SAT 6 / 28.2; CP-SAT + early finish
  ($\delta_E = 10$) 6 / 28.2 (36 early-finish replans, same plans); + repair overtime 7 / 21.6; CP-SAT every 15 min
  5 / 28.0. The trigger gains nothing with the $\theta_O$ objective on these seeds.
- **Notebook 06, cutoff slack** (user: add it): section "Cutoff slack (O7)" with `worker_objective_with_slack(60)`:
  start plan levels (0, 20, 30, 0, 920), the same values as the $\theta_O$ plan; execution, days late / realized
  shortfall (totals) / overtime per run: no tool 3 / 530 / 35.5; repair with overtime 6 / 308 / 37.5; CP-SAT 2 / 144 /
  28.8; + early finish 2 / 144 / 29.1 (37 early-finish replans); + repair overtime 2 / 144 / 32.9. The comparison code
  is one function `compare(start, breaks, policies)`; a column "short" (cutoff shortfall) in both tables.
- **Open:** buffer size and $\theta_O$ (later, user); stochastic FJSP (later, user); notebook 06 still on $\theta_O$
  (the cutoff-slack objective not shown there); the direction of the deviation triggers (`math/05` §6) partly
  answered by $\Delta E$.

## 2026-11-11 (43) — Cutoff slack objective (O7) — uncommitted

- **Decided (user):** the cutoff slack as its own objective level, right after tardiness (so tardiness strictly
  first, then the buffer, then overtime).
- **Done:** `objectives.cutoff_slack(buf)` ((O7) in `math/04` §4: shortfall of the buffer before the cutoff an order
  ships with, $d^{\mathrm{ship}}_k$, own modeling after Davenport et al. 2001 `T67B96FW` and Klimek & Łebkowski
  2009 `8SPWPQ6M`), `OVERTIME` as its own level, `worker_objective_with_slack(buf)` = Lex(tardiness, slack,
  overtime, breaks, activity clock); spreads in `math/06` §4; `notation.md` ($\mathrm{buf}$, $d^{\mathrm{ship}}_k$,
  $\mathrm{sh}_k$, $f^{\mathrm{sl}}$). Tests in `tests/test_worker_objective.py`: by hand (five end times), a hand
  optimum where the buffer flips the plan (A Tuesday 10:30–12:00 without overtime against Monday 16:30–18:00 with
  30), toy-workshop static (levels 0, 20, 30, 0, 920), no calendar → error. 1454 tests pass.
- **Found:**
  - Bug while testing: the domain of the CP-SAT term variable was too narrow when the first cutoff after the
    horizon lies past a weekend (INFEASIBLE at level 2); now $[\mathrm{buf} - c, \mathrm{buf}]$.
  - Comparison (scratch, toy-workshop, 10 seeds, a fixed start plan per objective), days late / overtime minutes
    (totals): buffer 60: no tool 3 / 355, repair only 20 / 239, repair with overtime 6 / 375, CP-SAT period 120
    2 / 288, with repair overtime 2 / 316, period 15 2 / 332; buffer 120: no tool 2 / 355, repair only 14 / 241,
    repair with overtime 4 / 375, CP-SAT 120 2 / 285, with repair overtime 2 / 313, period 15 2 / 332. Before
    (θ_O = 1/60, protocol (41)): CP-SAT 120 6 / 282. With the slack level CP-SAT rescheduling reaches the factory
    without a tool on days late (seed 1 now on time; seeds 2 and 3 one day late in every policy) with less overtime.
  - Repair with overtime still misses more cutoffs than no tool on these start plans (6 against 3); not traced.
- **Open:** buffer size (60 and 120 give the same days late here); whether `worker_objective(θ_O)` stays next to the
  slack objective; notebook 06 still uses θ_O = 1/60; early-finish trigger; DES events.

## 2026-11-11 (42) — Repair option for overtime, trace of seed 1, slack literature — uncommitted

- **Decided (user):** build a repair option with overtime up to the window; slack before the cutoff as a possible new
  objective (literature first); DES events (swap, every start and finish) after the early-finish trigger.
- **Done:** `ReschedulingPolicy(repair_overtime=True)` → `repair_plan(..., overtime=True)`: the repair's shift window
  ends at $h^{\mathrm{E}} + \overline{\mathrm{ot}}$ for every worker and day (`math/05` §3). Tests in
  `tests/test_repair_calendar.py` (hand case and `execute`); test spies pass options through. 1445 tests pass.
- **Found (trace of seed 1, fixed CP-SAT start plan, scratch script):**
  - Without a tool the factory also decides with planned lengths (`Simulation._planned_share_length`), up to 19:30;
    the repair limited A to the plan's 18:00, so k7's QM (ready 16:28, planned 150) went to Tuesday and k8 and k4
    missed Tuesday's cutoff. With the option the repair gives the same realized schedule pattern (nothing late, 82
    against 90 minutes overtime).
  - CP-SAT rescheduling at about 15:05 chose between two plans that are both on time with planned durations: k1 on
    Monday with about 90 minutes of overtime, or k1 on Tuesday ending exactly at the 12:00 cutoff with about 30;
    level 1 prefers the second (also with tardiness strictly first). k8's QM then ran 24% longer and k1 and k8 were
    one day late. The objective puts no value on slack before a cutoff.
  - Literature (Zotero): slack-based robust schedules, Davenport, Gefflot & Beck 2001 (T67B96FW, p. 1–3: temporal
    protection = extended durations, time window slack = a required slack per activity in the model, job shop with
    due dates, sum of tardiness); time buffers before milestone deadlines in the RCPSP, Klimek & Łebkowski 2009
    (8SPWPQ6M, p. 3–7); time slack for resource uncertainty, Lambrechts, Demeulemeester & Herroelen 2011 (LQFDQ743,
    abstract only); service level for a deadline in the stochastic FJSP, Flores-Gómez, Borodin & Dauzère-Pérès 2023
    (5LQ7XIL8, abstract). Davenport et al. has no venue in the library entry **[uncertain]**.
- **Open:** slack before the cutoff as an objective (own modeling, inspired by the sources above): where in the
  lexicographic order, and the buffer size; the early-finish trigger; DES events.

## 2026-11-11 (41) — Strict tardiness comparison, snapshot and presolve fixes — uncommitted

- **Decided (user):** compare "tardiness strictly first" with $\theta_O = 1/60$; the rescheduling triggers need
  adjusting or new ones (cutoff / tardiness); a worker swap must be an event for the planning tool; the DES could
  report every start and finish of an operation and of a worker share, independent of the plan (open, see below).
- **Done:**
  - Snapshot: a running operation whose removal started late is expected to end at the removal's start + its
    planned length (`SimState.suffix_start`, `math/13` §6, `notation.md` $\hat S^{\mathrm{suf}}_o$); before, the
    started removal seemed to lie before its real start, and repair returned a plan with a C12 overlap (toy-workshop,
    a CP-SAT start plan, seed 4, $t = 381$). Test `test_snapshot_expects_a_late_started_removal_to_its_own_end`.
  - CP-SAT level-by-level: a later level returning INFEASIBLE is solved once more without presolve. OR-Tools
    9.15.6755 presolve rejected "level 1 ≤ 87" at exactly the level-1 optimum (feasible without presolve and with
    88), seen on a toy-workshop snapshot at $t = 589$ with $\theta_O = 1/2400$ and 1/60. Fixture
    `tests/fixtures/workshop-presolve-*.json`, test in `tests/test_worker_objective.py`; `math/12` change log.
  - Comparison (scratch script, 10 seeds, one fixed start plan per $\theta_O$: 1 thread, deterministic time 20):
    "strict" = $\theta_O = 1/2400$ (no overtime the horizon allows outweighs one day).
- **Found:**
  - Start plans: CP-SAT with 8 threads returns different optimal start plans from run to run (both on time, 30 min
    overtime); repair only gave 9 days late on one and 20 on another. Policy comparisons need a fixed start plan.
  - Days late (total over 10 runs) / overtime minutes (total), $\theta_O = 1/60$ | strict: no tool 2 / 463 | 2 / 463;
    repair only 20 / 114 | 20 / 114; CP-SAT period 120: 6 / 282 | 6 / 216; with a cutoff trigger (TOTAL_TARDINESS,
    `max_objective_change=0`): identical, also the number of reschedulings (20.6); CP-SAT period 15: 5 / 280 |
    5 / 216 (115 reschedulings). Strictly first lowers CP-SAT's overtime, not its days late; the cutoff trigger adds
    no rescheduling beyond the existing triggers here.
  - CP-SAT solves one rescheduling in 0.05 s (median; max 0.31 s) on toy-workshop, three levels together.
- **Open:**
  - Why CP-SAT rescheduling misses cutoffs the factory without a tool makes (seeds 1 and 2): the triggers are not
    the cause here (the cutoff trigger changes nothing); next a trace of seed 1.
  - Repair option with overtime up to the window (user: an option or an additional repair rule).
  - DES events: a worker swap as an event (user: required); every start and finish of operations and worker shares as
    events, or only deviations (user's question).
  - The period safety net is not guarded by the thresholds (design of `math/05`); whether it should be.

## 2026-11-11 (40) — Notebook 06 (workers), worker plots, C7$^o$ for competing removals — uncommitted

- **Decided (user):**
  - New example instance `toy-workshop` (printer, oven, mill, workers A and B), shaped like the earlier sketch.
    Print and mill have only the loading share (user: printer and mill runs have their removal as an own
    operation, only the oven has a pending removal).
  - Chart options: keep all six in `viz` for later trials; the notebook uses resources (A), workers by step (B),
    orders (D) and the 3-day calendar view (E). Nights and days off squeezed in every view, also while a print runs.
  - C7$^o$ for competing removals (protocol below, "Found"): the checker accepts the plan's order of the pending
    removals, each as early as the ones before it allow; repair, rule and CP-SAT book one fixed order: earliest
    possible start, ties by earliest due date, then index. Choosing among orders in CP-SAT is not implemented
    (user agreed to the recommendation).
- **Done:**
  - `data/instances/toy-workshop.json` (8 orders, due at the Monday/Tuesday cutoffs; CP-SAT optimum with
    $\theta_O = 1/60$: on time, 30 min overtime, activity clock 920; best rule MWKR + least load: 1 day late).
  - `simulation/viz.py`: `shift_bars` (rows: resources, workers, machines, orders; worker time past the shift end as
    overtime), `plot_shifts` (horizontal, `night` = squeezed gap, default 60 min), `plot_days` (vertical, one column
    per day, before 08:00 and after 19:30 squeezed to 30 min, bars split at midnight). State colors from the dataviz
    reference palette (attended aqua, unattended tint, overtime orange, break grey), step colors in its fixed order
    (at most 8). `plot_gantt` unchanged. Tests in `tests/test_viz.py` (overtime split, whole shares only on worker
    rows, night squeeze, midnight split).
  - `notebooks/06_workers.ipynb`: plans (rule vs. CP-SAT, worker objective), charts A, B, D, E, $\theta_O$ trade-off
    on the chain (jump between $1/\theta_O = 89$ and 91, tie at 90), execution with 10 seeds and 4 policies (makespan,
    activity clock, tardiness, days late, worker metrics), one realized run.
  - C7$^o$: checker `forced_ends` (replaces `forced_end`); `planners.repair.forced_removals` as list scheduling with
    a `choose` callback (repair: planned worker; rule: least load, as before), used by repair, rule (before: own
    loop in snapshot order) and CP-SAT (worker fixed with more
    than one pending run). `math/04` (C7$^o$, implementation, change log), `05` §3, `11` §3, `12` §7a, `notation.md`
    ($O^{\mathrm{rm}}_t$, $\operatorname{free}_{z,o}$). Tests `tests/test_competing_removals.py`.
- **Found:**
  - On an earlier draft of toy-workshop (print and mill with removals): repair booked pending removals in snapshot
    order: at seed 4, $t = 291$ it gave B to the print removal at 300 and
    pushed the mill removal (B free at 291) onto A at 310; the DES rejected the plan (C7). Fixed by the order above.
  - Model gap in C7$^o$ (same draft): each removal was computed on its own; at seed 0, $t = 305$ two removals needed B, the only
    free worker, at overlapping times, so no plan passed C7 and C12 together, whichever planner made it.
  - Execution on toy-workshop (10 seeds, $\sigma = 0.3$), days late as totals over the runs (whole days per run;
    the earlier mean 0.2 meant 2 of 10 runs one day late), level 1 = days + overtime/60 summed: no planning tool 2
    days, 398 min overtime, 8.63; repair only 9, 223, 12.72; rule rescheduling 13, 76, 14.27; CP-SAT rescheduling
    (safety net 120 min) 6, 213, 9.55; CP-SAT every 15 min 4, 213, 7.55 (the only policy below the factory without a
    tool on level 1). User's reading "same days late, less overtime, so better" does not hold: the days differ.
  - Hypothesis "repair's no-new-overtime rule is the common cause" checked with a scratch patch (repair may use
    overtime up to the window; not in the repo): repair only 9 → 3 days (overtime 223 → 434 min, level 1 12.72 →
    10.23); CP-SAT rescheduling on top of it unchanged (6 days, 9.42). So it explains repair only, not CP-SAT; for
    CP-SAT the replanning frequency matters (120 → 15 min: 6 → 4 days).
  - Notebook 05 re-run (scratch copy, not saved): numbers differ, but its CP-SAT start plan already differs (1138 →
    1122, level-by-level solve of (39) and a time-limited search), so the effect of the removal change is not
    separable there; the best rule plan is unchanged (1138).
- **Open:**
  - Why CP-SAT rescheduling with the 120-minute safety net misses more cutoffs than the factory without a tool
    (seeds 1 and 2: two days each); the replanning frequency is one lever.
  - Repair's "no new overtime" rule costs days late with repair only; allowing overtime up to the window is a
    modeling question for the user.
  - Notebook 05's stored outputs are from before the level-by-level solve; re-run and update its observations.
  - Choosing the order of competing removals in CP-SAT (permutations of $O^{\mathrm{rm}}_t$).
  - Thesis: C7$^o$ changed; no `.tex` file in `../seipl27` mentions C7, overstay or removal (grep), so no section
    is affected.
  - (Resolved in this pass, user: the rule's removal worker had become the first free one; restored to the least
    loaded, only the order of competing removals changed.)
  - `color_by="step"` fails the dataviz validator for all pairs beyond 3 steps (kept for trials); chart B now uses
    `color_by="machine"` (3 validated hues, machine-less work light grey with outline).

## 2026-11-09 (15) — [thesis] Outline: chapters 1–3 restructured — uncommitted

- **Decided (user):** chapter 2 "Foundations and Related Work" (2.1–2.4 foundations, 2.5 related work);
  chapter 3 "Research Gap and Objectives" (3.1 gap table, 3.2 research questions, 3.3 delineation and
  contributions). Foundations define only what chapters 4–5 use, plus the delineation from close alternatives
  such as the flow shop. Introduction: 1.1 motivation in plain language with a running example of an unnamed
  dental lab, 1.2 Fidentis and its needs (short), 1.3 objective and contributions, 1.4 structure.
- **Done:** `seipl27/Thesis Outline - Critique and Proposal.md` (chapters 1–3, P2 and P4 decided, running
  example as open question), `seipl27/CLAUDE.md` thesis structure.
- **Open:** running example details need clearance; related-work selection for 2.5; examiner confirmation of
  the chapter list.


## 2026-11-09 (14) — [thesis] Outline: section 2.1 for make-to-order, flow-shop question — uncommitted

- **Decided (user):** 2.1 reframed around the production type: mass customization, make-to-order in the
  production dimension, PPS decision levels for MTO, operational planning in additive manufacturing, position of
  scheduling (orders arrive released with due dates; release control and workload control out of scope; nesting
  as interface). Generic PPS hierarchies (Kellner et al. 2022) dropped as the main anchor.
- **Done:** `seipl27/Thesis Outline - Critique and Proposal.md`: 2.1 rewritten with Zotero keys and PDF pages,
  2.2 reduced to the definition of scheduling, flow-shop delineation proposed for 2.3, open questions "flow shop or
  FJSP" and "due dates", reference list split into checked in Zotero and not yet in Zotero.
- **Found:** Schuh (2006, `DJDJ74RT`, pp. 136–137, 149–150) covers the customer-order producer, so the Aachen
  PPS model handles MTO. Not supported by the library: the term "immediate release" and the claim that WLC uses
  simple dispatching because release does the control (neither is in Land & Gaalman 1996 or Stevenson et al.
  2005). Every order follows one route template ([21](21_instance-generator.md)), so a hybrid flow shop is a
  serious alternative model; the FJSP with a precedence DAG has to be justified in 4.2.
- **Open:** add Da Silveira et al. 2001, Wikner & Rudberg 2005, De Antón et al. 2023, McKay et al. 1988, a source
  for "immediate release" and flow-shop sources to Zotero; clean the creator names of Stevenson et al. 2005.


## 2026-11-10 (39) — Activity clock, serial horizon bound, level-by-level solves — uncommitted

- **Decided (user):** level 3 is the activity clock: regular shift windows, worker overtime and unattended rest count
  (time needed for the order even outside the shift); in CP-SAT a night counts to the last end in it; the horizon
  bound from a serial plan, lexicographic objectives solved level by level; symmetry breaking not needed (workers
  rarely have identical frozen work and breaks); notebooks only when the user says so. $\theta_O$ is a policy
  setting, the same across instances; only the break-even point differs per instance (explained). Fidentis: every
  operation needs a worker to start, so the nights after the longest unattended part are dead (user; kept as an
  open, instance-dependent refinement).
- **Done:** `objectives.py`: `ACTIVE_MAKESPAN` (evaluate and CP-SAT, exact in both directions; literals per
  operation and gap), level 3 of `worker_objective`; `serial_end` (moved from `cpsat.py`, shared), `horizon_bound`
  from the serial plan (worst weekday start); `Objective.levels`, `level_weights`. `planners/cpsat.py`: level-by-level
  solve (bound, hints, per-level values in `CpSatResult.levels`, weighted value from `evaluate`, lower bound for an
  early stop). `metrics.py`: `active_makespan`. Tests `tests/test_worker_objective.py` (18: a print until 22:00 counts
  840; with packaging the next morning real 1500, clock 900, CP-SAT optimum the same; unattended rest until 03:00
  1140; per-level values = evaluations, combined = weighted sum). `math/04` (O6), `06` §4, `12` §7b, `23` M1,
  `notation.md` ($C^{\mathrm{act}}_{\max}$, $\mathrm{gap}_\iota$, $\iota$; not $g$ or $G$, taken).
- **Found:** $H^{\mathrm{cal}}$ on toy-workers 21 790 → 11 800 (of which 8 days fixed margin; the gain grows with the
  number of operations). Existing lexicographic tests (tardiness then makespan) pass with the level-by-level solve,
  including the non-optimal case once its bound is computed from the levels.
- **Open:** cutting dead nights for instances where every operation starts attended; commit.

## 2026-11-10 (38) — Phase 4 review: threshold check, weights, open points — uncommitted

- **Decided (user):** review before the commit; next: a notebook with workers as an example.
- **Done:** `tests/test_worker_objective.py`: the two candidate plans of the trade-off built by hand and evaluated
  without the solver (both feasible; level 1 = $90\,\theta_O$ vs. 1; scaled by 60: 90 vs. 60), and the threshold
  pinned with $\theta_O \in \{1/89, 1/90, 1/91\}$ (late, overtime by the makespan tie-break, overtime).
- **Found:** the large numbers are the lexicographic level weights $\theta_i$ ([06](06_due-dates.md) (O3)), not
  $\theta_O$: on toy-workers $H^{\mathrm{cal}} = 21\,790$, $\operatorname{spr}(f_2) = 3060$, $\theta_2 = 21\,791$,
  $\theta_1 \approx 6.7 \cdot 10^7$, total spread $\approx 4 \cdot 10^{11}$; with about 100 operations with shares
  the estimate exceeds $2^{53}$. No thesis section on the objective or breaks exists yet (`../seipl27/Text` has only
  `kapitel1.tex`); the activity clock of level 3 is not implemented as a metric either.
- **Open:** sequential lexicographic solves (or a model-specific spread) before phase 5; symmetry breaking to
  measure; the activity-clock metric; commit.

## 2026-11-09 (37) — Phase 4 Task 5: objective levels of the worker model — uncommitted

- **Decided (user):** start Task 5; a forced late break traces back to the frozen part only (confirmed: the late
  break is computed against started shares, forced removals and taken breaks; new shares cannot push it).
  **Own (advisor review before coding):** $\theta_O$ as a fraction, level 1 scaled by its denominator to stay
  integer; overtime in CP-SAT only bounded from below (exact at the optimum, documented as a deviation); spreads
  with workers and a calendar from the bound $H^{\mathrm{cal}}$, asserted in `solve`, and a $2^{53}$ check; the
  anchor carries its breaks; the best-of-rules selection evaluates with breaks.
- **Done:** `objectives.py`: `evaluate(ci, schedule, breaks=())`, `cpsat(..., calendar_vars)` throughout,
  `CalendarVars`, `horizon_bound`, `overtime`, `tardiness_and_overtime(theta_O)`, `BREAK_PENALTY`,
  `worker_objective(theta_O)`; `planners/cpsat.py`: `_calendar` returns the objective terms (overtime per worker
  and day, past overtime, breaks with their day), horizon assertion, spread check; `control/rescheduling.py`:
  `Anchor.breaks`, objective deviation with breaks; `dispatching.best_dispatch` with breaks. Tests
  `tests/test_worker_objective.py` (10). `math/04` §4 (O4)–(O6), change log; `math/06` §4 spreads, change log;
  `math/12` §7b, change log; `notation.md` ($\theta_O$, $f_1$–$f_3$, $H_0$, $H_t$, $H$, $H^{\mathrm{cal}}$: the
  horizons were used in 06 and 12 but not registered).
- **Found:** the trade-off instance, worked out by hand first, behaves as computed: threshold $\theta_O = 1/90$;
  with $1/60$ one day late, with $1/120$ 90 minutes of overtime. Breaks rank before the makespan (job moved after
  the break). One bug: the per-day max/min of the break spread was bounded by the horizon, but breaks exist up to the
  day after it (infeasible model); now bounded by the day. The weights are large (about $4 \cdot 10^{11}$ already on
  toy-workers) because $H^{\mathrm{cal}}$ is loose; the $2^{53}$ check makes larger instances fail loudly.
  Regression: the objective, day-tardiness, CP-SAT and rescheduling tests pass unchanged (spreads change only with
  workers and a calendar).
- **Open:** a tighter $H^{\mathrm{cal}}$ (or two-stage lexicographic solves) before phase 5's larger instances; the
  exact activity clock for level 3 stays a metric; symmetry among identical workers; thesis sections on the
  objective; commit. Phase 4 complete after this task.

## 2026-11-09 (36) — Phase 4 Task 4: CP-SAT with the calendar — uncommitted

- **Decided (user):** start Task 4. **Own:** the calendar through each worker's `add_no_overlap` (night and weekend
  intervals, an overtime interval with an affine start in $\mathrm{ot}_{z,\nu}$) instead of an end-of-day variable
  linked to every share (no share-to-day link needed; $e_{z,\nu}$ of the plan not used); breaks per decision 2a,
  forced postponement as a constant; a pending removal near a break window keeps one candidate worker; serial
  calendar plan as the horizon; with workers and a calendar the planner raises without a solution instead of
  keeping the current plan (it has no current breaks).
- **Done:** `planners/cpsat.py` (`_calendar`, `_serial_end`, `_clear_start`, `CpSatResult.breaks`, frozen share
  lengths in the output, all taken breaks kept, guard removed); `cpsat_planner` returns the breaks. Tests
  `tests/test_cpsat_calendar.py` (hand optima 390 / 240, 660, 1740; zero disturbance with replay and with repair on
  six instances; pending removal → break 13:10; sweep 152 snapshot plans; targeted noon test; `execute` with
  `cpsat_planner` on seven instances); calendar guard test removed. `math/12` §7b, change log; `math/04` §5, change
  log; `notation.md` ($\underline{\mathrm{ot}}_{z,\nu}$).
- **Found:** three bugs found by the tests: (1) `_serial_end` looped forever for a 300-minute share without
  overtime (fits neither before noon nor 13:00–17:30; the model allows overtime, the bound now too, with a guard);
  (2) frozen operations without the snapshot's share lengths in the output: the checker saw a prefix of planned
  length overlapping the break; (3) taken breaks of earlier days missing from the output (C7$^b$, C14). My hand
  value 2040 for the 300-minute job was wrong: a break may start at 13:00, so 08:00–13:00 then break gives 1740.
  The coarse sweep never plans a late break; the targeted noon test does. Overtime is free so far (Task 5).
- **Open:** Task 5 (objective levels, $\theta_O$; the test "overtime only when it saves a day" needs it); the
  symmetry among identical workers; commit.

## 2026-11-09 (35) — Phase 4 Task 3: CP-SAT with workers, no calendar — uncommitted

- **Decided (user):** start Task 3. **Own:** the forced removal end in CP-SAT from a planner-side helper
  `planners.repair.forced_removals` (shared by the planners, not the checker's `forced_end`, so the checker stays
  an independent verification); each pending removal on its own, as the checker computes it. A batch's shares
  belong to its slot. Symmetry breaking among identical workers not added (hand cases solve in well under 1 s).
- **Done:** `planners/cpsat.py`: machine-less operations (C1'), share intervals per qualified worker with presence
  $v_{\eta,z}$ (prefix, suffix fixed size; whole with a size variable, interval terms must be affine), C11 per share,
  `add_no_overlap` per worker (C12), batch shares per slot (slot end as a variable), frozen started shares fixed,
  pending removal at the forced end with only the free workers, a frozen batch blocking its machine until that
  end, worker hints, workers and machine `None` in the output; the change budget skips machine-less operations;
  guard only for workers with a calendar. `compiled.reject_workers` removed. Tests `tests/test_cpsat_workers.py`
  (22: hand optima 30 / 20, 170, 19 with checker, replay and value = makespan; forced overstay and pending removal
  from snapshots; snapshot sweep 78 plans; targeted sweep with 12 forced overstays; `execute` with
  `cpsat_planner`); `test_worker_compile.py` calendar guard. `math/12` §7a, change log; `math/04` §5, change log.
  Symbols: only existing ones ($v_{\eta,z}$, $I_\eta$, $a^{\mathrm{pre}}_o$, $a^{\mathrm{suf}}_o$, $S^{\mathrm{slot}}_j$,
  $g_{j,m}$).
- **Found:** the random snapshot sweep never forces an overstay (13 of 78 snapshots have a pending removal); the
  targeted one-worker cases, set up for it from the start, give 12. All existing CP-SAT test files pass unchanged
  (456 tests).
- **Open:** Task 4 (calendar in CP-SAT); symmetry among identical workers to measure on larger instances; commit.

## 2026-11-09 (34) — C14$^f$ extended: a forced removal may postpone a break — uncommitted

- **Decided (user):** a pending removal forced later (C7$^o$) is a valid reason for a break after the window
  (open point of (33)). Working style (user): build targeted instances for rare cases from the start; while
  iterating run only the affected test files; the full suite after every task.
- **Decided (own):** general form instead of a second special case: after the window, the break starts at the
  earliest time from $\max(h^{\mathrm{B}-}, t)$ clear of the worker's frozen part (started shares and pending
  removals at the plan's forced times), $\operatorname{free}^{\mathrm{br}}_z$. A first version (break at the end of
  a busy stretch through 13:00) missed the case "free from 12:50, removal at 13:09": a 60-minute break fits nowhere
  in the window, the worker is not busy at 13:00. The old rule (a started share covering 13:00, break at its end)
  is the special case.
- **Done:** checker `break_violations` (pending removals with the plan's worker in the frozen part,
  `_clear_from`); repair: pending break after the window recomputed from the window start, `ValueError` and the old
  `forced` test removed, no new break for a day before the snapshot's; rule `break_at`: no `ValueError`, `None` only
  on the snapshot's day after the window with no frozen share before it. Tests: `test_snapshot_breaks.py` (the
  hand-built "packaging from 13:05" case is now accepted at the earliest clear start, a later one is C14),
  `test_repair_calendar.py::test_pending_removal_postpones_the_break`. `math/04` (C14$^f$ formula, change log),
  `math/05` §3, §6, change log, `math/11` §3, change log, `notation.md` ($\operatorname{free}^{\mathrm{br}}_z$; $F$
  avoided: flow time, batch family).
- **Found:** the old negative test was a state the DES never reaches (a share started while a break is due); under
  the new rule it is accepted, since at $t$ after the window nothing earlier is possible. Three change-log rows were
  added with a literal script instead of the Edit tool (slip); checked by grep, correct.
- **Open:** thesis sections on C14$^f$, if already written; commit.

## 2026-11-09 (33) — Phase 4 Task 2: shift repair with the calendar — uncommitted

- **Decided (user):** decision (1) of (31) confirmed (a forced removal may switch to another free worker); start
  Task 2. **Own (advisor review before coding):** `repair_plan(..., breaks) -> Plan` beside `repair` (as
  `dispatch_plan` / `dispatch`); the repair creates no overtime, per worker and day at most the plan's last share
  end (keeps planned overtime, so zero disturbance holds for CP-SAT plans later); pending breaks stay unless due
  or clashing with the frozen part; owed breaks added only where owed.
- **Done:** `planners/repair.py`: `repair_plan`, `_calendar` (breaks per worker and day, `fit`, `owe`),
  `shift_repair(..., fit)`, `_free_from` with the shift window (C7$^o$ as the checker: overtime, taken breaks);
  `calendar.shift_window` (from the rule's closure, `planners/dispatching.py` uses it); `control/rescheduling.py`:
  `adapt_plan` passes `current_breaks()`, uses the repaired breaks, `_same_breaks`. Tests
  `tests/test_repair_calendar.py` (zero disturbance on 6 instances × 15 rule plans, 3 hand cases, end to end with
  coverage assertions); spy in `tests/test_repair_workers.py` follows `repair_plan`. `math/05` §3, §5, §6, change
  log; `math/04` §5, change log; `math/11` change log. Symbol check: only existing symbols used
  ($\mathrm{br}$, $\widehat{\mathrm{br}}$, $h^{\mathrm{E}}$, $h^{\mathrm{B}\pm}$, $\mathrm{ot}$, $\overline{\mathrm{ot}}$).
- **Found:** worker-free repair still identical (195 runs). A first sweep (5 instances, 40 seeds, $\sigma = 0.8$,
  both policies) failed 5 runs with C14 "no break on day 2": a mill removal planned at 13:00 (no break owed)
  started at 12:01 because the mill ran short, so a break was owed on a day with only frozen shares; fixed by `owe`
  over all shares. The five sweep instances never produce a break after 13:00 or a forced overstay; two targeted
  instances do (factors only: offsets of the prints shift the oven by up to 30 min and break the timing). Coverage
  in the test over 140 runs: 274 due breaks moved, 8 forced postponements, 66 forced overstays, 34 moves to another
  day, 9 added breaks. Realized schedules: only C2 and one C14 per break realized after 13:00 (forced, legal
  against its snapshot).
- **Open:** a pending break pushed past 13:00 by a pending removal (not a started share) is not covered by
  C14$^f$; the repair raises `ValueError` like the rule; not observed ([05](05_rescheduling-frozen-part.md) §6).
  The 49 protocol titles; commit. Next: Task 3 (CP-SAT with workers).

## 2026-11-09 (32) — Phase 4 Task 1: sweep with forced overstays — uncommitted

- **Decided (user):** create a sweep that produces forced overstays (none in the sweep of (31)).
- **Done:** `tests/test_repair_workers.py::test_sweep_with_forced_overstays` (counts forced overstays through a
  wrapped `repair`); `math/05` §5.
- **Found:** rule plans put worker time next to a removal only if something becomes ready in the oven window: one
  worker and a packaging released at 6 gives 5 forced overstays in 40 runs (FIFO, MWKR); without the release
  (polishing ready at 0) and with two workers none. The hand plan with a slower polishing gives 34. All plans
  feasible.
- **Found (user's question on the late prefix):** no defect. The DES serves each worker's shares in planned
  order (no overtaking); if the planned worker is busy at a share's start, the swap rule hands it to a free
  qualified worker, otherwise the share waits. A prefix overrun is visible only when the next share is due (no
  event at the planned prefix end), so the realized schedule is the same with and without repair (checked:
  packaging by B at 15 with B qualified; by A at 30 with only A qualified). The worker blockers in the repair
  matter for the projected plan (triggers, later shares), not for this realized case.
- **Open:** as (31).

## 2026-11-09 (31) — Phase 4 Task 1: shift repair with workers, no calendar — uncommitted

- **Decided (own, to confirm):** (1) A pending removal takes the planned worker if free at the C7$^o$ end,
  otherwise the first free qualified one. The plan said "keep the remover, otherwise the forced end"; that
  contradicts the checker, whose forced end is the min over all qualified workers, so keeping a busy remover would
  end later than C7$^o$ allows; the worker change is forced like the overstay. Plan text corrected. (2) Iteration
  to a fixpoint instead of one pass in planned order or a topological order: worker blockers can be cyclic across
  workers in a feasible plan (example in [05](05_rescheduling-frozen-part.md) §3). Start values: the planned
  starts (prefix blockers end at their planned prefix end), not 0; otherwise a zero-weight cycle would left-shift
  without a deviation; trade-off recorded in §3. (3) The repair computes the forced end itself, not with the
  checker's `forced_end` (independent verification, as the rule's `removal_free`). (4) The repair emits the
  snapshot's `share_lengths` of started operations where they differ from the planned ones (the checker reads
  them, e.g. C12 after a short finished prefix); `adapt_plan` compares plans up to share lengths (`_same`), since
  the factory's plan carries none.
- **Done:** `planners/repair.py`: `shift_repair(..., workers, share_len)` with share blockers $\operatorname{bl}(\eta)$,
  no overlap with frozen shares, machine-less operations, fixpoint passes; `repair` with pending removals (C7$^o$),
  workers in the output, guard only for workers with a calendar (Task 2). `control/rescheduling.py`: `_same`.
  Guard case removed from `tests/test_worker_compile.py`; new `tests/test_repair_workers.py` (zero disturbance for
  30 rule plans, 6 hand cases, two cycles, forced overstay through `execute`, sweep 54 runs). `math/05` §2, §3
  (formulas with $\operatorname{bl}(\eta)$, $E_\eta$), §5, §6, change log; `math/04` §5, change log; `notation.md`
  ($\operatorname{bl}(\eta)$, $E_\eta$). Symbol check: $E_o$ in [06](06_due-dates.md), [12](12_cp-sat.md) is the
  same quantity; no clash.
- **Found:** worker-free repair unchanged: 195 executions (13 worker-free instances × 5 rules × 3 seeds,
  $\sigma = 0.3$, offsets ±5, repair only) give identical realized schedules and decisions before and after (also
  after `_same`). Without `_same`, 522 of 1233 `REPAIR` records of the worker sweep changed nothing (only the share
  lengths of finished shares differed); with it 789 records, 78 without a start shift (expected ends of running
  operations). The DES releases an operation at its planned start before the repair of that time point, so a late
  prefix noticed only then does not delay the next share of the same worker: the DES swap gives it to another free
  qualified worker. The sweep hits pending removals (246) and remover changes (6) but no forced overstay; covered by
  the hand test and by `execute` on the one-worker case of `tests/test_forced_overstay.py` (repairs at 8, 9, 10
  each +1; removal realized $[11, 12)$, oven batch ends at 12).
- **Open:** Task 2 (calendar: shifts, breaks, overdue break to $\max(\text{planned}, t)$); user to confirm
  decision (1); the 49 protocol titles still say "uncommitted" (only change logs filled, (30)); commit.

## 2026-11-09 (30) — Phase 4 plan (repair and CP-SAT with workers); commit hashes — no code change

- **Decided (user):** everything up to (29) committed (`78e228d`, `ef6f798`, `7274636`); continue. Phase 4 plan
  approved with the recommendations: repair first, one break per worker and working day in CP-SAT, level 0 only a
  metric, overtime weight $\theta_O$ (required parameter). Hashes filled by a script (user).
- **Done:** plan `docs/superpowers/plans/2026-11-09-workers-phase4-repair-cpsat.md` (5 tasks). The 130
  "uncommitted" change-log rows in 13 component files now carry the code commit; word diff checked: only the 130
  tokens changed.
- **Found:** exact hashes only for rows dated from 2026-11-06 (`math/` tracked since `6463434`, 2026-11-05):
  `git log -S` finds the introducing commit. Older rows were added in bulk with `6463434` (and `03_carriers.md`
  was renamed in `78e228d`), so their date gives only the candidates: the code commits of the first commit day on
  or after the row date, written as a range `a–b` when there are several (e.g. `17d05a8–28ac70f` for 2026-10-29/30;
  `e5348b0–78e228d` for 2026-11-05, since code written that evening went into `78e228d`). The protocol entries
  keep their "uncommitted" titles (history, not change logs).
- **Open:** commit.

## 2026-11-09 (29) — C14 relaxed: no break owed for a late starter — uncommitted

- **Decided (user):** not as strict as §4 ArbZG (proposal of (28) dropped): a worker who works in the morning gets
  the break scheduled even without afternoon shares (taking it is up to him); a worker without a share before the
  window may get a share later without a break; precise working times / working days per worker will come from the
  MES. Mine (interpretation, stated to the user): a break is owed on a day with a share starting before the latest
  break start.
- **Done:** checker `break_violations` (missing break only for such days); rule `break_at` (None means no break owed
  and none booked; `ValueError` only if a share started before the window); fallback "no new share that day"
  removed. 3 tests in `tests/test_rule_snapshot_calendar.py` (share at 16:00 without a break is feasible; a share at
  11:00 without a break is C14; B idle until 16:00 gets Y at 16:00 from a snapshot at 15:00, no break). Start plans
  with breaks unchanged (30), sweep coverage unchanged, no errors. [04](04_workers.md) §3 (C14), §6;
  [11](11_dispatching-rules.md) §3. Full suite 1168 passed, ruff clean.
- **Found:** in the night-mill case of (27) the removal now goes to W1 (load and order), not W2 as I had said in
  my explanation; the hand test uses a qualification to make the late starter the only candidate.
- **Open:** availability windows per worker and day from the MES (own task once the data format is known); commit.

## 2026-11-09 (28) — Break obligation by working time (ArbZG §4); proposal — no code change yet

- **User input:** a worker without shares that day may get a share without a break, and does not need one; in
  Germany a break is required from 6 hours of work (30 or 45 minutes, user unsure); the MES will provide each
  worker's availability per day (possibly a time window).
- **Checked (online, original text):** §4 ArbZG, https://www.gesetze-im-internet.de/arbzg/__4.html: breaks
  fixed in advance of at least 30 minutes for working time of more than six up to nine hours and 45 minutes for
  more than nine hours; splittable into parts of at least 15 minutes; no more than six hours in a row without a
  break. (Statute, not in Zotero.)
- **Found:** our C14 (a break on every day with any share) is stricter than the law and caused the fallback of
  entry (27). Example: night mill, seed 1, Tuesday 16:01: W2 had no Tuesday share and no Tuesday break; the pending
  L2 mill removal (program ended 14:00) could not go to W2 under C14.
- **Proposed (mine, awaiting the user):** C14 only if the working time of the day exceeds 6 h; then the company
  break (60 min, start 12:00–13:00, user 2026-11-05). Working time until MES data: span from the first share start
  to the last share end of the day (a lower bound of presence; ArbZG counts presence). Rule: plans 12:00 breaks as
  now; the fallback of (27) becomes "without a possible break, shares only while the day's span stays ≤ 6 h".
  Later task: per-worker availability windows from the MES replacing the uniform shift.
- **Open:** user decision; then checker C14, rule, `math/04` (C14 revised, source in `references.md`), tests.

## 2026-11-09 (27) — Breaks through rescheduling, task 4: the rule from a snapshot with a calendar — uncommitted

- **Decided (user):** Task 4. Mine (advisor review before coding): breaks as bookings per worker and day,
  `break_at(z, ν)` a pure, memoized function of the frozen part (never of new shares or probing order); pending
  removals booked exactly as the checker's C7$^o$ (overtime, frozen part only, before breaks); one source for the
  breaks: `dispatch_plan` returns `Plan`, `dispatch` the assignments, `default_breaks` removed; a break after the
  window not forced by a frozen share raises, except for a worker with no share that day, who then takes no new
  share that day.
- **Done:** `planners/dispatching.py` (`window`, `break_at`, `free_from` against bookings plus the day's break,
  `removal_free`, `fixed` / `frozen_time` bookings, started breaks booked, guard removed, breaks output); snapshot
  `FrozenOperation.share_lengths` (realized if done, a running prefix at least until $t + 1$, planned otherwise),
  used by the checker's `_frozen_worker_time` and the rule; `tests/test_rule_snapshot_calendar.py` (7 hand cases,
  sweep over 5 instances × 6 seeds); `tests/test_dispatching_workers.py` on `dispatch_plan`. Regression: 30 calendar
  start plans with breaks and 195 worker-free plans identical to before. [11](11_dispatching-rules.md) §3, §5;
  [04](04_workers.md) §5, §6; [13](13_des.md) §6. Full suite 1165 passed, ruff clean.
- **Found:**
  - The first sweep covered too little (toy-workers ends at 170, before noon; no moved break, no pending
    removal). Rebuilt over instances around noon, the shift end and overnight, with the realized horizon;
    coverage measured (taken and moved breaks, pending removals, 7 forced overstays).
  - Night mill: a worker with no share on Tuesday and no break (none planned that day) would have got a share at
    16:01, which makes C14 impossible → the rule now leaves such a worker out for that day.
  - toy-noon: a prefix done earlier than planned, followed by its break, looked like a share during the break,
    because the snapshot showed planned share lengths → `share_lengths` in the snapshot; this also resolves the
    open point on overrunning prefixes (hand test: forced break at 311 after a running prefix).
  - Symbol check: `11` still had $L^{\mathrm{B}}$, `13` and `23` still $\bar O$, `11` and `13` still $W_\eta$, and
    `13` used $v$ for a worker (clash with $v_{\eta,z}$) → fixed ($z'$); the earlier verification missed them
    (escaping in the search pattern).
- **Open:** breaks for every worker and working day (alternative to "no new share that day", changes start plans);
  repair with workers (phase 4); commit.

## 2026-11-09 (26) — Breaks through rescheduling, task 3: planner interface, plan update, execute — uncommitted

- **Decided (user):** Task 3 (decision 1 (a): planners return breaks). Mine: `model.schedule.Plan` as a
  NamedTuple (internal, no Pydantic in the hot path; `Schedule` stays the file format); `_reschedule` returns the
  accepted `Plan` or `None`; the repair keeps the breaks (`update_plan(plan)` with `breaks=None`).
- **Done:** `Planner` returns `Plan`; `dispatch_planner` returns the rule plan with `default_breaks`,
  `cpsat_planner` with no breaks; `_reschedule` checks the planner's breaks; `adapt_plan` hands accepted breaks to
  `Simulation.update_plan(plan, breaks)`; `Simulation.current_breaks()`, `_replace_breaks` (taken kept, pending
  replaced, wake-ups); `execute(..., breaks)` and `ExecutionResult.breaks` from the DES (was always empty).
  `tests/test_break_handover.py` (6 tests by hand); `tests/test_rescheduling.py` own planner returns `Plan`. All
  other rescheduling tests unchanged in their results. [04](04_workers.md) §5, [05](05_rescheduling-frozen-part.md)
  §5, [13](13_des.md) §7. Symbol check: no new symbols. Full suite 1130 passed, ruff clean.
- **Found:** my hand value for the packaging start was wrong (300); the DES is right with 320, since Gegenbetten
  really ends at 320 (prefix to 260 plus 60 rest). A due break not yet taken keeps its planned start in
  `current_breaks()`, which lies before $t$; once repair handles workers (phase 4), the repair path must move such a
  break to $\ge t$ or C6$^b$ rejects the plan.
- **Open:** Task 4 (rule from a snapshot with a calendar); the overdue pending break in the repair path (phase 4);
  commit.

## 2026-11-09 (25) — Symbol renames applied; literature correspondence; rule in notation.md — uncommitted

- **Decided (user):** apply all renames of entry (24) with worker index $z$ and $W_o$.
- **Done (Edit tool only, change log per file):**
  - [notation](notation.md): the rule (one base letter = one quantity; subscripts for index or subset; accents for
    variants of the same quantity; follow the literature; check before writing) in the header; all rows; new rows
    $\nu$, $\mathrm{ot}_{z,\nu}$, $e_{z,\nu}$; second correspondence table (workers, objectives, batching,
    carriers) against Berti et al. (2021), Wang et al. (2025), Dauzère-Pérès et al. (2024), Fowler & Mönch (2022),
    Potts & Kovalyov (2000), Pinedo (2022), Li et al. (2026), Lee et al. (2020), Liu et al. (2024).
  - [04](04_workers.md): $w \to z$, $d \to \nu$, $W_\eta \to W_o$ (prose: one qualified set per operation, Berti's
    $W_k$ per machine), $O_{w,d}, \bar O \to \mathrm{ot}_{z,\nu}, \overline{\mathrm{ot}}$, $L^{\mathrm{B}} \to
    p^{\mathrm{br}}$, $V_w \to V_z$; [13](13_des.md), [23](23_metrics.md) ($z$, $\nu$; $D_M \to N_M$);
    [11](11_dispatching-rules.md) ($\rho_o \to \underline{S}_o$, $f_m \to \phi_m$, $W_m \to V_m$, $B_m \to
    V^{\mathrm{q}}_m$, $w_k \to \mathrm{wr}_k$, successor $s \to o'$); [05](05_rescheduling-frozen-part.md)
    ($\tau \to \delta_t$, $B(o) \to \operatorname{bl}(o)$); [06](06_due-dates.md) ($\theta_k \to \mathrm{DDT}_k$,
    $w_i \to \theta_i$ with Pinedo, $s(f) \to \operatorname{spr}(f)$); [21](21_instance-generator.md)
    ($\mathrm{DDT}$); [22](22_scenarios.md) ($a, b \to \Delta^{-}_{\max}, \Delta^{+}_{\max}$);
    [03](03_carriers.md), [12](12_cp-sat.md) ($S^B_j \to S^{\mathrm{slot}}_j$, $z_{j,m} \to g_{j,m}$).
  - [references](references.md): Lee et al. (2020) `AUGM8B83`, Liu et al. (2024) `5YDNRDES`, Wang et al. (2025)
    `QJHCEX6V` added; notation uses added to Berti, Dauzère-Pérès, Fowler & Mönch, Pinedo, Potts & Kovalyov.
- **Found:**
  - The extracted text of Dauzère-Pérès et al. (2024) shows the printed page 422 at the end of the batching
    passage: capacity $b$ on p. 422 (the **[uncertain]** of entry (24) resolved).
  - Mine, by the new rule: $D_M$ (a count) next to $D_S$ (a deviation) → $N_M$.
  - Still open by the rule: $Q$ (carrier capacity in size units) and $Q_R$ (maximum carriers per run, generator)
    in [21](21_instance-generator.md) / [03](03_carriers.md).
  - Old symbols left only in change logs and the protocol (history), checked by search.
- **Open:** $Q$ / $Q_R$; code comments and notebooks use names, not symbols (unchanged); commit.
- **Decided (user, afterwards):** $Q$ / $Q_R$ stay (both carrier capacities). Mine, as the reason in
  [notation](notation.md): one quantity "capacity" on two containers (a carrier in size units, a run in carriers),
  the allowed pattern like $V_m$, $V_z$. Clash check of `math/` complete.

## 2026-11-09 (24) — Symbol-clash renames proposed; notation check made a standing rule — uncommitted

- **Decided (user):** when writing a new formula or adding a variable, always check `notation.md` first. Added to
  `CLAUDE.md` (section "Mathematical documentation", `notation.md` bullet), together with the clash check after
  every task, phase and at the end.
- **Proposed (mine, awaiting the user):** keep the core model and the standard scheduling letters ($O$, $W$, $w$,
  $b$, $\tau(b)$, $d_k$, $L_k$, $T_k$, $U_k$, the objective $f$, the carrier step $s$); rename the local helper
  symbols of the rule (11), the policy (05), the scenarios (22), the objectives (06) and the calendar durations:
  - late / early offset $b$, $a$ (22) → $\Delta^{+}_{\max}$, $\Delta^{-}_{\max}$ (offset family $\Delta_o$);
  - period $\tau$ (05) → $\delta_t$ (threshold family $\delta_C$, $\delta_S$, $\delta_f$);
  - overtime $O_{w,d}$, $\bar O$ (04) → $\mathrm{ot}_{w,d}$, $\overline{\mathrm{ot}}$ (upright like $\mathrm{br}$);
  - break length $L^{\mathrm{B}}$ → $p^{\mathrm{br}}$ (duration family $p$);
  - machine load $W_m$ (11) → $V_m$ (load family with $V_w$); backlog $B_m$ (11) → $V^{\mathrm{q}}_m$;
  - remaining work $w_k$ (11) → $\mathrm{wr}_k$; weights $w_i$ (06) → $\alpha_i$;
  - ready time $\rho_o$ (11) → $\underline{S}_o$ (earliest start, lower bound like $\underline{p}_o$);
  - machine free time $f_m$ (11) → $\phi_m$;
  - blockers $B(o)$ (05) → $\operatorname{bl}(o)$ (upright like $\operatorname{prev}(o)$);
  - successor $s$ in the LRP formula (11) → $o'$; spread $s(f)$ (06) → $\operatorname{spr}(f)$;
  - batch slot start $S^B_j$ (03, 12) → $S^{\mathrm{slot}}_j$ (frees the superscript B for the break);
  - day index $d$ vs. due date $d_k$: open, options in the user message.
  - Left: $\lambda$ (03) vs. $\Lambda_k$ (06) (case differs, both local).
- **Found:** thesis `seipl27/notation.tex` is a 3-line stub; no thesis text uses any of these symbols.
- **Decided (user, afterwards):** renames accepted in principle; ground the notation in the literature where
  possible. **Checked in Zotero** (full text, PDF pages):
  - Objectives: Dauzère-Pérès et al. (2024) `ZSNHKWD6`, PDF p. 4, Table 1: $d_j$ due date, $w_j$ job weight,
    $C_j$, $L_j, E_j, T_j, U_j$. Fowler & Mönch (2022) `H6SPCTKI`, PDF p. 4: $r_j$ release (or ready time),
    $p_j$, $d_j$, $w_j$. Pinedo (2022) `5Y6PACF8`, PDF p. 95: weights of objectives $\theta_1, \theta_2$ for
    objectives $\gamma_1, \gamma_2$, $\mathrm{Lex}(\gamma_1, \gamma_2)$. → our $d_k, L_k, T_k, U_k$ match; level
    weights $w_i$ → $\theta_i$ (Pinedo) instead of $\alpha_i$.
  - Due-date tightness: Li et al. (2026) `6GGUPZNL`, PDF p. 11: $D_i = A_i + (\sum_j t_{i,j}) \cdot DDT$, a factor
    named DDT, not $\theta$. → our $\theta_k$ is own; rename to $\mathrm{DDT}_k$ (frees $\theta$ for the weights).
  - Workers (DRC): Berti et al. (2021) `8F7AYGYK`, PDF p. 5: $W$ set of workers, $z$ worker index, $W_k$ candidate
    workers for machine $k$. Wang et al. (2025) `QJHCEX6V`, PDF p. 7, Table 2: $W = \{1, \dots, w\}$, worker index
    $s$, $F_s$ / $F_k$ total working time of worker / machine. → $W$ and $W_\eta$ match; worker index: literature
    uses $z$ or $s$, our $w$ clashes with the standard job weight $w_j$ (open, user message). Load $V_w$, $V_m$
    kept: Wang's $F$ would clash with the flow time $\bar F$ ([23](23_metrics.md)).
  - Batching: Potts & Kovalyov (2000) `26Z9YF55`, PDF p. 3 and Dauzère-Pérès et al. (2024) PDF p. 14
    **[uncertain: printed page]**: batch capacity $b$; Fowler & Mönch (2022) PDF p. 4: $B$. → our capacity $c_s$
    deviates but clashes with nothing; carrier $b$ is our own concept and uses the literature's capacity letter
    (kept, deviation to be noted in the correspondence table).
  - Carriers / pallets: Lee et al. (2020) `AUGM8B83`, PDF p. 4: pallet index $l$; Liu et al. (2024) `5YDNRDES`,
    PDF p. 4: fixture set $F$, index $f$. No standard for a carrier.
  - Calendar: Lunardi et al. (2020) `8Z7BQGIF`, PDF p. 5: unavailability periods per machine as intervals
    **[uncertain: formula garbled in the extracted text]**. No literature symbol for breaks or overtime:
    $\mathrm{br}$, $\mathrm{ot}$ own.
  - Rule state ($\phi_m$, $V_m$, $V^{\mathrm{q}}_m$, $\mathrm{wr}_k$, $\underline{S}_o$), policy ($\delta_t$,
    $\operatorname{bl}(o)$), offsets ($\Delta^\pm_{\max}$): no symbols in the papers read (prose or own); own.
  - The DRC review Xu et al. (2011) `K82ZAAIS` has no formal notation; Kasapidis et al. (2025) `VV6ZWRPB` model
    tools and non-renewable resources, not workers.
- **Open:** worker index ($w$ kept vs. $z$ as in Berti et al.); correspondence table in `notation.md` extended by
  workers, batching and objectives; then rename file by file with the Edit tool; commit.
- **Decided (user, afterwards):** worker index $z$ (Berti et al. 2021); the CP-SAT slot machine choice
  $z_{j,m}$ → $g_{j,m}$ (mine). User question "why not $W_k$": Berti's $W_k$ is per machine; ours must be per
  operation (machine-less operations; qualification depends on the step), and one operation has one qualified set
  for all its shares (`WorkerShare.qualified`), so $W_\eta$ → $W_o$ (mine, proposed). User: a base letter told
  apart only by its subscript is hard to read (example $\theta_k$ tightness vs. $\theta_i$ weights; already
  resolved by $\mathrm{DDT}_k$). **Rule stated (mine, matches the papers read):** one base letter means one
  quantity; subscripts only name the index or a subset; accents mark variants of the same quantity (planned,
  realized, expected). Same pattern in Wang et al. (2025) `QJHCEX6V` ($F_s$, $F_k$: one quantity, two resources),
  Berti et al. (2021) `8F7AYGYK` ($W$, $W_k$); counterexample avoided: Berti et al. use $M$ for the machine set and
  the number of machines (PDF p. 5).

## 2026-11-09 (23) — Breaks through rescheduling, task 2: forced overstay; symbol-clash check — uncommitted

- **Decided (user):** Task 2; decision 3 (a) with the principle of entry (20). Mine: the checker computes the forced
  end itself (`forced_end`, independent of the rule): earliest time a qualified worker is free of the frozen part
  (started shares and started breaks) within the shift window C13; the plan's end must equal it (so "forced" and
  "shortest" are one check; without a disturbance it is the expected end).
- **Done:** checker `forced_end`, `_free_from`, `frozen_changed(..., end)`, `_frozen_worker_time(...,
  with_breaks)`; snapshot: expected end $\max(\hat S_o + p,\ t + a^{\mathrm{suf}}_o)$ for a pending suffix (was
  $t + 1$); rule books a pending suffix at the earliest free time and moves the frozen operation's end (batch,
  machine, successors); DES `_apply` takes the plan's worker for a share not started of a running operation.
  `tests/test_forced_overstay.py` (8 tests, by hand; see [04](04_workers.md) §5); the raising test in
  `tests/test_dispatching_workers.py` replaced. [04](04_workers.md) §3 (C7$^o$), §5;
  [05](05_rescheduling-frozen-part.md) §3; [11](11_dispatching-rules.md) §3; [13](13_des.md) §6;
  [notation](notation.md) ($\tilde C_o$, $\operatorname{free}_w$). Worker-free plans still identical (195). Full
  suite 1124 passed, ruff clean.
- **Found:**
  - Before, `update_plan` ignored the plan's worker for a share not started of a running operation, so the
    rule's choice for a pending removal (phase 3 task 4) never reached the factory. Fixed.
  - The snapshot expected a waiting removal at $t + 1$, i.e. starting before $t$ for $a^{\mathrm{suf}}_o > 1$.
    Fixed.
  - A test run of 9:27 h was the computer sleeping overnight, not a hang (rerun 7.6 s).
- **Found (symbol-clash check of [notation](notation.md), user todo; all older than this task):**
  - $b$: carrier index ($\mathcal{B}$, [03](03_carriers.md)) and the maximum late offset ([22](22_scenarios.md)).
  - $\tau$: carrier kind $\tau(b)$ ([03](03_carriers.md)) and the rescheduling period ([05](05_rescheduling-frozen-part.md)).
  - $O$: operations, $\bar O$ max overtime and $O_{w,d}$ overtime ([04](04_workers.md)).
  - $W$: worker set, $W_\eta$ qualified workers and $W_m$ machine load ([11](11_dispatching-rules.md)).
  - $w$: worker index, $w_k$ remaining work ([11](11_dispatching-rules.md)) and $w_i$ weights ([23](23_metrics.md)/objectives).
  - $\rho$: $\rho_s$ ([03](03_carriers.md)) and the ready time $\rho_o$ ([11](11_dispatching-rules.md)).
  - $B$: backlog $B_m$ ([11](11_dispatching-rules.md)) and blockers $B(o)$ ([05](05_rescheduling-frozen-part.md)).
  - $L$: break length $L^{\mathrm{B}}$ and lateness $L_k$ ([06](06_due-dates.md)).
  - $f$: machine free time $f_m$ and the objective $f$ ($\Delta f$, $\delta_f$, $s(f)$).
  - $d$: due date $d_k$ and the day index $d$ ([04](04_workers.md); the day index is not in the table).
  - Milder: $a$ (early offset) vs. $a^{\mathrm{pre/suf}}_o$; the superscript B for the break ($h^{\mathrm{B}\pm}$,
    $L^{\mathrm{B}}$) and the batch slot ($S^B_j$).
- **Open:** renaming the clashes (user decision; the thesis does not use any yet); Task 3; commit.

## 2026-11-08 (22) — Symbol clashes: break start and worker assignment renamed — uncommitted

- **Decided (user):** rename the break symbol; the user's proposal `br`, taken upright as one name
  $\mathrm{br}_{w,d}$ (italic $br$ would read as $b \cdot r$, $r$ is the release; upright multi-letter names are
  house style in [04](04_workers.md): $\operatorname{day}$, $\operatorname{mod}$, $\operatorname{start}$). Realized:
  $\widehat{\mathrm{br}}_{w,d}$. Mine: worker assignment $y_{\eta,w}$ → $v_{\eta,w}$ (fits the worker load $V_w$).
  **Todo (user):** check all symbols for clashes after every task, after every phase, and at the end.
- **Done:** [04](04_workers.md) (12 places), [13](13_des.md), [23](23_metrics.md), [notation](notation.md)
  renamed with the Edit tool, change logs. Thesis: neither symbol used yet.
- **Found:** a second clash, found while searching for a free name: $y_{o,j}$ (CP-SAT batch slot,
  [03](03_carriers.md)) and $y_{\eta,w}$ (worker share). $S^{B}_j$ (batch slot start) ruled out $S^{\mathrm{B}}$ for
  the break.
- **Open:** symbol-clash check as a standing step (in the plan files' task checklists); commit.

## 2026-11-08 (21) — Breaks through rescheduling, task 1: breaks in the snapshot and the checker — uncommitted

- **Decided (user):** decisions 1–3 of `docs/superpowers/plans/2026-11-08-breaks-rescheduling.md` all (a): planners
  return breaks with the assignments; forced postponement; forced overstay. Start Task 1. Mine: the snapshot's
  breaks are realized history and not checked against the window (like C2 for frozen operations); the forced
  condition uses the frozen share intervals as a planner sees them (snapshot times, planned share lengths).
- **Done:** `Snapshot.breaks`, `snapshot(..., breaks)`, `Simulation.snapshot()` passes its breaks; checker
  `breaks_changed` (C6$^b$, C7$^b$), `break_violations(..., snapshot)` (history, C14$^f$), `_frozen_worker_time`.
  `tests/test_snapshot_breaks.py`, 11 tests by hand (see [04](04_workers.md) §5). Symbols $y_{\eta,w}$, $I_\eta$,
  $b_{w,d}$ (pending since phase 1) and $\hat b_{w,d}$ added to [notation](notation.md); [04](04_workers.md) §3,
  §5, §6; [05](05_rescheduling-frozen-part.md) §3; [13](13_des.md) §6. Full suite 1117 passed (also under load,
  4.3 min: the patched CP-SAT tests held), ruff clean.
- **Found:** my first hand plan put B's packaging at 12:31 inside B's break [12:00, 13:00); the checker caught it
  (test corrected to 13:00). A running prefix appears in the snapshot only with its planned length, so a break
  forced by an overrunning prefix would be rejected (C14$^f$); whole shares work. Recorded as an open point in
  [04](04_workers.md) §6. $b_{w,d}$ shares its letter with the maximum late offset $b$ of [22](22_scenarios.md);
  distinguished by the subscript, noted in the notation table.
- **Open:** Task 2 (forced overstay); the prefix limitation; whether to rename $b$ in [22](22_scenarios.md); commit.

## 2026-11-08 (20) — Test for a pending removal without a free worker; plan: breaks through rescheduling — uncommitted

- **Decided (user):** plan the breaks task; write a test for the pending-removal case. Answered: the "195 plans"
  are 13 worker-free instances (Mk01–Mk10, `toy-3x3`, `toy-dag-3x4`, `toy-carriers`) × 15 rule combinations,
  compared with a scratch script (not a repo test).
- **Done:** `tests/test_dispatching_workers.py::test_pending_removal_without_a_free_worker_raises` (one worker,
  polishing at factor 2, snapshot at 8: polishing expected until 9, oven removal [8, 9) pending, `dispatch`
  raises; passes). Plan `docs/superpowers/plans/2026-11-08-breaks-rescheduling.md` (3 decisions for the user,
  4 tasks).
- **Found:** the pending-removal case is reachable in an ordinary DES run, not only constructed: one overrunning
  share of the only qualified worker would crash a rescheduling run. Taken into the plan (decision 3, Task 2;
  recommendation: planned overstay, C7 relaxed for a running operation with a pending suffix). Thesis: no affected
  section written yet (`seipl27/Text/kapitel1.tex` empty).
- **Open:** the user's decisions 1–3 of the plan; commit.
- **Decided (user, afterwards):** a planner must never cause a postponed break past the window or an oven
  overstay; forced by the frozen part (disturbance), the shortest delay is accepted. Decisions 2 and 3 settled
  accordingly (forced postponement, forced overstay, both checked as forced and shortest); decision 1 (breaks in
  the planner interface) still open. Answered: a break pending after 13:00 arises only from disturbances (overrun
  or late start of the worker's share), since the rule keeps shares out of 12:00–13:00 and the DES takes a due break
  as soon as the worker is free.
- **Found (user question on instances):** every feature got its own mini instance and tests (`toy-dag-3x4`,
  `toy-carriers`, `toy-workers`, dict instances in the tests); older JSON instances changed only their
  `schema_version` at each increment (new fields optional with "off" defaults), Brandimarte stays `.fjs`. No
  instance combines all features yet; the dental example of the generator (phase 5) will be the first.

## 2026-11-08 (19) — Flaky CP-SAT replay test; workers, phase 3 task 4: rule plans from a snapshot — uncommitted

- **Decided (user):** patch the second flaky Mk10 test, then Task 4. User question: does the day-0 break shortcut
  of `default_breaks` matter for rescheduling? Answer (mine): the shortcut does not (times count from the
  instance's $t = 0$, snapshots have $t \ge 0$), but breaks do not travel through rescheduling at all (see
  Found). Mine: Task 4 without calendar; `dispatch` from a snapshot with workers **and** calendar raises
  `NotImplementedError`; breaks through rescheduling become their own task.
- **Done:** `tests/test_des.py::test_replay_of_cpsat_plan_equals_plan_and_keeps_its_makespan` with
  `deterministic_time=0.05` (12 passed, 27.6 s). `planners/dispatching.py`: worker helpers before the frozen part;
  started shares of frozen operations booked with their workers (a batch once); pending shares (removal of a
  running oven) get a worker by `pick` (least $V_w$, then index), the same list for all batch members; frozen
  machine-less operations; parts of a partly started run wait for their workers. 12 new tests in
  `tests/test_dispatching_workers.py` (by hand: pending oven removal and the continued run at $t = 9$; frozen
  Gegenbetten at factor 2 keeps A; 10 snapshots × 5 disturbed seeds × 15 rules × 2 instances pass the checker
  against the snapshot; calendar guard). Worker-free plans still identical (195). Full suite 1106 passed, ruff
  clean. [11](11_dispatching-rules.md)
  §3, §5; [04](04_workers.md) §5; plan file Task 4.
- **Found:** breaks do not travel through rescheduling: `Snapshot` has no breaks, the planner interface returns
  only assignments, `control.rescheduling.execute` starts the `Simulation` without breaks, so on a calendar
  instance `Simulation(...)` and `update_plan` would report C14 (missing breaks). After a snapshot the rule's fixed
  12:00 break would also ignore a break the DES postponed (e.g. to 12:20), so a share at 13:00 could overlap it.
  `execute` with workers is blocked anyway, since repair still rejects workers (phase 4).
- **Open:** breaks through rescheduling (snapshot breaks, rule breaks after a snapshot, planner interface,
  `execute`); a pending removal with no free qualified worker raises `ValueError` (not observed, no test);
  commit.

## 2026-11-07 (18) — Workers, phase 3 task 3: calendar in the dispatching rule — uncommitted

- **Decided (user):** keep the gap booking of Task 2, start Task 3. Mine: the worker gap search and
  `calendar.next_start` (latest $= h^{\mathrm{E}}$, no overtime, break fixed at 12:00) are applied alternately
  until both hold; `default_breaks(ci, plan)` returns one break at $h^{\mathrm{B}-}$ per worker and working day with
  one of its shares, `dispatch` keeps its return type (how breaks travel through the planner interface stays a
  phase 4 question); an operation whose shares never fit the shifts together raises `ValueError` (no fit within
  two weeks after the last booking; without this guard the fixpoint would not terminate, e.g. a 14-hour oven
  program).
- **Done:** `planners/dispatching.py` (`free_from` with the calendar, termination guard in `worker_start`,
  `default_breaks`); 27 new tests in `tests/test_dispatching_workers.py` (by hand: share pushed past 12:00 and 1 day
  late, Friday 17:00 → Monday 08:00 on time, a 300-minute share raises, a 14-hour oven raises, a 600-minute mill run
  with removal at 08:00 the next morning and the machine blocked; all 15 rule combinations on `toy-workers` with
  calendar and on the night carrier instance pass the checker with `default_breaks` and replay unchanged incl.
  breaks; no breaks without a calendar). Worker-free plans still identical to before (195). Full suite 1093
  passed, 1 failed (`tests/test_des.py::test_replay_of_cpsat_plan_equals_plan_and_keeps_its_makespan[BrandimarteMk10]`,
  no CP-SAT solution within the 1 s wall-clock limit while the suite ran 4.6 min under load; alone 12 passed in
  15.6 s; unrelated to the rule); ruff clean.
  [11](11_dispatching-rules.md) §3, §5; [04](04_workers.md) §5.
- **Found:** with these hand cases the rule needed no special code for night runs: the attended removal's whole
  share is simply not free before 08:00.
- **Open:** Task 4 (rule plans from a snapshot with workers); a day-0 break before $t = 0$ (origin after the break
  window) is left out by `default_breaks` (shortcut, C14 reports it); the Mk10 CP-SAT replay test has the same
  wall-clock flakiness as the test patched in (15), same fix possible (`deterministic_time`); commit.

## 2026-11-06 (17) — Workers, phase 3 task 2: shares and machine-less operations in the dispatching rule — uncommitted

- **Decided (user):** start Task 2. Mine: **workers are booked into gaps of their busy intervals, not
  append-only** (deviation from item 3 of the approved phase 3 plan, plan file edited): a suffix share (oven
  removal) is booked when the oven run is planned, so append-only would block its worker for the whole oven
  program. Machines stay append-only. Candidate start includes the workers (fixpoint over the shares); per share
  least worker load $V_w$ (new symbol, [notation](notation.md)), then lowest index; batch shares booked once; run
  parts placed one after the other, each when its workers are free (machine blocked meanwhile, C9); `dispatch` from
  a snapshot with workers raises until Task 4.
- **Done:** `planners/dispatching.py` (guard removed, `free_from`, `worker_start`, `take_workers`, `_spans`;
  machine `None` kept as `None`, never as a negative index); `tests/test_dispatching_workers.py` (hand plans on
  `toy-workers` without calendar and on the carrier instance, batch with a second printer, all 15 rule
  combinations × 2 instances pass the checker and the zero-disturbance replay, snapshot guard); guard test in
  `tests/test_worker_compile.py` reduced to CP-SAT and repair. Full suite 1058 passed, ruff clean. [11](11_dispatching-rules.md) §3, §5, §6;
  [04](04_workers.md) §5.
- **Found:** a first version moved the `f_m` update after the placement; ECT reads $f_m$ in `make_ready` of the
  successors, and 53 of 195 worker-free plans changed. Restored the old order (update before placement, a run's
  end afterwards); then all 195 worker-free plans (Mk01–Mk10, three toys, 15 combinations) are identical to the
  previous version.
- **Open:** Task 3 (calendar in the rule, `default_breaks`); no hand test yet for a run removal that waits for a
  worker (covered only by the checker/replay sweep); commit.

## 2026-11-06 (16) — Workers, phase 3 task 1: calendar availability helper — uncommitted

- **Decided (user):** phase 3 plan approved, start Task 1; `math/` and `CLAUDE.md` are tracked in Git (user
  commit `6463434`; phase 1 in `e5348b0`). Mine: `CLAUDE.md` sentence "math/ is not in the Git repository"
  corrected accordingly; `next_start` places the break at its earliest start (the rule's fixed 12:00 break) and
  raises for a share longer than both shift parts.
- **Done:** `calendar.next_start`; 11 tests in `tests/test_calendar.py` (by hand); full suite 1026 passed (incl.
  the patched Mk10 test under full load), ruff clean. [04](04_workers.md) §5.
- **Found:** phase 2 and the later passes (2026-11-05 (9) to (15)) are not committed yet.
- **Open:** Task 2 (shares and machine-less operations in the rule); commit hashes for the change logs from now on.

## 2026-11-06 (15) — Deterministic CP-SAT limit in a test; phase 3 plan — uncommitted

- **Decided (user):** patch the flaky Mk10 test; 19:30 is a hard limit; plan phase 3. Mine: `solve(...,
  deterministic_time=None)` as an optional work-based limit (OR-Tools `max_deterministic_time`, checked in the
  OR-Tools docs via Context7: counted from operation counters, independent of machine speed and load); the test
  uses `deterministic_time=0.05` (1 took 138 s for the 12 instances, 0.05 takes 18.5 s).
- **Done:** `planners/cpsat.py` parameter; `tests/test_rescheduling.py::test_zero_disturbance_with_repair_for_cpsat_plans`
  with the deterministic limit and an assertion that a plan was found (12 passed); plan
  `docs/superpowers/plans/2026-11-06-workers-phase3-dispatching.md` (4 tasks).
- **Found:** the user's question about "LaTeX": the formulas in `math/*.md` are LaTeX inside Markdown (`$...$`,
  as `CLAUDE.md` asks); the tab came from applying edits to `math/04_workers.md` with an ad-hoc Python script, where
  `\t` in `\text` is an escape. From now on `math/` files are edited with the Edit tool only.
- **Decided (user, afterwards):** 19:30 stays hard in the plan (C13); in execution a share that runs past 19:30 is
  finished and counted as an overrun (metric `overruns`), not interrupted: an interrupted operation cannot be
  handled by the planners and is out of scope. No code change (current DES behavior).
- **Open:** the CP-SAT reproducibility todo of 2026-11-04 (4) can now use `deterministic_time`;
  phase 3 plan approval; commit.

## 2026-11-06 (14) — Workers, phase 2 task 4: snapshot with workers, metrics — uncommitted (phase 2 complete)

- **Decided (user):** start Task 4. Mine: `FrozenOperation.workers` with `None` for a share not started yet (the
  pending removal of a running oven may still change); C7 compares only the workers of started shares; worker
  metrics as own definitions from the realized share intervals (reusing the checker's `worker_intervals`) and the
  realized breaks; `ExecutionResult.breaks`.
- **Done:** `sim/snapshot.py` (machine optional, expected end with fixed durations, workers of started shares,
  batch members via their first operation); `check.feasibility.frozen_changed` with workers, `worker_intervals`
  public; `control.rescheduling.ExecutionResult.breaks`; `metrics._worker_metrics` (`overstay`, `swaps`,
  `overtime`, `overruns`, `break_postponement`, `break_spread`); `tests/test_worker_snapshot_metrics.py` (8 tests,
  hand values); [13](13_des.md) §6, [23](23_metrics.md) M7, [04](04_workers.md) §5.
- **Found:** full suite 1014 passed, 1 failed:
  `test_rescheduling.py::test_zero_disturbance_with_repair_for_cpsat_plans[BrandimarteMk10]`. CP-SAT with
  `time_limit=1` found no solution under the load of the full run, so the plan was empty and the DES rejected
  it; the test passes alone (12/12). Not caused by this change; same root cause as the reproducibility todo of
  2026-11-04 (4) (wall-clock time limit). A `\t` in LaTeX written via a script became a tab in 04 (fixed).
- **Open:** that test's time limit (todo, with the CP-SAT reproducibility item); phase 2 is complete (DES with
  workers, calendar, swap rule, snapshot, metrics); next phase 3 (dispatching rule with workers and calendar);
  commit.

## 2026-11-06 (13) — [thesis] Bibliography: biblatex + biber — uncommitted

- **Decided (user):** switch from BibTeX `ieeetr` to biblatex + biber with `style=ieee`, because `ieeetr.bst` prints
  neither URL nor DOI.
- **Done:** `seipl27/main.tex`: `csquotes`, `biblatex` (`backend=biber,style=ieee`), `\addbibresource{Bib/stud77.bib}`,
  `\printbibliography[heading=bibintoc]`; `seipl27/CLAUDE.md` citation style and export format (Better BibLaTeX)
  updated. Clean build (stale `main.bbl` from BibTeX removed); scratch test with two entries from
  [references.md](references.md) prints DOIs and handles accents.
- **Done (later the same day):** user added the Better BibLaTeX export (73 entries); `.latexmkrc` comment updated to
  biber, `\usepackage[T1]{fontenc}` added (user); `check-build` script fixed: its pattern missed biber warnings,
  which carry a `[ms] Module.pm:line>` prefix, so every biber warning had been reported as a clean build.
- **Found:** with `\nocite{*}` all 73 entries build; biber warns about 5 book entries with two ISBNs in one field
  (print + e-book). 7 entries have no year in the key (no author or no date in Zotero). Two overfull lines in
  the bibliography (long URLs).
- **Open:** fix the 5 ISBN fields and the incomplete entries in Zotero.

## 2026-11-06 — Workers, phase 2 task 3: swap rule; 03 renamed to carriers — uncommitted

- **Decided (user):** start Task 3; rename `math/03_loads.md` to carriers and cover blanks in its intro. Mine: the
  swap rule also applies to the oven removal (it can prevent an overstay); a swap is only tried when the planned
  worker is busy (on a share or a break), not when it merely waits for an earlier share of its own.
- **Done:** `math/03_carriers.md` (renamed; title, status and carrier definition with plates and blanks; outdated
  oven sentence fixed; change log); links in `math/`, `CLAUDE.md`, code comments, tests, notebook 05 and the
  unpublished schema 0.6 updated (published schemas 0.4/0.5 left as they are). DES: `_swap`,
  `_planned_share_start`, `_fits_shift` (shared with `_in_shift`), SWAP log record, all batch members get the new
  worker; `tests/test_des_swap.py` (7 tests); the two-worker overstay example now swaps, so the overstay test uses
  one worker (overstay 3 by hand); full suite 1007 passed, ruff clean. [13](13_des.md) §3, [04](04_workers.md) §5.
- **Found:** with two workers the earlier overstay example is resolved by the swap rule (W2 unloads at 8 and also
  takes L1's mill setup at 9): the rule reduces overstay as intended. No reference to `03_loads.md` in `seipl27`.
- **Open:** Task 4 (snapshot with workers, metrics); commit.

## 2026-11-05 (12) — [thesis] Outline: separate model chapter — uncommitted

- **Decided (user):** P1, the former chapter 4 "Methodology" is split into 4 "Problem Analysis and Formal Model"
  (process chain and SRS requirements, formal model, Fidentis application example) and 5 "Solution Approach and
  Implementation" (rescheduling policy, NSGA-II, selection rule, implementation); nine chapters.
- **Done:** outline renumbered (cross-references, review items), `seipl27/CLAUDE.md` thesis structure updated;
  the outline file is now `Thesis Outline - Critique and Proposal.md` (renamed and committed by the user).
- **Found (user):** the finding in (11) was wrong. "The planner does not form batches" meant the creation of
  carriers (formerly called batches), which nesting does; it still holds. Oven p-batches are a separate, narrow
  case. Outline point 5 rewritten accordingly.
- **Open:** P2 (merge chapter 3 into 1.2), P3 (research method, e.g. DSR); objective set now needed before
  section 4.2 is final; Better BibTeX auto-export to `seipl27/Bib/stud77.bib`.


## 2026-11-05 (11) — [thesis] Outline update — uncommitted

- **Decided (user):** update the outline file with the review fixes; the in-depth structure stays a living document,
  only some points are settled now.
- **Done:** `seipl27/Thesis Outline — Critique and Proposal.md` restructured: status tags (decided / applied /
  proposed / open); section-level fixes applied (SRS before model, "what is validated" first in chapter 5, simulator
  design in 4.4 and configuration in 5.3, GA choice justified in 4.3, problem features in 1.1); stale references
  fixed (policy in 4.3, no Foundations chapter); terminology (carriers, loads, runs, workers); references split into
  those used in `math/` and those cited from memory.
- **Found:** [corrected in (12)] the outline's point "the planner does not form batches" is outdated: oven runs are a planner decision
  since 2026-11-03 ([03](03_carriers.md)), so batch-formation literature is relevant for the oven step.
  `seipl27/Bib/stud77.bib` holds only the 4 template entries; the Better BibTeX export does not reach it yet.
- **Open:** P1 separate model chapter, P2 merge chapter 3 into 1.2, P3 rename "Methodology" / add DSR; Pareto front
  vs. scalarized GA; objective set of the GA; GA not started; clearance of the Fidentis application example.

## 2026-11-05 (10) — Workers, phase 2 task 2: calendar in the DES — uncommitted

- **Decided (user):** start Task 2. Mine: the DES invents no break for days without a planned one (the planning
  tool plans breaks); overtime and overruns are read off the realized schedule (no extra log records);
  `Assignment.share_lengths` for realized share lengths.
- **Done:** `sim/des.py`: shift window with WAKE wake-ups (`_in_shift`), breaks taken or postponed
  (`_take_breaks`, `_free_now`), `realized_breaks()`, `SimResult.breaks` realized; `Assignment.share_lengths`, used
  by the checker's worker intervals, wrong count reported as C11; `tests/test_des_calendar.py` (17 tests),
  2 new checker tests; full suite 1000 passed, ruff clean. [13](13_des.md) §3, [04](04_workers.md) §5.
- **Found:** (1) my first hand values were 20 minutes off (k1's packaging is ready at 150, not 170), corrected in
  the test, not in the code; (2) a disturbed seed showed that the checker used *planned* share lengths for a
  realized schedule and reported a break overlap that did not happen (A's prefix was shorter) → realized share
  lengths now travel with the realized schedule. Without that, the "one checker for every plan, incl. realized
  schedules" rule (`CLAUDE.md`) would not hold for workers.
- **Open:** Task 3 (swap rule), Task 4 (snapshot, metrics); commit.

## 2026-11-05 (9) — Workers, phase 2 task 1: shares in the DES — uncommitted

- **Decided (user):** plan approved with both defaults (rule 2: attended shares scale with the operation's factor;
  rule 4: no share started that is expected to run past 19:30). Mine: share events carry `op * 4 + share`
  (an operation has at most 3 shares) to keep the event tuple; the first operation of a batch carries its shares,
  also after the start (`followers`).
- **Done:** `sim/des.py`: events SHARE_END and SUFFIX_DUE (priorities after COMPLETE), worker state (planned order,
  next, busy), start condition with workers, soft suffix with OVERSTAY log record, machine-less operations
  (`NO_MACHINE`), realized durations (rule 2), `breaks` parameter and `SimResult.breaks`; DES guard removed (test
  case dropped in `test_worker_compile.py`); `tests/test_des_workers.py` (12 tests); full suite 981 passed, ruff
  clean. [13](13_des.md) §3, [22](22_scenarios.md) §3, [04](04_workers.md) §5.
- **Found:** the hand-computed overstay example (polishing 6 instead of 4 → removal 2 minutes late, mill runs
  shifted to 11–17 and 17–23) matched on the first run.
- **Open:** Task 2 (calendar in the DES); `Simulation.snapshot` still assumes a machine per operation (Task 4,
  only reached through the guarded planning tool); commit.

## 2026-11-05 (8) — Workers, phase 2: DES plan — no code change

- **Decided (user):** start phase 2 (DES).
- **Done:** plan `docs/superpowers/plans/2026-11-05-workers-phase2-des.md` (4 tasks: shares and machine-less
  operations; calendar; swap rule; snapshot and metrics) after reading `sim/des.py`, `sim/snapshot.py`,
  `sim/scenario.py`.
- **Open (to the user):** rule 4 (refuse a share expected to run past 19:30, default) and rule 2 (attended shares
  scale with the operation's factor, default); plan approval.

## 2026-11-05 (7) — Workers, step 2d: checker C11–C14 — uncommitted (phase 1 complete)

- **Decided (user):** start Task 6. Mine: constraint labels C11 (assignment, qualification, machine-less
  operations without machine, same workers in a batch), C12 (overlap per worker), C13 (shift window), C14
  (breaks); a break is required only on days on which the worker has a share; overtime and the common break stay
  costs, not constraints; C13/C14 only with a calendar.
- **Done:** `check_schedule(..., breaks=())`, `worker_shares_wrong`, `worker_overlaps`, `outside_shift`,
  `break_violations`, `_worker_intervals` (a batch counts once); mini instance `data/instances/toy-workers.json`
  with a hand plan; `tests/test_workers_checker.py` (20 tests: feasible hand plan, one violation per single
  change for C1, C2, C11, C12, C13, C14, break rules, touching break, worker free during rest, oven batch, no
  calendar); full suite 971 passed, ruff clean. [04](04_workers.md) §3 (C1', C11–C14 in LaTeX), §5;
  [01](01_basic-fjsp.md) C1 note; README.
- **Found (by the tests):** machine-less operations were swept as machine `None` and reported as C5; an unknown
  worker also produced a "no break" C14. Both fixed at the source (sweep skips machine-less operations; unknown
  workers are only reported under C11).
- **Open:** phase 1 done (calendar, day tardiness, format, compilation, schedule format, checker); next: plan for
  phase 2 (DES with shifts, breaks, overtime, swap rule, oven overstay); commit.

## 2026-11-05 (6) — Workers, step 2c: schedule format — uncommitted

- **Decided (user):** start Task 5. Mine: `Assignment.machine` stays required but may be `None` (explicit for
  machine-less operations, no silent omission); breaks belong to the schedule because the planner decides them.
- **Done:** `Assignment.machine: str | None`, `Assignment.workers`, `Break`, `Schedule.breaks`
  (`model/schedule.py`); `tests/test_worker_schedule.py` (5 tests: machine-less assignment, machine still
  required, JSON roundtrip with breaks, negative break start, an old CP-SAT plan without workers still feasible);
  full suite 951 passed, ruff clean. [04](04_workers.md) §5, change log.
- **Found:** no stored JSON schema for `Schedule` (only for `Instance`), so no schema file to bump.
- **Open:** Task 6 (checker C11–C14 with the mini instance `toy-workers.json`); commit.

## 2026-11-05 (5) — Workers, step 2b: compilation and guards — uncommitted

- **Decided (user):** start Task 4; if the operation model (machine and/or worker, prefix, suffix, unattended)
  proves too complex for CP-SAT or the GA, downgrade to (a) prefix and unattended only, or (b) fully attended
  operations (machine + worker, worker only, machine only) — recorded in [04](04_workers.md) §6, to be decided by
  solve times after phase 4. Mine: shares attached in `operation_graph` (it already knows run roles), compiled
  shares independent of the duration; guards at the four public entry points instead of deep inside.
- **Done:** `Node.shares`, `Node.duration`; `compiled.Share`, `share_interval`, `reject_workers`;
  `CompiledInstance.worker_ids`, `fixed_duration`, `shares`; `static_horizon` with fixed durations; guards in
  `Simulation`, `dispatch`, `solve`, `repair`; `tests/test_worker_compile.py` (13 tests); full suite 946 passed;
  ruff clean (3 findings in my new lines of Tasks 1 and 3 fixed). [04](04_workers.md) §5, §6, change log.
- **Found:** an empty file `c]$` appeared in the project root (11:39, not created by this pass's commands as far
  as I can tell); left untouched.
- **Open:** Task 5 (schedule format with workers and breaks), Task 6 (checker); commit.

## 2026-11-05 (4) — Workers, step 2a: worker shares in the format — uncommitted

- **Decided (user):** start Task 3. Mine: shares of carrier operations only on the carrier step (one place per
  step), machine-less carrier operations not supported; share length checked against the shortest machine option
  (shortcut, run estimates left to the checker); an extra rule "attended setup/removal needs workers".
- **Done:** `WorkerShare`, `Instance.workers`, `Operation.duration`, `Operation.worker`, `CarrierStep.worker`,
  `setup_attended`, `removal_attended` with validation; `operation_graph` and `lead_time_bound` handle
  machine-less operations; schema 0.6 regenerated in place (unpublished); `tests/test_worker_format.py`
  (22 tests: 15 negative instance rules, 4 invalid shares, positives); the carrier test's message updated to
  "options or duration missing"; full suite 932 passed before the last negative test, affected files 100 passed
  after it. [04](04_workers.md) §2 (kinds table), §5; [notation](notation.md) $O^{\emptyset}$, $W$,
  $\mathcal{A}_o$, $\eta$, $W_\eta$, $p_o$, $a^{\mathrm{pre}}_o$, $a^{\mathrm{suf}}_o$.
- **Found:** the plan's symbols $r_o$ (suffix) and $\sigma$ (share) clash with releases $r_k$ and the scenario
  $\sigma$; renamed. Compiling a worker instance now yields machine-less operations with no options; consumers
  (DES, rules, CP-SAT, repair) do not handle them yet: guards come in Task 4.
- **Open:** Task 4 (compilation and guards); commit.

## 2026-11-05 (3) — Workers, step 1b: tardiness in missed shipping days — uncommitted

- **Decided (user):** start Task 2. Mine: one objective `TOTAL_TARDINESS` whose unit follows the instance (days
  with a calendar, minutes without), so all planners and `lexicographic` work unchanged; spread with a calendar
  $|\mathcal{K}^d| (\lfloor H/1440 \rfloor + 1)$; minute tardiness kept as a metric.
- **Done:** `calendar.WeekCalendar`, `CompiledInstance.calendar`; `objectives` (evaluation with `days_late`,
  CP-SAT with one reified Boolean per order and cutoff, spread); `assign_due_dates` rounds up to the next cutoff;
  `run_metrics` column `tardy_days`; `tests/test_day_tardiness.py` (13 tests); full suite 910 passed.
  [06](06_due-dates.md) (O1'), spread, CP-SAT mapping, implementation, change log; [04](04_workers.md) §4, §5.
- **Found:** `TARDY_ORDERS` needs no change ($T_k > 0 \iff C_k > d_k$ in both units). The 5 tests that passed
  before the implementation are the ones where days and minutes coincide or the old behavior is checked.
- **Open:** Task 3 (worker shares and machine-less operations in the format); commit.

## 2026-11-05 (2) — Workers, step 1a: work calendar — uncommitted

- **Decided (user):** work on `main`, no subagents; plan `docs/superpowers/plans/2026-11-05-workers-phase1-...`
  executed one task at a time with approval in between. Mine: `t = 0` Monday 08:00 as `Calendar.origin` (minute
  of the week), calendar functions duck-typed so the compiled form can reuse them.
- **Done:** `Calendar` model and `Instance.calendar` (schema 0.6, all data, generators, loaders and tests bumped,
  `schemas/instance-0.6.json`); validation (time order shift/break, break inside the shift, overtime before
  midnight, cutoff and origin ranges, working days, `time_unit == "min"`, due dates on cutoffs);
  `simulation.calendar` (`minute_of_day`, `day_index`, `day_start`, `is_working_day`, `cutoffs`, `next_cutoff`,
  `days_late`); `tests/test_calendar.py` (21 tests, hand values, one negative test per rule); full suite 897
  passed. `math/`: [04](04_workers.md) created, [notation](notation.md) section Calendar, README,
  [references](references.md) (Kasapidis et al. 2023), [06](06_due-dates.md) change log.
- **Found:** Lunardi et al. 2020 and Kasapidis et al. 2023 metadata checked in Zotero (`8Z7BQGIF`, `E58NU6WE`).
- **Open:** Task 2 of the plan (tardiness in days in objectives, CP-SAT, due-date rounding, metrics); commit.

## 2026-11-05 — Workers and shifts: design spec — no code change

- **Decided (user):** QM per plate stays (whole plate at once); terminology "order-internal precedence", no "JPC";
  individual workers with qualification sets; partial occupation as attended prefix/suffix of an operation, rest as
  unattended share without resource (revises 2026-11-04 (2) block 2, no time lag on edges); rest and oven program
  fixed under disturbances; oven removal hard in the plan, soft in execution (pausing a running task not modeled);
  swap rule in the DES (free qualified worker takes a waiting task if it fits before their next task), complete
  rescheduling may reassign, repair keeps assignments; shifts 08:00–17:30, break 60 min in [12:00, 13:00] with
  penalties for postponement and spread, overtime up to 2 h penalized; due date = shipping date, deadline 12:00,
  tardiness in missed shipping days (weekends not counted); objective tardiness + $w_O$ · overtime on one level
  ($w_O$ varied in experiments), then break, then makespan on an activity clock; placeholders for durations.
  Mine (in the spec, marked): $t = 0$ Monday 08:00, rule and repair behavior, CP-SAT mapping, metrics, order of
  implementation, builder-check calls (runs keep setup/removal operations; oven shares per run inside the fixed
  program; planned order per worker; oven overstay as level 0; legacy bench kept; due dates rounded up to cutoffs).
- **Done:** spec `docs/superpowers/specs/2026-11-05-workers-shifts-design.md`; builder check by a subagent (7
  questions, 6 settled); sources checked in Zotero: Kasapidis et al. 2023 (`E58NU6WE`, p. 2, multiple necessary
  resources, full occupation), Lunardi et al. 2020 (`8Z7BQGIF`, p. 2, unavailability from shift patterns), Wang et
  al. 2025 (`QJHCEX6V`, abstract only).
- **Found:** partial occupation (prefix/suffix) is not covered by the FMRJ sources read (all resources for the whole
  duration) → own modeling; the dental route has no shipping step (`finish` is last).
- **Decided (user, after the check):** packaging and shipping as a new worker-only last operation per order,
  finished by the courier cutoff, possibly an s-batch across orders (mine: per order first, s-batch later with
  polishing across orders); unattended print and mill runs vary; a calendar Gantt for the notebooks (design in the
  spec §8a, mine).
- **Open:** **[check with Fidentis]** oven overstay as level 0 and the oven blocked while parts wait; spec not yet
  approved; `math/04_workers.md` written during implementation.

## 2026-11-04 (4) — Sprint review; notebooks re-executed — no code change

- **Decided (user):** notebook reproducibility is not fixed now (not written about yet), kept as a todo; workers next.
- **Done:** sprint plan compared with commits, protocol and code; all five notebooks re-executed from scratch into
  copies outside the repo (repo notebooks unchanged) and outputs compared cell by cell. This ran before or while
  pass (3) edited `04_rescheduling`; the comparison does not cover its new cells.
- **Found:**
  - all notebooks run without errors (01: 39 s, 02: 134 s, 03: 65 s, 04: 171 s, 05: 402 s);
  - `04_rescheduling` mk01 table reproduces exactly (except planner time): CP-SAT ends before its time limit there;
  - CP-SAT results that stop at the time limit are not reproducible, also with `workers=1`: `05_carriers` CP-SAT
    rescheduling 1248.2 → 1255.8, `04` due-date cell small differences; `02`/`03` differ as documented (8 workers) —
    [12](12_cp-sat.md) §5; the time limit is wall-clock, so the stopping point depends on machine load;
  - stale output: `04` cell 4 showed a REPLAN record without `triggers` (added 2026-10-30), a result of rerunning
    only changed cells;
  - M2.3 exists only for mk01 with 10 seeds (not 30); no "always" policy; the periodic policy is in no notebook;
  - "JPC" is not defined in `math/` and not found in the Zotero library (only Li et al. 2017, `R9F79A5C`, where JPC
    means job production cost); the feature itself is the DAG per order, "non-linear routes", $\beta = bom$
    (Dauzère-Pérès et al. 2024, `ZSNHKWD6`, p. 13), already in [01](01_basic-fjsp.md). "Precedence constraints between
    jobs" means something else in the literature (`ZSNHKWD6`, p. 9) and contradicts the rule that predecessors stay
    within an order;
  - protocol entries 2026-11-02 (2) to 2026-11-03 (10) say "uncommitted" but are in commit `cd7ca2b`.
- **Open (todo):** reproducible CP-SAT under a time limit (candidate: a deterministic time limit instead of
  wall-clock time **[uncertain: OR-Tools parameter not checked]**); full re-run of all notebooks before any result is
  used in the thesis; M2.3 with 30 seeds and more instances; rename or drop "JPC" (`CLAUDE.md`, planned file `02`).

## 2026-11-04 (3) — Mean start-shift trigger; tardiness-trigger examples — uncommitted

- **Decided (user):** mean start deviation as the aggregate for the start-shift trigger (the sum was rejected: with
  the end of the plan only pushed by 3 minutes it adds nothing over the end metrics, and it would need a threshold
  that depends on the number of remaining operations); the max stays for an ablation. Tardiness trigger needs no
  new code (exists as $\Delta f$); examples go into the notebook. Mine: both start-shift thresholds optional and
  independent, no validation added.
- **Done:** `ReschedulingPolicy.max_mean_shift`, `mean_shift` / `mean_shift_deviation` in the REPAIR record,
  trigger name `mean_shift` ([rescheduling.py](../src/simulation/control/rescheduling.py)); hand-computed test
  `test_mean_shift_trigger_next_to_the_max_shift_trigger` (toy, $\Delta S_{\mathrm{mean}}$ 4/6 and 8/6, max 1 and 2);
  [05](05_rescheduling-frozen-part.md) §3, §5, §6, change log, [notation](notation.md); notebook `04_rescheduling`:
  tardiness trigger on the toy plan and on mk01 with due dates. Full test suite: 876 passed.
- **Found:** sources for deviation triggers and start-time deviation as stability measure: Vieira et al. 2003
  (`H76SDH6L`, trigger when the difference exceeds a limit), Wu et al. 1993 (`TLCUQTJ9`, start-time deviation as an
  objective), Shiau et al. 2026 (`F5VQRD7Z`); none uses max or mean against an anchor as a trigger, so that part
  stays own design. mk01 with due dates (10 seeds, one run): $\delta_f = 0$ lowers $\sum T$ (tight 71.8 → 58.6, mixed
  31.8 → 25.6) at 27–33 instead of about 6 reschedulings; $\delta_f = 10$ is like the makespan trigger.
- **Open:** direction of the triggers (user: a change of tardiness from 1 to 0 should not trigger; candidate
  one-sided $\Delta f$, [05](05_rescheduling-frozen-part.md) §6); ablation max vs. mean vs. both on mk01 (not run);
  thesis section on the trigger, if already written, needs the mean ($\Delta S_{\mathrm{mean}}$).

## 2026-11-03 (11) — [thesis] Thesis repo and Claude setup — seipl27 `53dbda9`

- **Decided (user):** thesis in English, folder `seipl27`, main file `main.tex`, bibliography via Better BibTeX
  auto-export of collection MA into `Bib/stud77.bib`, own private Git repo, Claude drafts from `math/` and reviews.
  Mine: no further skills beyond the user's four; `writing-anti-ai` trimmed to an English academic style lint.
- **Done:** `seipl27/CLAUDE.md` (from the user's draft) with terminology aligned to this `CLAUDE.md` and
  [03](03_carriers.md), links to `math/`, protocol, result origins (`% src:`), figures, bib; skills `check-build`
  (BibTeX warnings parsed, `.latexmkrc` with `$pdf_mode = 1`), `draft-section` (reads `math/`, `% DRAFT(claude)`,
  `ai-log.md`, style self-check), `thesis-review`, `writing-anti-ai`; preamble English with `amsmath`, `booktabs`,
  `acronym`, `cleveref`, `notation.tex` stub; `git init` with LaTeX `.gitignore`, private remote
  `PaulSeipl/seipl27`. Thesis section in this `CLAUDE.md`.
- **Found:** the user's draft defined Load as the persistent carrier, contradicting [03](03_carriers.md); fixed in the
  thesis `CLAUDE.md`. Build clean (`check_build.py main.tex`, exit 0).
- **Also:** terminology moved into [terminology.md](terminology.md), imported by both `CLAUDE.md` files (`@`-import);
  merged version (carrier includes blanks, parts added).
- **Open:** Better BibTeX install and export (user); macros in `notation.tex`
  when chapter 4 is written; Lorem-ipsum chapter and template citations removed with the first real chapter.

## 2026-11-04 (2) — Attended time decided; sources for leveling and robustness — no code change

- **Decided (user):** attended time by three building blocks (operation with a resource set; rest time as a time lag
  on an edge; run structure only for handoff steps with a scarce worker at the end); workload balance for worker
  fatigue probably beyond the thesis; Guo et al. 2023 dropped (Chinese only).
- **Done:** user added the papers to Zotero; passages checked with `text --grep` (7 new, 5 already in the library);
  [32](32_target-data-model.md) §2–3 and [references](references.md) updated.
- **Found:** leveling is a project-scheduling concept with mostly fixed schedule length; the buffer goal belongs to
  robust pro-active scheduling, a strategy next to our predictive-reactive one (`DG38JM6L`, `DPAZ3QNT`); Zhou et al.
  2026 (`EA8QC55F`) use an event trigger between right shift and full rescheduling like ours.
- **Open:** Hartmann & Briskorn surveys, Aribi et al., Sun et al. not in the library; year of Davenport et al.

## 2026-11-04 — Target data model (diagrams): comparison and decisions — no code change

- **Decided (user):** proposing batches to nesting is deprecated; a print run uses exactly one plate set; plate sets
  to be modeled eventually; nesting gets remaining capacities instead of estimated durations (nesting estimates
  better); operations per part to be added with rework; s-batches via maxBatch on many steps; forecast later.
- **Done:** scope note [32](32_target-data-model.md) (correspondence, decisions, todos), pointer in
  [03](03_carriers.md) §6, README.
- **Found:** most of the target model maps onto the code; missing: attended/unattended split, plate sets, capacity
  interface to nesting, rework, calendars, priority, forecast. Aggregate capacity hides timing, so printers need free
  gaps. Zotero not reachable: resource leveling, slack-based robustness and workload balance sources found by web
  search only, not in the library.
- **Open:** attended time (under discussion: three building blocks proposed); add the leveling / robustness / fatigue
  sources to Zotero and check them; workload balance formulation.

## 2026-11-03 (10) — Generator with blanks; dental example — uncommitted

- **Decided (user):** step 3 before committing. Mine: blank capacity as a generator parameter with a placeholder
  (16 parts), steps per carrier with a time per size unit, machine pools for steps sharing machines.
- **Done:** `CarrierGeneratorParams`: `RouteOperation.carries`, `per_carrier`, `machine_pool`, `blank_capacity`,
  blank nesting next fit per part in due-date order — [21](21_instance-generator.md) §4a; example file with blank
  milling, separation, polishing (bench) and carrier milling on the same mills; notebook `05_carriers` re-run in full
  (data changed) with plates and blanks plotted — [03](03_carriers.md) §5; tests (nesting by hand, part times, shared
  mills, polishing waits for both blanks, solvable and replayed, 8 negatives); 875 tests pass.
- **Found:** old parameter files generate the same instances as before (same random draws); the new example is a
  different random instance. The mills are a second bottleneck; CP-SAT does not beat the best rule within 60 s on
  293 operations.
- **Open:** Fidentis durations and blank capacity; polishing across orders; who composes the blank; the remaining
  factory route; a rule that waits to fill oven runs; commit.

## 2026-11-03 (9) — Carrier kinds: blanks (G1, G2) — uncommitted

- **Decided (user):** start step 2. Design (mine): the kind of a carrier is the type of its parts; carrier
  operations name the part type they carry (`carries`), optional with a single kind, so existing instances stay
  valid.
- **Done:** `Operation.carries`, one carrier chain per kind, synchronization across kinds in `operation_graph`
  (schema 0.5, still uncommitted, regenerated) — [03](03_carriers.md) §1, §3, §5, [notation](notation.md);
  `tests/test_carrier_kinds.py` (hand optimum 13, all rules, zero-disturbance, C3, 7 negatives); 865 tests pass.
- **Found:** checker, DES, rules and CP-SAT needed no change: the kinds only change the compiled edges.
- **Open:** generator and dental example with blanks, carrier milling, separation and polishing (step 3; needs the
  blank capacity); polishing across orders; the remaining factory route.

## 2026-11-03 (8) — Runs per carrier (G3, G4) — uncommitted

- **Decided (user):** explicit run mode per carrier step instead of an implicit rule; polishing is often across
  orders (recorded, not modeled).
- **Done:** `CarrierStep.runs` ("none" / "given" / "per_carrier"), schema 0.5 (data, generators, tests bumped;
  `schemas/instance-0.5.json`); validation of setup, removal, estimator and given runs against the run mode;
  `operation_graph` derives one run per carrier — [03](03_carriers.md) §3, §5, [notation](notation.md);
  `tests/test_carrier_runs.py` (hand optimum 12, all rules, zero-disturbance, C9, 6 negatives); 845 tests pass.
- **Found:** setup and removal on a step without given runs were silently dropped before; checker, DES, rules and
  CP-SAT needed no change (they work on machine groups).
- **Open:** G1/G2 (blanks as a second carrier kind), blank capacity, polishing across orders, generator and
  notebook (step 3).

## 2026-11-03 (7) — Mill as a shared machine: facts and gaps — no code change

- **Decided (user):** derive what the model misses from the factory route.
- **Done:** facts on the mill recorded and mapped against the model — [03](03_carriers.md) §6 (G1–G4).
- **Found:** milling is an s-batch, so the batch-step gap stays latent; a blank is a second carrier kind shared by
  orders (G1, G2); setup and removal of a carrier step without given runs are silently ignored (G3).
- **Corrected (user):** QM waits for the primary parts, not the blank (separated before QM, then independent); the
  carrier mill needs no nesting, its load is the carrier. Answers: separation is a worker step; one blank per mill
  run; a worker composes the blank (who should, open).
- **Decided (user):** separation per blank; polishing of primary parts before QM (worker, s-batch); bench stand-in
  for worker steps until 04; blank composition given, planner composition open; route completed gradually, model
  kept general.
- **Open:** blank capacity; polishing within or across orders; implementation steps (proposed, not approved).

## 2026-11-03 (6) — Checker review for carriers and batches — uncommitted

- **Decided (user):** fix the batch-step gap later.
- **Done:** review of the checker (C1–C5 on the compiled graph, C8, C9, C10) with probes on the dispatched plan.
- **Found:** two different batch steps on one machine with identical times are accepted as one run (checker, greedy
  rule and CP-SAT alike) — [03](03_carriers.md) §6, todo.
- **Open:** that todo; capacity of a carrier in telescopes is not checked (composition comes from nesting).

## 2026-11-03 (5) — Oven batches, step 4: rescheduling, generator, notebook — uncommitted

- **Decided (user):** start step 4.
- **Done:** rescheduling tests with batches (rule and CP-SAT planners); generator parameter `batch_capacity` and
  example file with oven capacity 3 ([21](21_instance-generator.md)); `plot_gantt` draws one bar per batch;
  notebook `05_carriers` re-run with oven runs and the loads of every oven run listed — [03](03_carriers.md); 826 tests
  pass.
- **Found:** dental example: makespan 1850 → 978 with oven runs (6 instead of 16); the oven stays the bottleneck;
  CP-SAT groups carriers across print runs, the greedy rule does not; CP-SAT rescheduling (tardiness first) lowers
  total tardiness under disturbances from 274 to 171.
- **Open:** a dispatching rule that waits to fill oven runs; Fidentis durations; print file generation; priority
  classes.

## 2026-11-03 (4) — Oven batches, step 3: CP-SAT — uncommitted

- **Decided (user):** start step 3.
- **Done:** CP-SAT batch slots per family (presence, start, machine, assignment, capacity, symmetry breaking), slot
  intervals instead of the operations' intervals; frozen batch members take a slot with their constant start —
  [03](03_carriers.md) §5, [12](12_cp-sat.md); tests: optimum 36 without and 18 with batching (by hand and proven),
  zero-disturbance of the batched plan, batching optional on the mini instance (20), snapshot with a running batch;
  815 tests pass.
- **Found:** CP-SAT batches carriers that reach the oven at different times only if waiting pays off; the greedy rule
  never waits.
- **Open:** step 4 (rescheduling tests with batches, generator parameter, notebook 05 with oven runs).

## 2026-11-03 (3) — Oven batches, step 2: DES, dispatching, repair — uncommitted

- **Decided (user):** start step 2 (rule: greedy, no waiting; oven duration fixed).
- **Done:** DES joint start of a batch with fixed duration ([13](13_des.md)); greedy batching in dispatching
  ([11](11_dispatching-rules.md)); repair moves a batch as one ([05](05_rescheduling-frozen-part.md)); tests
  `tests/test_batches.py` (hand example, all rules, late worker, fixed duration, repair, 5 seeds); 810 tests pass.
- **Found:** greedy batching only batches carriers that are ready together (e.g. from one print run); carriers of
  different print runs reach the oven at different times and run alone unless a rule waits. CP-SAT from a snapshot
  with a running batch is infeasible until step 3 (fallback keeps the plan).
- **Open:** step 3 (CP-SAT batch slots, also from snapshots), step 4 (rescheduling, generator, notebook).

## 2026-11-03 (2) — Oven batches, step 1: format and checker — uncommitted

- **Decided (user):** an oven run holds up to 3 carriers in parallel (p-batch); program duration fixed (no deviation);
  loading inside the program time; dispatching starts with the ready carriers (greedy); any carriers compatible.
- **Done:** `CarrierStep.batch_capacity`, `CompiledInstance.batch_capacity`, checker C10 (same machine and times,
  at most $c_s$; otherwise C5) — [03](03_carriers.md); tests `tests/test_batches.py`; sources Potts & Kovalyov (2000) and
  Fowler & Mönch (2022) checked in Zotero.
- **Open:** step 2 (DES joint start, greedy batching rule, repair keeps batches), step 3 (CP-SAT batch slots),
  step 4 (rescheduling, generator, notebook).

## 2026-11-03 — Dental carrier example in a notebook — uncommitted

- **Decided (user):** show the dental carrier example in a notebook and visualize carriers and loads.
- **Done:** `plot_carriers` (carriers grouped by run, parts as segments sized e.g. by telescopes, capacity line) and
  shared colors for carrier and run operations in `plot_gantt` (`simulation.viz`, test); notebook
  `notebooks/05_carriers.ipynb`: nesting figure, print times per run, plans (rule, CP-SAT makespan, CP-SAT
  tardiness first), Gantt chart, execution under disturbances (no tool, repair, CP-SAT rescheduling).
- **Found:** the single oven is the bottleneck while every carrier has its own oven operation (16 × 90 min); due dates
  from the lead-time bound were all missed, so the notebook calibrates them with the rule plan
  ([06](06_due-dates.md)). Tardiness first costs 3 minutes of makespan (1850 vs. 1847) and avoids 11 late orders;
  CP-SAT rescheduling lowers total tardiness from 455 (repair) to 298.
- **Open:** oven batching (removes the bottleneck); Fidentis durations.

## 2026-11-02 (7) — Generator with carriers — uncommitted

- **Decided (user):** one secondary part per order with $N$ telescopes, one per primary part (median 4); carrier
  capacity 12 telescopes; up to 4 carriers per print run; priority classes not handled now, nesting by due dates;
  the research stays general (dental case as parameters).
- **Done:** `simulation.carrier_generator` with general parameters (carried / counted part types, size range,
  capacity, carriers per run, route template, machines and durations per step, estimator, due dates) and nesting
  emulation (due-date order, next fit, consecutive carriers per run) — [21](21_instance-generator.md) §4a; example
  `data/generator/dental-carriers-example.json` (placeholder durations); 22 tests; 777 tests pass.
- **Found:** next fit in due-date order leaves some carriers underfilled (e.g. 40 orders → 16 carriers); real nesting
  may fill better.
- **Open:** Fidentis durations for the example; priority classes; freezing at print file generation; oven batching.

## 2026-11-02 (6) — Carriers, step 5: rescheduling and due dates — uncommitted

- **Decided (user):** start step 5.
- **Done:** dispatching from a snapshot continues a partly started run on its machine; rescheduling with the rule
  planner and CP-SAT on the carrier instance (thresholds and safety net) keeps all constraints; due dates for carrier
  instances (lead-time bound with carrier steps, reference plans with carrier and run entries) — [03](03_carriers.md) §5,
  [06](06_due-dates.md), [11](11_dispatching-rules.md); 755 tests pass.
- **Found:** CP-SAT handled partly started runs already through the span interval (step 3); only dispatching needed a change.
- **Open (questions to the user):** generator with carriers (parts per order, nesting emulation, priority classes);
  how print file generation freezes a run; oven batching as the next carrier step.

## 2026-11-02 (5) — Carriers, step 4: run-duration estimator — uncommitted

- **Decided (user):** start step 4.
- **Done:** run duration from nesting (`Run.duration`), else `estimate_run_duration` ($p^0 + \lambda \sum p_\pi$,
  clamped to $[\max p_\pi, \sum p_\pi]$), else the constant per machine; set once in the compilation, so every
  consumer sees the same value — [03](03_carriers.md) §3, §5; format fields `Part.times`, `CarrierStep.estimator`,
  `Run.duration` (schema 0.4 regenerated in place, it was not committed); tests by hand; 745 tests pass.
- **Found:** with the estimator the duration no longer depends on the printer (identical printers assumed).
- **Open:** form and parameters of the estimator with Fidentis data; machine-dependent run durations; step 5.

## 2026-11-02 (4) — Carriers, step 3: CP-SAT — uncommitted

- **Decided (user):** start step 3.
- **Done:** CP-SAT with C8 (equal machine choices within a run) and C9 (one span interval per run and machine
  instead of the single intervals) — [12](12_cp-sat.md), [03](03_carriers.md) §5; tests: optimum 20 on the mini instance
  (lower bound by hand), zero-disturbance of the CP-SAT plan, blocking while a removal waits (from a snapshot, one
  printer), partly started run continued on its machine; 735 tests pass.
- **Found:** a mutation run without the span lets the solver put the next setup into the gap before a waiting
  removal (C9 violated), so the test checks the real case. With all steps 1–3 the Definition of Done for carriers is
  met except the estimator (step 4) and rescheduling / generator (step 5).
- **Open:** estimator (step 4); dispatching from a partly started run, generator with carriers, due dates for
  carrier instances (step 5); oven batching.

## 2026-11-02 (3) — Carriers, step 2: DES and dispatching — uncommitted

- **Decided (user):** start step 2.
- **Done:**
  - order completion over all operations serving an order (`objectives._order_ends`, `run_metrics`), so carrier and
    run owners are not counted as orders — [03](03_carriers.md) §5;
  - scenarios over all compiled operations (same draws for instances without carriers) — [22](22_scenarios.md);
  - dispatching: a run as one unit, placed back to back on one machine — [11](11_dispatching-rules.md);
  - DES unchanged: C9 holds through the planned order per machine — [13](13_des.md);
  - tests: SPT + ECT reproduces the hand plan; all 15 rule combinations feasible and zero-disturbance; late removal
    blocks the printer; disturbed execution with repair keeps C8/C9; 731 tests pass.
- **Found:** ECT sees only the setup of a run and picks the busy printer (makespan 23 vs. 20 with least load).
- **Open:** step 3 (CP-SAT with C8/C9 and the zero-disturbance check against the CP-SAT value), estimator (step 4),
  partly started runs in rescheduling (step 5), oven duration under disturbances.

## 2026-11-02 (2) — Carriers, step 1: format, compilation, checker — uncommitted

- **Decided (user):** naming: **carrier** for the build plate with its bound parts, **load** keeps the meaning of
  `CLAUDE.md` (what one machine run processes), **run** for the machine run; start step 1.
- **Done:**
  - instance format 0.4: parts with types, operation scopes and roles, `carrier_steps`, `carriers`, `runs`;
    validation with one negative test per rule (20) — [03](03_carriers.md) §5;
  - derivation rule (`operation_graph`) and compilation: one operation per carrier and run instead of per order;
    `op_order` → `op_orders`, new `machine_groups`; objectives, dispatching, visualization adapted;
  - checker C8 (one machine per run) and C9 (machine blocked from setup start to removal end);
  - mini instance `data/instances/toy-carriers.json` with a hand-computed plan (makespan 23); 707 tests pass.
- **Found:** the compiled graph is acyclic by construction unless a run groups a step at different chain positions;
  the cycle check stays in the validation (test with such runs).
- **Open:** step 2 (DES and a dispatching rule with C8 / C9), step 3 (CP-SAT), step 4 (estimator), step 5
  (rescheduling, generator), oven batching; print file generation; primary parts at several QMs; Zotero sources.

## 2026-11-02 — Load model: decisions — uncommitted

- **Decided (user):** load spec ("persistent batch dependencies") with answers: MES data model (orders with typed
  parts and one route; scopes order / part type / load; loads list member parts; print runs list plates; all
  synchronization derived by one compiler rule); **one QM per plate**; print runs given by nesting, oven runs a planner
  decision in a later step; estimator for the whole print run; frozen after print file generation; setup and removal
  as own operations with default times; loads before workers; walking time not included in durations.
- **Done:** decisions recorded in [03](03_carriers.md) §0; first format sketch with explicit cross-references discarded.
- **Open:** primary parts used by several plate QMs; print file generation in the model; owner of load operations in
  the schedule format; Zotero was not reachable, sources unverified.

## 2026-10-30 (7) — LLMs in scheduling: scope decision — uncommitted

- **Decided (user):** option A, no LLM component in the thesis for now; B (LLM as offline generator of rules or GA
  operators) and possibly C (bounded online advisor) may be tried later.
- **Discussed:** the user's view of the field (strong on hybrid prototypes; gaps in domain breadth, feasibility
  under real constraints, end-to-end decision support; weak on generalizable, trustworthy, production-ready decision
  models). Supported by the review in Shiau et al. (2026); the user's further papers are not in the library yet.
  Own answer: feasibility is mainly an architecture question (verifier has the last word); the open question is the
  measured added value over a strong non-LLM baseline; production readiness cannot be shown in a thesis, a closed-loop
  evaluation in simulation can.
- **Done:** [31](31_llm-in-scheduling.md) with the assessment, the evidence table, the paper's limits, options A/B/C.
- **Open:** add the user's further LLM papers to Zotero before citing them.

## 2026-10-30 (6) — Safety net, trigger on the objective, LLM paper — uncommitted

- **Decided (user):** do todos 1 (periodic safety net) and 2 (trigger on the planner's objective); then review the
  paper of Shiau et al. (2026) on bounded LLM judgment, which challenges the view that LLMs are of little use for
  scheduling.
- **Done:**
  - `ReschedulingPolicy(objective, max_objective_change, period)`: trigger on $|\Delta f| > \delta_f$ and a periodic
    complete rescheduling at the latest $\tau$ minutes after the last one (hybrid policy); anchor with time
    (`Anchor(plan, t)`); REPLAN records list their triggers — [05](05_rescheduling-frozen-part.md) §3;
  - DES event WAKE (`wake_at`) so that the planning tool gets a time point without a factory event — [13](13_des.md) §3;
  - tests: periodic at 4 and 8 without disturbance; period restarts after a triggered rescheduling (4, 6, 10);
    tardiness trigger fires at $t = 9$ where the makespan trigger fires at 11; invalid policies rejected.
  - Paper read in full (`F5VQRD7Z`); frozen horizon, anti-thrashing and stability measures recorded —
    [05](05_rescheduling-frozen-part.md) §6, [23](23_metrics.md) §6, [references](references.md).
- **Found (paper):** the LLM never schedules; it audits a deterministic rule over already verified candidates, falls
  back to the rule on any failure, and a human decides. The validation used a deterministic **stub** instead of a real
  LLM (p. 21), so it shows fail-safe integration, not judgment quality; the gated policy is not compared with simpler
  policies (p. 24, protocol proposed only). The non-LLM part (ignore / repair / frozen-horizon rescheduling, stability
  score, recovery threshold, anti-thrashing) is close to our planning tool.
- **Open:** choice of $\tau$; anti-thrashing as minimum interval; Kendall sequence similarity as metric; frozen
  horizon (machine and start kept, affected operations released).

## 2026-10-30 (5) — Protocol

- **Decided (user):** a working protocol inside `math/` instead of a change log in the repository; maintained after
  every pass (rule in `CLAUDE.md`).
- **Done:** this file; `CHANGELOG.md` removed again.

## 2026-10-30 (4) — Due dates, tardiness, lexicographic objective, calibration — commit `28ac70f`

- **Decided (user):**
  - due dates per order, soft, no weights or priorities yet (express orders later);
  - DES event `DUE` renamed to `PLANNED_START` (no confusion with due dates);
  - notebook split by topic; from now on only changed cells (and cells affected by library changes) are rerun;
  - $\theta = 0.5$ is not meaningful (an order that cannot be on time even alone) → calibrate due dates;
  - lexicographic objective instead of "hard deadlines first, soft as fallback";
  - **todo:** rescheduling trigger on the planner's objective (not only the makespan).
- **Done:**
  - instance schema 0.3 with `Order.due_date`, validation, generation from the longest path $\Lambda_k$ (Li et al.
    2026, own adaptation for parallel branches), generator parameter — [06](06_due-dates.md), [21](21_instance-generator.md);
  - objectives total tardiness and number of tardy orders (exact CP-SAT reification), EDD rule, brute-force oracle —
    [06](06_due-dates.md) §4, [11](11_dispatching-rules.md), [12](12_cp-sat.md);
  - `lexicographic(...)`: exact weighted sum, weights from the spreads of the lower levels, valid also for snapshot
    models (proof in [06](06_due-dates.md) §4);
  - calibration: due dates relative to the flow times of a reference plan, $\theta_k \ge 1$ — [06](06_due-dates.md) §1;
  - due-date metrics (total tardiness, tardy orders, $L_{\max}$) — [23](23_metrics.md);
  - notebooks `01`–`04`; `04_rescheduling` section "Due dates".
- **Found:**
  - CP-SAT optimizes one objective; calling `minimize` again replaces it (OR-Tools 9.15). Tardiness alone has many
    optima with $\sum T = 0$ and stops at makespan 52 on mk01; tardiness then makespan gives 0 / 40.
  - With $\Lambda_k$-based due dates and Li et al.'s set, 9–10 of 10 mk01 orders are late under disturbances.
  - Calibrated ($\theta \in \{1, 1.2, 1.5\}$): rescheduling with tardiness first lowers $\sum T$ from 74 (repair only)
    to 33, at a longer makespan (60 vs. 52); still 6–7 orders late → slack has to match the disturbance level.
  - Wu et al. (1993, `TLCUQTJ9`): their "sequence deviation" is a start-time deviation against the right-shift
    schedule, not a count of swaps — [23](23_metrics.md) §6.
- **Open:** trigger on the planner's objective (todo); slack vs. disturbance level; generator only with $\Lambda_k$;
  performance of large lexicographic weights.

## 2026-10-30 (3) — Metrics, OVERDUE, frozen-horizon literature — commit `8c931b3`

- **Decided (user):** OVERDUE event first, then metrics; frozen horizon later; periodic safety net stays a todo;
  dynamic threshold noted for later.
- **Done:**
  - OVERDUE event at the expected end of a running operation, then every minute — [13](13_des.md) §3;
  - metrics per run (makespan, mean flow time, $D_S$, $D_M$, repairs, reschedulings, planner time), CSV output —
    [23](23_metrics.md);
  - notebook: mk01 table with metrics, reproducible CP-SAT start plan (1 worker).
- **Found:**
  - before OVERDUE, an overrun was only seen at the next unrelated event (toy: nothing between $t = 10$ and 14);
  - CP-SAT rescheduling lowers the makespan but raises the mean flow time; rule planner has the lowest flow time;
  - the budget $\kappa$ limits changes per rescheduling, not per run;
  - `solve` with 8 workers is not reproducible (start plan changed between runs).
  - Frozen horizon: no source in Zotero (only Pinedo on freezing single jobs with tolerances); web: Sridharan et al.
    (1987), Blackburn et al. (1986) on MPS freezing, not in the library **[uncertain]** — [05](05_rescheduling-frozen-part.md) §6.
- **Open:** sequence deviation; tardiness (needed due dates → next pass).

## 2026-10-30 (2) — Start offsets (B), trigger anchor — commit `8c931b3`

- **Decided (user):**
  - start offsets count from **actual readiness** (option B), with and without repair;
  - trigger against an **anchor** (option a); periodic safety net (b) as todo; dynamic threshold (c) later.
- **Done:** late offset delays the start after the operation is due and ready, counted once —
  [13](13_des.md) §3, [22](22_scenarios.md); anchor = plan of the last complete rescheduling (also after a
  rejection) — [05](05_rescheduling-frozen-part.md) §3; notebook rescheduling section.
- **Found:**
  - with the old offset rule, repair added a late worker on top of predecessor delays (mk01: 65 vs. 45 without repair);
  - repair alone gains almost nothing once start offsets exist (late workers keep the plan behind);
  - drift: with $\delta_C = 2$ the trigger measured against the last sent plan almost never fired (0.1 per run);
    with the anchor 6 reschedulings, makespan 51.7 instead of 58.7.

## 2026-10-30 (1) — CP-SAT rescheduling — commit `8c931b3`

- **Done:** CP-SAT from a snapshot (frozen operations as fixed intervals, C6 as lower bound, change budget as
  constraint, `cpsat_planner`) — [12](12_cp-sat.md) §7.
- **Found:** rule-based rescheduling can make a good plan worse (toy 14 vs. 13), CP-SAT does not (13); budget trades
  stability for makespan (toy: $\kappa = 0/1/2$ → 16/15/14).

## 2026-10-29/30 — Repair and rescheduling design — commits `17d05a8`, `77ac242`

- **Decided (user):**
  - the DES is only the factory; repair and complete rescheduling belong to the planning tool;
  - terminology: repair = left/right shift (schedule repair), complete rescheduling = regeneration (Vieira et al. 2003);
  - no improvement condition for accepting a new plan (makespan is not the only objective);
  - start deviation: no deviation with probability $q$, else uniform in $[-a, b]$; durations stay log-normal;
  - no overtaking on machines; left shift only for tight operations, gaps are kept;
  - stability first as acceptance by change budget, later as objective;
  - reference plan = the plan last sent to the MES;
  - feasibility checker split into named functions.
- **Done:** checker with C6/C7; DES as `Simulation`; shift repair; thresholds and budget; dispatching from a
  snapshot — [05](05_rescheduling-frozen-part.md), [01](01_basic-fjsp.md), [11](11_dispatching-rules.md) §5,
  [13](13_des.md), [22](22_scenarios.md).
- **Open:** drift (noted), stability as objective, frozen horizon, QM rework loops, workers and loads as blockers.

## 2026-10-23 — Snapshots — commit `d7ca0e5`

- **Done:** pausable DES, snapshot with frozen part and expected ends, leakage test — [13](13_des.md).

## 2026-10-22 — Scenarios and generator — commit `2b20b69`

- **Done:** log-normal processing-time factors (mean 1) — [22](22_scenarios.md); DES v2 under disturbances —
  [13](13_des.md); instance generator with routing modes and templates — [21](21_instance-generator.md).

## 2026-10-21 — CP-SAT and DES v1 — commits `6300e52`, `bf25ab4`

- **Done:** CP-SAT model of C1–C5 with objective interface, warm start, brute-force check — [12](12_cp-sat.md);
  DES v1 replay and zero-disturbance tests — [13](13_des.md).

## 2026-10-19/20 — Feasibility checker, dispatching rules — commits `e8617db`, `75065e4`

- **Done:** independent checker for C1–C5 — [01](01_basic-fjsp.md) §5; rules SPT, FIFO, MWKR, LRP with least load,
  ECT or joint mode, hand-computed examples — [11](11_dispatching-rules.md); loads draft — [03](03_carriers.md);
  visualization and first notebook.
- **Found:** problem classified as FJSP with arbitrary precedence graphs (Kasapidis et al. 2021) plus release times;
  complexity via Garey et al. (1976) — [01](01_basic-fjsp.md).

## 2026-10-18 — Data model and loaders — commit `1217f7e`

- **Done:** Pydantic models, `CompiledInstance`, JSON and Brandimarte loaders, schema 0.2 — [01](01_basic-fjsp.md),
  [notation](notation.md).

## 2026-10-01 — Project start — commit `2eb3e4e`

- **Done:** README, diagrams, project setup.

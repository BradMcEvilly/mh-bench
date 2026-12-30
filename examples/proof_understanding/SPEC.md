# What does a verified proof teach its reader?

**MH-Bench study specification · 1.1 · 30 December 2026**

**Public demonstration only.** Read the [audit](AUDIT.md) before planning private calibration, feasibility and confirmation. No participants, outcome data, trial registration or empirical effect estimates. The accompanying kit contains the source, prompts, keys, allocation generator, analysis helpers and software checks.

## 1. Decision and scope

When the proof is already correct, does identifying a reusable mathematical idea help a human solve a different problem beyond what a faithful, equally long translation achieves?

The key contrast is **A minus R on unseen transfer problems**. For a given problem and proof style, every arm sees the identical Lean declaration. Vary the accompanying text, then remove the materials. Require a valid argument on a related task that changes a substantive condition. A positive effect would show that a correct proof can convey different amounts of usable knowledge under different presentations.

| December 29 source, US Eastern time | What the reply contributes | Operational decision |
|---|---|---|
| [RecognitionSweet8294, r/logic](https://www.reddit.com/r/logic/comments/1ywvjh4/comment/19uvnpzbuvurm/) | The chosen calculus supplies the justification required of a formal proof. | Treat formal validity as settled for admitted stimuli. Test the additional, empirical conjecture that presentation has negligible effects. The logical claim itself is outside the experiment. |
| [anhadsa, r/logic](https://www.reddit.com/r/logic/comments/1ywvjh4/comment/19uvosersmtmp/) | Following inference rules and grasping the intermediate ideas can come apart, especially in long proofs. | Separate reconstruction from transfer and counterexamples. Vary visible intermediate steps. Short proofs cannot resolve the scaling claim about enormous proofs. |
| [jcastroarnaud, r/MachineHermeneutics](https://www.reddit.com/r/MachineHermeneutics/comments/1ywvi4e/comment/19uvo2p97a5z8/) | Combine familiar steps with explicit definitions and propositions. The reply also disputes model reasoning. | Compare reduction with reduction plus a named abstraction. Leave claims about internal computation open. |

The [original post](https://www.reddit.com/r/MachineHermeneutics/comments/1ywvi4e/when_an_ai_finds_a_proof_or_strategy_humans_dont/) distinguishes reduction, mechanism and new vocabulary. This experiment targets the first and third. The concepts can be new to a reader without being new to mathematics. These examples were written for the study. They do not establish autonomous discovery. Measuring a reader cannot establish whether a generator understands its own output.

**Two units.** V is a declaration-level admission flag. Y is an independently graded reader-by-family outcome. All admitted declarations have V = 1. A regression of Y on V, a correlation between them or a causal estimate of changing validity would be unidentified. The estimand is the effect of presentation at fixed validity. It concerns this four-item bank, this schedule and this reader population. Prior knowledge may explain absolute scores. There is no no-exposure group to estimate learning from the proof itself.

## 2. Freeze the mathematical content

Each family has a compact term (a) and a structured proof (b). Within a family the hypotheses and conclusion match literally after removing the declaration name. Every randomized triplet sees the same four specific proofs. A reader sees each family once. Never give one person both renderings.

| Lean pair | Shared proposition | Step exposed in b | Transfer demand |
|---|---|---|---|
| f1a / f1b | If g(f(t)) = t and f(x) = f(y), then x = y. | Apply g to the equality. | Compose two recoveries with restricted guarantees. |
| f2a / f2b | From ∃x P(x) and ∀x (P(x) → Q(x)), derive ∃x (P(x) ∧ Q(x)). | Retain the original witness when deriving Q. | Choose a dependent second witness for a relation. |
| f3a / f3b | P at s(0) and closure under each next state imply P at every s(n). | Separate the base and successor branches. | Adapt induction to stride two. |
| f4a / f4b | If f and g commute and f(x) = x, then f(g(x)) = g(x). | Replace f(x) inside g. | Transfer across different spaces and distinguish return from least period. |

**Verification already performed.** In the [Lean Playground](https://live.lean-lang.org/) stable Lean 4.37.1 project, the eight declarations produced eight informational reports of no axiom dependencies and no errors. The file uses the implicit prelude without mathlib imports. Local command-line replay was unavailable during drafting. Re-run it before freezing. The [Lean verification guide](https://lean-lang.org/doc/reference/latest/ValidatingProofs/) explains why a successful elaboration alone is insufficient.

**Admission contract.** Pin the toolchain, file bytes, compiler version and output. The replay helper requires the reviewed source hash, matching paired statements, clean exit and eight named, empty transitive axiom reports. No admissions, new axioms, compiler trust shortcuts or placeholders. A failure stops release of the bank. An independent mathematician and a Lean reviewer must also sign off that the English target matches the proposition, that premises are jointly realizable and the two prose versions follow the same argument. Examples of realizability include identity maps, both predicates true on a singleton and a constant sequence with a true predicate. Lean does not certify the prose, keys or psychological construct.

## 3. Manipulation and trial flow

| Arm | Common display plus treatment | What a difference could mean |
|---|---|---|
| F | Plain statement, exact Lean declaration, shared syntax legend. No added prose. | Reference for reading the formal artifact. |
| R | F plus a local step translation, with no named general strategy. | Added verbal guidance may help. |
| A | F plus a translation organized around a named reusable relation and its role. | General framing may help beyond local translation. |

R and A each use 45–47 whitespace-delimited words, differing by at most one per item. Show the same font, layout, exposure time and neutral heading. Do not display the arm, author, compiler output or a verification badge. The common legend defines symbols and Lean syntax only. R versus F changes text quantity. A versus R controls quantity but bundles naming and conceptual framing. It cannot identify the effect of a label alone.

**Eligibility and allocation.** Recruit consenting adults who have completed a proof-based mathematics course and can read elementary Lean. Screen before randomization with six untimed items. Ask for the meanings of ∀ and ∃, the type of the output of a function X → Y, the first projection of a conjunction, the effect of applying an implication to its premise, and what reflexivity proves. Award one for each correct response. Exclude scores below four, calibration and pilot contributors, authors, duplicate enrollments and prior viewers of the bank. Stratify scores 4–5 versus 6 equally. Record prior Lean hours, proof coursework and English reading proficiency before enrollment.

Within each stratum form consecutive triples of eligible readers before revealing assignment. Give one person each of F, R and A by random permutation. Keep the same arm across all four items to avoid teaching later controls how to read proofs. Conceal the seed and plan from recruiters and graders. Allocate by arrival slot 0–2 with no reshuffling. Each eight-triplet cycle uses all four orders 1243, 2314, 3421, 4132 crossed with alternating styles abab and baba. This balances family, period, first-order transitions and style. Use the same plan across arms within a triplet. Style effects are descriptive because compactness, syntax and visible scaffolding change together.

**Run in this order.** Use a monitored session, no external tools or saved notes. Give one unrelated interface practice item. Avoid performance feedback until debriefing.

1. For each assigned family, display the proof screen for exactly 90 seconds. Hide it. Show the transfer prompt alone for up to 180 seconds. Lock the response on submission or timeout. Collect a 0–100 probability of full credit in 10 seconds. Do this for all four families before any diagnostic probes.
2. In the same order give all reconstruction prompts, then all boundary prompts. Show the common statement without the proof for each, with 75 and 120 seconds respectively. Accept prose or mathematical notation. Supply no hints, feedback, choices or back navigation.
3. Last, test judgment under time pressure. Show the original common statement with one additional claim. Ask whether the claim is mathematically justified. Give 60 seconds for one yes/no decision. The hidden plan supplies two true and two false claims per person, matched within triplet. Never represent a false claim as Lean-verified. Record time from completed rendering using a monotonic clock. Debrief on every false claim.
4. After scoring tasks, ask about prior familiarity, unexpected aids, repeated concepts and perceived clarity. Preserve these as diagnostics. Do not adjust for post-treatment variables.

**Worked item, F3.** The formal step proves P(s(n+1)) from P(s(n)). R describes using the base and successor rules. A calls P an invariant and connects local preservation to reachability. The withheld task gives readable log entries 0 and 1 and a rule from n to n+2. A complete solution starts both parity chains and proves they exhaust the indices, or inducts on consecutive pairs. Merely writing “induction” earns no credit. A separate probe removes the initial evidence. An always-false predicate meets the transition rule vacuously and defeats the conclusion. This distinguishes recalling the name from knowing its limits.

The two Lean renderings for this item are shown together here for review. The interface shows only one.

```lean
theorem f3a {X : Type} (s : Nat → X) (P : X → Prop)
    (b : P (s 0)) (k : ∀ n, P (s n) → P (s (n+1))) :
    ∀ n, P (s n) :=
  Nat.rec (motive := fun n => P (s n)) b k

theorem f3b {X : Type} (s : Nat → X) (P : X → Prop)
    (b : P (s 0)) (k : ∀ n, P (s n) → P (s (n+1))) :
    ∀ n, P (s n) := by
  intro n
  induction n with
  | zero => exact b
  | succ m ih => exact k m ih
```

**R · Local translation**

> Consider the proposition P at state s(n) as a statement about n. At zero use the supplied evidence b. For the successor of m take the evidence for m and apply the supplied rule k at m. Natural number induction gives the statement at every index.

**A · Explicit abstraction**

> Call P an invariant along the sequence. Establish it at the starting state using b. The rule k preserves it over each transition, taking evidence at m to evidence at its successor. Induction links these local guarantees to every index that can be reached from the start.

**Transfer prompt for all three arms**

> A log has entries numbered 0, 1, 2, … . Entries 0 and 1 are readable. When entry n is readable, entry n+2 is readable. Does this guarantee every entry is readable? Supply a proof covering every index.

## 4. Measurement contract

| Endpoint | Score per family | Role |
|---|---|---|
| Unseen transfer | 1 for both logically necessary parts of the key with a valid justification, otherwise 0. Accept any sound alternative. | Sole primary outcome |
| Boundary reasoning | 1 for a correct decision plus a complete proof for a valid change or a counterexample satisfying the retained premises and violating the conclusion for an invalid change. | Secondary |
| Reconstruction | 1 for the missing inference and its justification, independent of wording or Lean syntax. | Secondary |
| Claim judgment | 1 for correct yes/no by 60 seconds. Wrong or timed out earns 0. | Secondary |
| Confidence and time | Mean Brier loss (probability minus transfer score) squared, capped time to correct judgment, false acceptance and true acceptance. | Diagnostic only |

For transfer, preserve two binary rubric bits and the written solution even though the endpoint is all-or-nothing. Two independent blinded mathematical graders score every response in shuffled order with family and prompt only. Use a third blinded adjudicator on disagreements. Do not require the terminology introduced by A. Record first-pass agreement, Cohen’s κ and confusion tables per endpoint before resolution. Ask graders to guess arm on a random tenth to diagnose unblinding. To avoid circular grading, have independent problem solvers work through the held-out tasks without the explanations and add alternative valid arguments to the frozen rubric before piloting. Never use author preference, readability, model confidence or Lean acceptance in the transfer grade.

The measures have independent scoring rules. Statistical dependence remains possible. All four public examples have negative answers. In the private version replace two with valid modifications, give them proof keys and use separate claims in the final block. The balanced true/false block checks blanket rejection. This separation follows the distinction between local chains and high-level methods in [Mejía-Ramos et al.](https://doi.org/10.1007/s10649-011-9349-7). The new tasks still require their own validation.

## 5. Predictions that can lose

Let μ be the expected fraction of four transfer solutions receiving full credit under an arm. Report AR = μA − μR, RF = μR − μF and AF = μA − μF in percentage points. **AR is the scientific priority.** Use one simultaneous confidence family for all three. Set the minimum practically important difference δ to 0.10, equivalent to one additional fully justified solution per ten opportunities. This is a proposed decision threshold. Approve it before the pilot and publish sensitivity at 0.05 and 0.15 without changing the decision.

For an interval [L,U], call a gain meaningful only if L > δ, harm meaningful only if U < −δ and equivalence established only if L > −δ and U < δ. Otherwise report unresolved. Report the interval itself even if it excludes zero. An upper bound below δ rules out a gain of at least δ, even if the interval still allows harm. Equality at a boundary is unresolved for that boundary. Use [interval containment](https://pmc.ncbi.nlm.nih.gov/articles/PMC3019319/) to establish equivalence. Failure to reject zero is insufficient.

| Competing operational hypothesis | Evidence required | What falsifies the prediction |
|---|---|---|
| Presentation is practically interchangeable | All three contrasts equivalent. | Any contrast has meaningful gain or harm. Low scores in every arm still allow interchangeability. |
| Translating steps suffices | RF and AF meaningful gains, AR equivalent. | RF or AF upper bound below δ, or AR shows meaningful benefit or harm. |
| Explicit abstraction adds useful knowledge | AR and AF both show meaningful gains. | Either upper bound below δ. A gain over R alone might reflect a poor translation. |
| Extra terminology impedes transfer | AR shows meaningful harm. | AR lower bound above −δ. |
| Fluency changes without meaningful transfer | AR equivalent and reported confidence higher in A, with no better calibration. | Meaningful AR transfer gain contradicts this account. Confidence trends alone remain exploratory. |

These are partial predictions. A mixed pattern need not select a winner. Do not infer a selective effect merely because one endpoint is significant and another is not. Report an exploratory difference of contrasts, AR on transfer minus AR on reconstruction, with a paired block interval before discussing differential effects. A formal proof may be complete even if every reader fails.

## 6. Analysis, precision and failure rules

**Primary estimator.** For each arm within each triplet, average its reader’s four binary scores with equal weights. Subtract the two reader means within each triplet and average the B independent differences. Use sample SD of those differences divided by √B and the Student critical value at 1 − 0.05/6 with B − 1 degrees of freedom. The three marginal 98.333…% intervals have Bonferroni family coverage of at least 95% under valid marginal coverage. This is a large-sample approximation for bounded scores. Repeated observations do not increase the independent sample size. Balanced fixed strata can make the pooled variance conservative. Zero estimated variance triggers review and no automatic conclusion.

**Design size.** The demonstration uses 304 triplets (912 readers) with 152 per screening stratum. Under the written approximation below, the minimum at SD 0.40 is 288 triplets (864 readers). For confirmation, choose and freeze the sample using the [planning audit](AUDIT.md). This is a planning calculation. Assume SD 0.40 for a triplet difference, no pilot effect estimate and a 0.10 distance to the relevant boundary. Select the first multiple of 16 satisfying

    0.10 × sqrt(B) / SD ≥ t_quantile(1 − .05/6, B − 1) + normal_quantile(1 − .20/6).

This normal approximation allocates 20% failure probability across six interval tails when the true differences are zero. It also provides planning sensitivity for a true 0.20 gain against the 0.10 boundary. It does not promise power at the boundary. SD values 0.32 and 0.50 would require 192 and 464 triplets under this rule. If the selected budget is infeasible, run only the feasibility stage or declare a new precision target before enrollment. No outcome-driven extension, interim efficacy reviews or early success stopping.

**Feasibility first.** Use 16 separate triplets (48 readers), with independent item writers checking solution leakage and two reviewers auditing all text against the declarations. Run a dry session and blinded pilot. Inspect pooled rates only. Require each family’s transfer rate between 15% and 85%, inclusive, first-pass raw grader agreement ≥85% and κ ≥0.70 for each manually graded endpoint, no undefined κ, no ambiguous countermodels or exposed answer keys, and at most 5% technical losses for transfer. If a gate fails, revise, version and repeat with fresh pilot readers. Exclude all pilots from confirmation. Lock the final bank and analysis plan before confirmatory enrollment. A failed confirmation reliability gate makes the affected conclusions provisional. Do not replace poorly performing items after unblinding.

**Secondary family.** For boundary, reconstruction and claim accuracy use the same block differences and two-sided t tests against zero for all three contrasts. Send exactly nine finite p-values in AR, RF, AF order, with outcomes in the order just listed, to BY at q = .05. Return the original p-values, reject mask and harmonic penalty. Assign p = 1 and flag a degenerate secondary comparison. Keep these tests separate from the primary family. Time, trust, style, grade components, subgroup and calibration analyses cannot rescue a failed primary prediction.

**Stress tests.** Report contrasts by family, leave one family out in turn, and repeat on first period alone to assess carryover. For each sensitivity analysis use the same triplet subtraction on the retained scores. Compare pooled SE with the square root of the sum over 16 design cells of (cell weight squared × within-cell variance of differences / cell count). Cells are screen stratum × order × style sequence. Report directions by Lean stratum. Flag sign reversals and any effect confined to one family. Avoid extrapolating to a population of theorems. In a later scale experiment vary dependency depth separately from line count and vocabulary, using new theorem families and readers.

**Losses and exclusions.** Keep all randomized slots. A displayed but unanswered or timed-out problem scores zero. For an unpresented or technically lost transfer response mark missing = 1 and use zero for demonstrated success. Preserve reason codes. Separately bound each contrast by granting all such missing responses to the lower or upper arm in turn. These bounds apply to point estimates only. Recompute intervals at both extremes before a substantive claim. If conclusions change, technical loss exceeds 5% in any arm or arm loss rates differ by more than 3 points, label inference fragile. Never replace a randomized reader. Respect withdrawal and deletion requirements. If required deletion precludes an authorized anonymous slot record, halt automated inference and document the deviation. Flag delivery failures separately from ordinary audit timeouts. Do not apply the overreliance gate to incomplete audit exposure.

## 7. Integration with mh-bench

Reviewed [commit 2b08745](https://github.com/BradMcEvilly/mh-bench/tree/2b0874508c134f32cfac54098c8627283eb4c774), package 2.0.0. The links below document the baseline. The example lives in the source checkout and uses the library directly.

| Inspected source | Reuse and limits |
|---|---|
| [stats_fdr.py](https://github.com/BradMcEvilly/mh-bench/blob/2b0874508c134f32cfac54098c8627283eb4c774/mh_bench/stats_fdr.py) | Use benjamini_yekutieli_fdr for the nine secondary tests. Validate range and finiteness upstream. It returns decisions without adjusted p-values. cascaded_ppv and estimate_cross_stage_fp_conditional address staged classifications. They have no role in this study. No local-FDR routine was present in this file despite the README description. |
| [rmst_tthue.py](https://github.com/BradMcEvilly/mh-bench/blob/2b0874508c134f32cfac54098c8627283eb4c774/mh_bench/rmst_tthue.py) | Use accuracy_gated_rmst only for the last block. Its kaplan_meier_rmst helper gives a descriptive time estimate. Ignore the row-level SE for repeated readers. paired_crossover_test computes a paired t statistic and lacks period adjustment. The baseline returned p = 0 for identical arrays. The corrected helper returns p = 1 for identical observations and rejects constant nonzero shifts. The study uses blocked reader contrasts. |
| [escrow.py](https://github.com/BradMcEvilly/mh-bench/blob/2b0874508c134f32cfac54098c8627283eb4c774/mh_bench/escrow.py) | create_preregistration_manifest and verify_escrow_manifest pin listed files relative to the working directory. Archive the manifest digest separately with a timestamp. Regenerating a manifest is possible, so verification alone cannot establish prospective registration. |
| [spherical_pi.py](https://github.com/BradMcEvilly/mh-bench/blob/2b0874508c134f32cfac54098c8627283eb4c774/mh_bench/spherical_pi.py) | SphericalPiWrapper.intervene and evaluate_drift concern hidden-state rotation and protected readout drift. No activations are observed here. A separate causal study would need a frozen model, a specified circuit prediction, matched interventions, controls for unrelated capability loss and new proof tasks. Drift alone cannot demonstrate insight. |

**Timing rule.** Per audit item, use response seconds for a correct answer by 60 seconds, otherwise 60. This capped performance loss measures success within the time limit. False acceptance is the fraction of planted false claims answered yes. The helper’s point gate is ≤20%. Require actual exposure to both false claims per reader, report timeout and true-accept rates, and withhold a speed recommendation if average true acceptance is below 80% or timeouts exceed 10%. Zero planted items would appear to pass in the upstream function. The wrapper matches reported exposure to the plan. Any missing audit exposure suppresses timing and judgment contrasts for all arms with p = 1 placeholders. The primary transfer analysis remains available. For uncertainty resample whole triplets within design cells 10,000 times, retaining all arms and items, and report percentile 95% intervals. No speed advantage overrides transfer.

## 8. Implementation and release checklist

Use Python 3.10+ at the root of a **private working copy** of this revision. Keep confidential material outside public forks. The examples are distributed in source only. Public dry runs can use the checked-in bank. A real confirmation requires new private items, a separate pilot, signed review, the retained family IDs and a freshly frozen design. If changing proof declarations, update the reviewed hash in study.py and rerun the compiler. Pin Python dependencies and use the same NumPy version for replay.

```bash
python -m pip install -e '.[dev]'
python -m pytest tests/test_paired_inference.py tests/test_proof_study.py
python -m examples.proof_understanding.design_check
export ELAN_TOOLCHAIN=leanprover/lean4:v4.37.1
elan toolchain install "$ELAN_TOOLCHAIN"
d=examples/proof_understanding/private
mkdir -p "$d"
python -m examples.proof_understanding.study verify > "$d/lean-check.txt"
python -c 'import secrets; print(secrets.randbits(128))' > "$d/seed.txt"
python -m examples.proof_understanding.study plan "$(cat "$d/seed.txt")" > "$d/allocation.csv"
python -m pip freeze > "$d/environment.txt"
```

Use `pilot-plan` instead of `plan` with a separate seed and separate storage for the 16-triplet pilot. Keep the pilot blinded. The analysis commands are for the frozen confirmation size only.

**Build the participant interface.** Keep items.json and allocation.csv server-side. The trusted renderer selects the declaration by family plus style and strips the internal identifier from display by masking only the name. Show statement and legend for everyone. Add only the assigned R or A text. Send one prompt at a time. Do not include keys or unassigned variants in page source. The final audit prompt is selected by truth bit 1 for true or 0 for false in period order. Use neutral prompts, hidden answers and immutable clock events. A separate grading service receives randomized response IDs, family, task, rubric and answer only. Restrict bank access until data collection ends.

**Persist three linked tables.** Keep contact details separate. Allocation has block, slot, anonymous pid, stratum and enrollment timestamp. Events have pid, period, family, style, task, stimulus digest, rendered and submitted timestamps, elapsed milliseconds, response, confidence, exposure flag, loss reason and protocol flags. Grades have response ID, grader ID, two criterion bits where applicable, binary decision, adjudication and rubric version. Retain the authorized linkage through blind review. Generate scores-template.csv rows only after checking all events against assignments. Every pid contributes four rows with 1-based period, family f1–f4, style a/b, three 0/1 scores, audit answer yes/no/timeout, seconds in [0,60] and transfer missing flag. A timeout uses 60. Set audit_truth to the rendered claim’s 1 or 0 from the event log. For unverified exposure leave audit_truth, answer and seconds empty. Set confidence to the reported 0–100 probability or leave empty for missing, including technical loss. Preserve initial zeros in block identifiers. Verify one unique participant per slot.

**Preregister and replay.** Assemble review.json with reviewer approvals and wording checks, pilot-decision.md with blinded gate decisions, and ui-bundle.zip with the exact interface, legend, timer, screening items and rubric. Save these future artifacts in the private directory above. Commit approved protocol and code changes in the private working copy, excluding the private directory. Run the following only after those files exist. Save the digest independently before recruitment and keep answer-bearing artifacts access-controlled. The manifest includes sensitivity.py. It computes the missing-data extremes, leave-one-out and subgroup contrasts, outcome differences and stratified audit bootstrap. Its three-element arrays are estimate, lower and upper bounds. Report Brier scores with confidence_n and the missing denominator by arm. The included analyzer covers the core contrasts, secondary BY tests, missing point bounds and descriptive time measures.

```bash
python -m examples.proof_understanding.freeze create
# Set REGISTERED_DIGEST from the independent record before analysis.
python -m examples.proof_understanding.freeze verify "$REGISTERED_DIGEST"
python -m examples.proof_understanding.study analyze "$(cat "$d/seed.txt")" "$d/scored.csv" > "$d/estimates.json"
python -m examples.proof_understanding.sensitivity "$(cat "$d/seed.txt")" "$d/scored.csv" > "$d/diagnostics.json"
```

Before opening labels, verify the externally recorded digest, participant flow, data integrity, exposure and grader reliability. Freeze the de-identified score export separately. Report enrollment, exclusions and losses, axiom checks, per-arm denominators and means, all three intervals, all nine secondary tests, calibration and timing diagnostics, sensitivity findings and every deviation. Publish null, harmful and unresolved results under the same rules as beneficial results.

**Readiness.** The eight declarations were checked in Lean Web. Automated software tests exercise the example bank, balance, scoring, row alignment, invalid inputs and degenerate differences against the checkout. No human pilot, live interface, evaluator agreement, local Lean replay, escrow deposit or outcome analysis has occurred. These are prerequisites for the corresponding empirical claims.

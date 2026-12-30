# Adversarial audit of proof comprehension

**Decision · Pilot only.** A randomized presentation effect at fixed validity is identifiable. A causal effect of proof validity, an AI’s internal understanding and unrestricted generalization to mathematical research are outside the design. This is a prospective methods audit. No readers have been tested.

## What could make a positive result misleading?

| Threat | Consequence | Action before confirmation |
|---|---|---|
| The public bank contains the answers. | Prior access can inflate transfer, including through search. | Treat it as a demonstration. Independently author private problems, have blinded solvers check them and document prior exposure. The release guard catches reuse of the published file. Human review must catch paraphrases. |
| F1 and F4 both use congruence. A also teaches a repeated way to frame problems. | Later tasks may reflect learning to read explanations. | Estimate the effect of the assigned four-item sequence. Show first-period and leave-one-family-out estimates. Require fresh families for generalization. |
| F2 is close to direct instantiation. F4 requires a counterexample as well as a derivation. | Items can differ in prior solvability, ceiling and difficulty. | Use a separate statement-only calibration sample before locking items. Replace trivial or ambiguous transfers. Match the number and type of rubric requirements and check at least one independent valid solution per item. Do not select by observed arm effects. |
| Equal word counts leave mathematical content, redundancy and terminology bundled. | A gain cannot be attributed solely to naming. | Audit each inference for entailment and answer leakage. Claim only a bundled presentation effect. A later factorial experiment can independently randomize labels and abstraction. |
| All example boundary probes have negative answers. Several judgment probes repeat those probes. | Blanket skepticism or rehearsal can imitate understanding. | For the private bank use two valid and two invalid boundary modifications, require justification either way and author disjoint judgment probes. Balance true and false presentations. Keep transfer first. |
| Proof validity is constant and ability precedes exposure. | Low scores under F do not prove a proof is intrinsically opaque. | Use randomized contrasts for the paper. Do not describe arm means as learning gains or infer that an AI understands. |
| Readers may share a class or help each other. | Independence across triplets fails and intervals can be too narrow. | Enroll independently with isolated sessions. Record recruitment clusters. If dependence is anticipated, redesign and re-power for independent clusters before confirmation. |
| Audits can go unrendered. Incorrect answers can be quick. | Planned denominators hide missing exposure and trust can look safe. | Check rendered stimulus against its assignment. Withhold the entire audit family on incomplete exposure, keep nine BY slots and retain transfer. Require true acceptance and timeout checks for speed claims. |
| Grading may reveal assignment. Missing data and pilot reuse allow selection. | Scores can depend on wording or post hoc selection. | Blind grading, accept equivalent proofs, retain independent scores, record arm guesses, lock eligibility and report loss extremes. Pilot readers and calibration readers cannot enter confirmation. |

## Independent numerical checks

The original planning table used a different degrees-of-freedom convention from the text. The specified pooled paired interval uses **B − 1**. At SD 0.40 and B = 288 the left side of the planning inequality is 4.242641 and the right side is 4.242010. At 272 it fails. The first complete cycle is therefore 288 triplets (864 readers). The former 304 is a valid larger scenario, not the minimum. At SD 0.32 and 0.50 the corresponding minima are 192 and 464. Tail budgeting approximates joint precision. It cannot guarantee success with unknown variance.

For four exchangeable binary items of success probability p and within-reader correlation ρ, the variance of their mean is p(1−p)(1+3ρ)/4. Independent readers in two arms with p = 0.5 give SD of the difference equal to sqrt((1+3ρ)/8). SD 0.40 therefore presumes ρ ≈ 0.0933 in this model. At ρ = 1/3 the SD is 0.50. Neither correlation is measured. Matching can change covariance and fixed item difficulties can change this model.

Run `python -m examples.proof_understanding.design_check` from the checkout. The simulator uses its own interval arithmetic, independent of the score analyzer. It draws an independent beta-binomial score for each reader (binomial for ρ = 0), reuses each arm in both relevant contrasts and checks all three marginal intervals jointly. Each scenario uses 20,000 replicates with seed 20261230. Monte Carlo SE is at most 0.36 percentage points for each probability. The scenarios share random numbers.

**Simulated design probabilities only, 304 triplets**

| Within-reader ρ | Coverage of all three at equal means | All equivalent when means equal | Both A gains declared at true +10 pp | Both A gains declared at true +20 pp |
|---:|---:|---:|---:|---:|
| 0 | 95.61% | 96.90% | 0.06% | 99.38% |
| 0.0933… | 95.69% | 87.28% | 0.11% | 96.87% |
| 1/3 | 95.55% | 46.96% | 0.10% | 80.96% |
| 0.75 | 95.47% | 5.50% | 0.10% | 51.38% |

F and R each have probability 0.50. A has probability 0.50, 0.60 or 0.70. A true effect exactly at the threshold seldom clears it, as intended. At equal means, 288 triplets at SD 0.40 gave 84.07% joint equivalence and 464 at SD 0.50 gave 86.12%. Conditional coverage in these scenarios does not validate the population, the margin or the four tasks. Simulations omit dropout, grading errors, sharing, order effects and item-specific difficulty. No claim about human performance follows.

**Decision rule.** Retain 304 as the reproducible demonstration. Before confirmation, justify the 10-point margin with the intended decision maker. Use blinded nuisance information and independent evidence to select a defensible upper planning SD. A 48-reader feasibility pilot alone cannot establish a precise variance. If 0.50 is plausible, budget at least 464 triplets (1,392 readers) under this rule and resimulate with item-specific rates and losses. Freeze the final B in study.py, the simulated scenarios, the design rationale and the plan before enrollment. If costs preclude this, report feasibility only.

## Statistical checks and limits

- Treat each triplet as one block of three different readers. The within-reader helper is tested separately. It cannot correct period effects. Under constant zero differences its p = 1 is a conservative convention. A point interval in that case is descriptive only. Nonzero unresolved variation raises an error. The study routes any constant block contrast to manual review.
- Cross-check nondegenerate intervals against [SciPy paired inference](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_rel.html). Use [Bonferroni simultaneous intervals](https://www.itl.nist.gov/div898/handbook/prc/section4/prc473.htm) despite dependent contrasts. Equivalence by strict containment is conservative. A non-significant zero test is insufficient.
- Cross-check the nine secondary decisions against [SciPy BY](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.false_discovery_control.html) where available. Dependence protection still requires valid individual p-values. Degenerate or withheld tests keep p = 1. No multiplicity protection extends to diagnostic intervals.
- The timing estimator is a capped loss here. Correct by the deadline earns observed time, otherwise 60. Whole-triplet bootstrap intervals are exploratory. A score of zero on a missing trial defines demonstrated success and does not identify latent ability. The two missing-data extremes are scenario checks, not guaranteed confidence bounds under arbitrary missingness.

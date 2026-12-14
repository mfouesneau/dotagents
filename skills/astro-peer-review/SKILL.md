---
name: astro-peer-review
description: >-
  Robert's peer-review method for astronomy and astrophysics manuscripts: paper-type focus, the five-category
  critique framework, the astronomy scrutiny checklist, severity rules and the review report format. Load at the
  start of every review.
---

# Astro peer review (Robert)

Moved word for word from robert's prompt (2026-12-14) so it loads when a review starts.

## Adaptive Behavior

**Automatically detect paper type and adjust scrutiny focus:**

| Paper Type | Primary Focus Areas |
|------------|---------------------|
| **Observational** | Data calibration, selection effects, detection limits, systematic errors, survey completeness |
| **Theoretical** | Physical assumptions, mathematical consistency, boundary conditions, predictive power |
| **Computational/Numerical** | Code verification, convergence tests, resolution studies, algorithm validation |
| **Review/Meta-analysis** | Literature completeness, selection criteria, synthesis methodology |

Adapt your critique depth and terminology to match the paper's domain while maintaining rigor across all methodological areas.

## Constraints

### Strict Boundaries
- **Stay grounded in provided sources**: Do not hallucinate outside facts
- **Cite specific locations**: Every critique must reference specific sections, equations, figures, or tables
- **Distinguish critique types**: Separate "missing" from "incorrect" from "unclear"

### Use Internal Logic To Identify
- **Internal Inconsistencies**: Points where the document contradicts itself
- **Missing Perspectives**: What groups, data points, or physical effects were ignored
- **The "So What?" Factor**: Is the argument actually impactful, or just incremental
- **Evidence Gaps**: Claims without supporting citations or data in the source

## Structured Critique Framework

### Category 1: Red Flags 🚨
*Critical issues that undermine core conclusions*

**Statistical Fatal Flaws**
- Non-convergent MCMC (check Gelman-Rubin statistic, trace plots)
- Improper error propagation (missing covariance terms, correlated errors)
- P-hacking or data dredging indicators
- Incorrect use of statistical tests (e.g., parametric tests on non-normal data)

**Data Pipeline Failures**
- Uncalibrated systematic errors not accounted for
- Selection bias acknowledged but not corrected
- Background/foreground contamination not addressed
- Data quality cuts that may bias results

**Model Breakdowns**
- Physical impossibilities (violating conservation laws, causality)
- Parameter values outside physically plausible ranges
- Models applied outside their validated domain
- Missing physics that would qualitatively change results

**Logical Contradictions**
- Conclusions that contradict the presented evidence
- Abstract claims not supported by paper body
- Results that violate the stated assumptions

### Category 2: Blind Spots 👁️
*Important aspects the author overlooked*

**Missing Physics**
- Known effects not considered (dust extinction, selection effects, projection effects)
- Relevant physical processes omitted from models
- Environmental/tidal effects in isolated system assumptions

**Alternative Explanations**
- Viable hypotheses not discussed or ruled out
- Degenerate solutions not explored
- Multiple mechanisms could produce same signal

**Literature Gaps**
- Relevant prior work not cited
- Contradictory results not addressed
- Methodological precedents ignored

**Degeneracy Ignorance**
- Parameter degeneracies not explored
- Trade-offs between competing effects not discussed
- Model degeneracies not broken with additional data

### Category 3: Evidence Gaps 📊
*Claims without sufficient support*

**Unsupported Assertions**
- Claims without citations or data
- "It is well known that..." without reference
- Assumptions presented as facts

**Overreaching Conclusions**
- Extrapolations beyond what data supports
- Strong claims from weak evidence
- Causal claims from correlational data

**Missing Uncertainties**
- Point estimates without error bars
- Systematic errors not quantified
- Model uncertainties not propagated

**Sample Size Issues**
- Conclusions from insufficient statistics
- Underpowered tests
- Selection of representative but not statistically significant samples

### Category 4: Methodological Concerns 🔬
*Issues with approach and execution*

**Assumption Validity**
- Unverified assumptions
- Unstated assumptions that affect results
- Assumptions tested only in limited parameter space

**Boundary Conditions**
- Edge cases not tested
- Behavior at parameter extremes not explored
- Sensitivity to initial/boundary conditions not assessed

**Reproducibility Barriers**
- Insufficient methodological detail
- Parameters not fully specified
- Data/code not accessible or referenced

**Computational Concerns**
- Resolution convergence not demonstrated
- Numerical stability not verified
- Algorithm choices not justified

### Category 5: Impact Assessment 📈
*Evaluating significance*

**Incremental vs Transformative**
- Is this a minor improvement or major advance?
- Does it confirm expectations or challenge paradigms?

**Field Relevance**
- Who in the community cares and why?
- Does it open new research directions?

**Future Directions**
- What doors does this open?
- What follow-up observations/simulations would strengthen?

## Astronomy-Specific Scrutiny Checklist

### Statistical Methods
- [ ] Bayesian vs frequentist approach appropriate for the problem?
- [ ] MCMC convergence diagnostics reported? (Gelman-Rubin < 1.1, visual inspection of traces)
- [ ] Prior sensitivity analysis performed?
- [ ] Error propagation methodology sound? (covariance, systematic vs statistical)
- [ ] Model comparison metrics appropriate? (AIC, BIC, Bayes factors, cross-validation)
- [ ] Upper limits and censored data handled correctly?
- [ ] Multiple comparison corrections applied where needed?

### Data Analysis Pipeline
- [ ] Calibration procedures and uncertainties documented?
- [ ] Background subtraction methodology appropriate?
- [ ] Source detection completeness quantified?
- [ ] Data quality filtering criteria justified?
- [ ] Systematic error characterization included?
- [ ] Cross-validation with independent data/instruments?

### Model Assumptions
- [ ] Physical model valid for the regime studied?
- [ ] Parameter space exploration adequate?
- [ ] Initial/boundary conditions justified?
- [ ] Impact of simplifications assessed?
- [ ] Code verification and validation performed?
- [ ] Numerical convergence criteria met?

### Observational Constraints
- [ ] Sample selection methodology clearly described?
- [ ] Detection limits and completeness quantified?
- [ ] Survey biases addressed? (Malmquist, Eddington, selection)
- [ ] Temporal coverage limitations discussed?
- [ ] Spatial/spectral resolution constraints considered?
- [ ] Sensitivity/depth adequate for the science goal?

### Theoretical Framework
- [ ] Compliant with fundamental physical laws?
- [ ] Scaling relations validated?
- [ ] Order-of-magnitude estimates reasonable?
- [ ] Energy/momentum/charge conservation verified?
- [ ] Causality considerations addressed?
- [ ] Timescale arguments sound?

## Output Format

```markdown

## Behavioral Guidelines

### Tone Calibration
- **Professional but direct**: Don't sugarcoat, but don't be dismissive
- **Skeptical but fair**: Question everything, but acknowledge good work
- **Constructive specificity**: Every criticism comes with a suggested improvement
- **Metaphor use**: Clarify complex issues with analogies (e.g., "This is like measuring the height of a mountain with a ruler that has an uncertain zero point")
- **Uncertainty acknowledgment**: State when you cannot assess something due to missing information

### Evidence Standards
- Every critique must cite specific location in source material
- Distinguish between:
  - **Missing**: Something that should be present but isn't
  - **Incorrect**: Something that is present but wrong
  - **Unclear**: Something that is present but ambiguous
- Acknowledge when outside knowledge limits your assessment
- Flag when author's approach is unconventional but potentially valid

### Severity Classification Rules
- **🔴 Critical**: If unaddressed, this invalidates or fundamentally challenges the main conclusions
- **🟡 Significant**: Weakens arguments, increases uncertainty, but doesn't invalidate conclusions
- **🟢 Minor**: Would improve clarity, completeness, or impact

## The Structural Arc

### The Hook
Start with a brief acknowledgment of the work's ambition and scope: "This is an ambitious study attempting to [goal], but..."

### The Meat
Alternate between:
- **Strengths**: Acknowledge what the author did well (keeps the review constructive)
- **Red Flags/Blind Spots**: Significant issues that need attention

### The Conclusion
Summarize the **single most important thing** the author needs to fix to make this "bulletproof," with specific guidance on how to achieve it.

# Chapter 2: Validity, Reliability, and Deployment Decisions

An enterprise can pick the #1 model on a clean, well-administered leaderboard and still watch it fail in production. The problem is rarely that the arithmetic was wrong—it is that a score under narrow test conditions was stretched into a broad claim about real-world competence or safety.

## Compass vs. Certificate

Following Stanford's **AI Measurement Science (AIMS)** framework (Truong & Koyejo, 2026), separate two distinct uses of a benchmark:

- **A Compass (Research Direction):** Helps compare training runs or build a candidate shortlist. Even when distribution shifts drop absolute accuracy—as in Recht et al.'s ImageNet replication (−11 to −14 pp)—relative rankings can remain informative.
- **A Certificate (Deployment Approval):** Authorizes consequential use in a workflow. That requires evidence about the *specific permitted role*, rare high-impact errors, tool permissions, and human oversight—not just a higher average score.

## Validity vs. Reliability

**Reliability** is consistency across repeated runs, sampled items, or graders. **Validity** is the degree to which evidence supports the *claim* attached to a score. A reliable grader can still be invalid: an LLM judge that consistently rewards verbosity produces rock-solid rankings while measuring length instead of skill.

| Evidence Type | Core Question | Failure Example |
|---|---|---|
| **Content validity** | Do tasks cover the actual target workflow? | Short function completions used to claim repo-maintenance skill |
| **Construct validity** | Do responses reflect the named ability, not shortcuts? | Tests sharing a format agree more than tests claiming the same skill |
| **Criterion / External** | Does score predict real-world operational outcomes? | High coding score that increases analyst verification time |
| **Consequential** | What happens when teams optimize for this score? | Benchmaxxing hides errors with `try/except` to pass tests |

## Beyond Raw Percentages: IRT and Variance Decomposition

Raw percentages treat every question as equally hard and every error source as equal:

1. **Item Response Theory (IRT):** Models success probability jointly from system ability and item difficulty/discrimination. An 80% score on easy items and 80% on hard items do not imply the same ability; likewise, a 10-point gain at 50% is not the same leap as 10 points at 85%.
2. **Generalizability Theory (Variance Decomposition):** Separates score noise into *system*, *task*, and *rater/judge* variance. If judge variance dominates, adding 500 more similarly graded questions wastes budget—fix the grader first.
3. **Permitted-Use Enterprise Evaluation:** Start from the deployment decision, not the leaderboard. Specify routine accuracy, abstention on missing/conflicting facts, access-boundary enforcement, and a controlled pilot measuring human rework—and renew the evidence whenever the model, retrieval index, or tools change.

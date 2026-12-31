<!-- book-nav-start -->
[← Prev](13-design-checklist.md) · [Table of Contents](../README.md) · **English** · [简体中文](../book-zh/14-benchmarking-benchmarks.md)
<!-- book-nav-end -->

# Chapter 14: Which Benchmarks Are Worth Running?

A coding agent fixes the reported bug and fails the test. The test imports a function called `get_annotation`. The original developer chose that name. The user never requested it. Another developer could use a different name or put the fix inside an existing function.

This is a possible outcome of task `pylint-dev__pylint-4551` in [OpenAI's audit of SWE-bench Verified](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/). Imagine buying a coding assistant for a team. System A supplies a valid alternative implementation. System B also fixes the bug and happens to reproduce the original author's choice of name. Which vendor gets the budget if the buyer sees only the test results?

Errors also run in the other direction. [METR](https://metr.org/notes/2026-03-10-many-swe-bench-passing-prs-would-not-be-merged-into-main/) asked 4 active maintainers from 3 repositories to review 296 AI-generated patches. For the agents studied, from mid-2024 through mid-to-late 2025, the researchers estimated that roughly half the patches that passed the tests would still need changes before merging, after adjusting for noise in maintainer decisions. A patch could miss functionality, break other code or impose a maintenance burden.

The two studies sampled different submissions. Subtracting their error rates would give a meaningless correction to the leaderboard. Together they suggest an experiment. **If the team buys the tool this leaderboard recommends, how much maintainer time will it take to deliver repairs of the same quality next quarter?**

A benchmark can enter that experiment as a contestant. Inspect the behavior it rewards, record its choice in advance and evaluate that choice on new work. The first two sections examine published evidence. The procurement study that follows is a proposed design with hypothetical costs.

## What did the examiner do for the candidate?

Give the same bug report to four examiners. The first extracts the faulty function, supplies its signature and examples, and asks for the body. The second supplies the repository before the fix and asks for a patch. The third supplies a machine that needs configuration. The agent must reproduce the bug, repair it, run tests and resolve dependency conflicts. The fourth asks a maintainer to accept a complete delivery, including compatibility notes, a migration guide and a rollback plan.

All four could call their exam a test of software engineering. The first examiner has already located the fault. The fourth leaves even the need for a migration up to the candidate. **A passing score provides little evidence about work the examiner did for the candidate.**

[Chapter 3](03-levels-of-benchmarks.md) introduces two questions from [Benchmarks' First Exam (BFE 1.1)](https://arxiv.org/abs/2612.02337). Who holds an answer or reference baseline when the run begins? How much work must the candidate undertake to earn credit? Try hiding the paper title and reading only the inputs, deliverables and grading rules.

| Task scope | Evidence to inspect | Common misreading |
|---|---|---|
| L0–L2, retrieval, quizzes and expert exams | A fact, derivation or expert answer can be checked against a held answer | An L2 problem can be harder than many L3 repairs |
| L3–L5, repositories, long tasks and whole jobs | Tests on a changed project, environment state or professional acceptance | Access to a terminal alone says little about required work |
| L6–L8, audits, replication and improvement | A grading defect, a reproduced result or a gain over a baseline | A new method may emerge even if novelty earns no credit |
| L9–L12, open problems, forecasting, judgment and problem formulation | A frozen start, then prior-art checks, future outcomes, independent review or follow-up work | Hiding an answer from the candidate can leave it known to the examiner |

### Who made the hard research decision?

[PaperBench](https://arxiv.org/abs/2504.01848) gives agents 20 ICML 2024 papers and asks them to implement the methods, run experiments and replicate results. Withhold the target paper and supply background literature and data, and the task looks more like rediscovery in [ResearchClawBench](https://arxiv.org/abs/2606.07591). Both fall at L7. The latter returns more methodological choices to the agent. The examiner still knows that the material once yielded a publishable finding.

Imagine giving a doctoral student ten datasets, only one of which warrants further investment. An exam built entirely from successful papers never asks when to abandon the other nine. Even a collection of demanding experiments can sample away a routine part of research.

[KernelBench](https://arxiv.org/abs/2502.10517) rewards correct kernels that meet a speed target relative to PyTorch. A familiar technique and an original algorithm can cross the same threshold. BFE places this at L8. Evidence for solving an open problem would also require establishing the best result known at the start, checking prior work and independently verifying the advance. The boundary depends on the condition for credit.

Unknown answers call for different ways of grading. At L9, verify a proof of an open conjecture and check priority. At L10, lock forecasts and wait for outcomes, as in [ForecastBench](https://arxiv.org/abs/2409.19839). At L11, supply candidate projects and measure what the selected ones teach under equal budgets. At L12 the system must originate the question, which calls for a novelty check and evidence that others can make progress on it. Waiting for a statistical release and verifying a new proof test different abilities.

For a prospective study of research judgment, ask people and models each to choose 5 of 100 proposals. Funding only the selections leaves the value of projects neither chose unobserved. Reserve funds to sample rejected projects at random, record inclusion probabilities, and count negative findings that rule out consequential hypotheses. If the budget precludes that check, limit the conclusion to the projects funded.

## Put BFE through its own exam

We screened 33,735 records in the frozen [Benchmark Radar](https://arxiv.org/abs/2609.11115) v0.16.0 sample. Of 14,109 benchmark records, 8,838 remained unclassified and 640 meta-evaluations were handled separately. Matching exact identifiers reduced the remaining 4,631 levelled records to 4,525 benchmarks. A second dataset, v0.18.0, covered 121 model cards and release reports from 18 organizations. Of 210 benchmarks appearing in at least two reports, 169 could be levelled.

| BFE scope | Deduplicated census | Distinct in cards | Card mentions |
|---|---:|---:|---:|
| L0–L2 | 3,672 (81.1%) | 101 (59.8%) | 891 (55.2%) |
| L3–L5 | 623 (13.8%) | 61 (36.1%) | 696 (43.1%) |
| L6–L8 | 229 (5.1%) | 5 (3.0%) | 22 (1.4%) |
| L9–L12 | 1 (0.02%) | 2 (1.2%) | 4 (0.2%) |
| Denominator | 4,525 | 169 | 1,613 |

Sources include the [BFE 1.1 paper](https://arxiv.org/abs/2612.02337) and [data release](https://github.com/ktwu01/benchmark-first-exam). Percentages are rounded. The first column describes public entries that could be classified. The second describes benchmarks that labs reported repeatedly. The third gives frequently reported tests more weight.

LiveMacroEval was the only census entry in the last band. On cards, ForecastBench and Prophet Arena appeared twice each, all four mentions from one organization. All three evaluate live forecasts. Including L8 optimization would bring the census count to 107/4,525 (2.4%). A boundary choice can change the relative size of a rare category substantially. Publish the counts on either side.

Missingness poses a harder problem. Among 95 shared benchmarks, catalog blurbs supported 20 classifications. Reading full sources supported 90. **The evidence supplied to the reviewer changes which tests enter the denominator.** An interactive task may need several paragraphs to describe the environment, timing and acceptance conditions. A short listing can easily omit them. The unclassified records could include other unknown-answer tasks.

Models assigned the first-phase labels. Two prompt batches produced different level distributions. The paper describes an independent blind audit protocol. A human gold standard remains unfinished. A replication should collect separate abstract-only and full-source judgments, retain abstentions, sample unclassified entries and account for sampling probabilities when estimating omissions. Two models can agree because they misread the same sentence.

[AItonomy's AI4S Benchmark Index Tree](https://aitonomy.org/projects/benchmark) offers a useful cross-check. Its 361 listings cover 329 distinct works, with 32 listings classified as frontier advancement. Its reference date is benchmark construction. BFE uses the start of a run. If someone solves a conjecture between those dates, the two approaches can legitimately disagree. Align the date, population and counting unit before comparing results.

## Twelve checks for one purchase

[BetterBench](https://arxiv.org/abs/2411.12990) assessed 24 benchmarks against 46 practices spanning development, reporting and replication. [Bean and colleagues](https://arxiv.org/abs/2511.04703) organized 29 expert reviewers to examine how 445 benchmarks connected abstract concepts to tasks and scores. Apply both perspectives to one purchase. Each check should leave evidence another reviewer can inspect.

### 1. Use. Who will act differently?

The buyer needs a tool for routine repairs. List the available actions, including keeping the incumbent, trying a tool on low-risk projects and replacing it across the organization. Ask what evidence would change the decision. If review absorbs every hour saved in coding, is the purchase worthwhile?

Define success as reducing human hours per accepted repair within a budget and deadline, subject to a limit on regressions. That sentence tells the buyer what to measure and tells a vendor what evidence is missing from a test pass rate.

### 2. Scope. Account for help in the prompt

Place the user's original report beside the final task. Highlight file paths, failing tests, reproduction commands and implementation hints added later. Withdraw each hint in turn and record where the system stalls.

If removing the file path reverses the ranking, the original score may still suit a queue where humans triage tickets. Report a separate result for untriaged work. Give each track its own BFE label and publish its volume and weight.

### 3. Item quality. Replay the task at the relevant date

Ask two developers familiar with the project to replay the task independently before seeing model scores. Can they install the base version, reproduce the fault and infer the acceptance conditions? Save the environment and the reason for each disputed decision. Separate failure to run from a wrong answer after execution.

A random sample estimates prevalence. A sample of hard failures reveals mechanisms. OpenAI audited a frequently failed subset covering 27.6% of SWE-bench Verified. At least 59.4% of that subset had tests capable of rejecting correct submissions. Keep the sampling condition beside the percentage. Applying it to the whole benchmark could send the repair budget to the wrong place.

### 4. Grading. Give the judge two kinds of counterexample

Prepare two correct implementations that look different, then several that fail only at a boundary. The first set probes false rejection. The second probes false acceptance. Ask independent maintainers to adjudicate the examples and report a separate denominator for each error rate.

[EvalPlus](https://arxiv.org/abs/2305.01210) expanded HumanEval test cases about 80-fold and caught errors previously missed across 26 models. Additional behavioral tests can catch bad code. The function-name example shows how another assertion can also reject good code. Trace each assertion to a requirement or a project contract.

### 5. Shortcuts. Remove supposedly necessary information

Hide the repository and retain only the issue title. Can the system guess a patch? Then supply the same title with different project versions and see whether it adapts the fix. For image tasks remove the picture. For long documents remove the evidence paragraph. Keep a control edit that preserves answerability to detect general damage from changing the input.

If the system succeeds, first check whether the issue already specified the solution. Treat success as evidence of a possible shortcut only when the claimed capability requires the missing information. Save paired items that distinguish the competing explanations.

### 6. Exposure. Follow the answer

Record when each issue, fix, test and tutorial first became public. Preserve an unknown exposure status when training data are unavailable. Hold out later issues from the same project and a second set from other projects to separate transfer across time from transfer across repositories.

New issues may simply be harder. Match language, defect type, project size and typical human effort before interpreting a gap. Log leaderboard attempts and reserve a final set that has never returned item-level feedback. Public development tasks and rotating blind tests serve different purposes.

### 7. Discrimination. Identify the contenders

A test may separate small models from frontier systems while tying all three products on the shortlist. Plot success, failure and retries by item for those products. If they differ only on one obsolete dependency, adding a thousand similar tasks can make an incidental difference look precise.

[Chapter 4](04-sample-size-and-power.md) explains why item information varies across ability ranges. Keep a separate regression suite of tasks all candidates pass. It contributes little to today's ranking but can catch a capability lost in tomorrow's release.

### 8. Uncertainty. Two contests with the same scoreboard

In each hypothetical exam of 1,000 items, A answers 850 correctly and B answers 840 correctly.

| Paired outcomes | First exam | Second exam |
|---|---:|---:|
| Both correct | 840 | 700 |
| A alone correct | 10 | 150 |
| B alone correct | 0 | 140 |
| Both wrong | 150 | 10 |

All 10 disagreements in the first exam favor A. Of 290 disagreements in the second, B wins 140. If those 140 concern the customer's most heavily used module, the buyer may prefer B. Locate disagreements before testing the aggregate difference.

With independent items, McNemar's test can assess symmetry among discordant pairs. When many tickets come from one migration, resample repositories or defect clusters together, preserving the pairing within each draw. Repeated runs on one ticket estimate run variability. They do not add new tickets.

### 9. Resources. Whose time did success consume?

First hold tools, network access, retries and deadlines fixed. Then let vendors supply their full configurations and rerun over a range of budgets. Record versions, prompts, permissions, timeouts, failed attempts and human interventions. Include the cost of failed parallel attempts.

[METR's time horizon](https://arxiv.org/abs/2503.14499) describes the length of tasks an agent can complete at a specified success rate in terms of typical human completion time. Buyers should also measure machine runtime, active developer time and blocking delays separately. A two-hour background job might occupy a developer for five minutes.

### 10. External validity. Who decides when work is done?

Send each patch to the automated tests and to a maintainer blind to its source. Record acceptance on first review, rework requests and unresolved issues. Track reversions and related defects for a prespecified interval. Locate the step where test success and delivery diverge.

Productivity calls for a different comparison. In [METR's early-2025 randomized trial](https://metr.org/Early_2025_AI_Experienced_OS_Devs_Study-paper.pdf), 16 developers completed 246 tasks in familiar repositories. Allowing AI increased average completion time by 19% in that setting. For a new tool and team, randomize access and measure the collaboration directly.

### 11. Incremental information. What would be lost by dropping this test?

[BenchBench](https://arxiv.org/abs/2407.13696) examined agreement across more than 40 benchmarks. [The Benchmark Lottery](https://arxiv.org/abs/2107.07002) shows how task selection changes relative rankings. Both high and low correlations warrant investigation.

Suppose ten existing tests choose A and the new one chooses B. Find the tickets responsible and use future tickets to decide which recommendation served the team better. If the new test also picks A at a fraction of the cost, try replacing the old suite. Addition asks whether paying more helps. Substitution asks whether paying less hurts.

### 12. Shelf life. Set conditions for review

Record applicable versions, the model population, the last audit date and triggers for review. A dependency update might break reference patches. A tutorial might expose many answers. The leader might owe its entire margin to a retired project. Freeze the old board and run a common panel on both versions. Mark results that cannot be compared directly.

When the contenders remain indistinguishable, move the suite to regression testing. If the judge no longer reflects project requirements, preserve the history and suspend its use for procurement.

## Make each benchmark pick a winner in advance

The proposed study evaluates a selection rule for a particular business. A laboratory could use the same design to test how well a scientific benchmark allocates a limited replication budget.

### Step 1. Record the default action

The team currently uses A. Without new evidence it would keep A. Its existing suite agrees. A proposed benchmark recommends B. Freeze versions, budgets, defect limits, tie handling and abstention rules. Screen safety and compliance requirements separately before admitting candidates.

Keep the incumbent as a contestant. Every leaderboard in a tournament could lose to the existing purchasing process while one still wins the tournament.

### Step 2. Seal recommendations before new tickets arrive

Record each choice, its date and evaluation cost. Fit weights or prediction models only on earlier data. To study generalization to new models, reserve a whole model family or later release cohort. Save any weights tuned on the new tickets for a subsequent round.

### Step 3. Observe alternatives that lost the vote

Deploying B alone reveals only B's outcomes. Run competing systems on isolated copies of the same future tickets, randomize patch order and hide system identity. Assign different reviewers or balance reading order when one patch might teach the reviewer how to interpret another.

For human collaboration, randomize tools within developer, project and task strata. Avoid asking a person to repair the same fault twice. Prespecify handoff after timeout and charge takeover and rework to the assigned system. Abandoning difficult cases can lower average effort among successes. Keep all assigned work in the denominator.

### Step 4. Price a wrong choice

Let $U(m)$ be expected net benefit from system $m$ for a fixed workload, quality requirement and period. Deduct inference, review, rework and downstream failure costs. Let $m_B$ denote the advance choice of benchmark $B$ among eligible systems $M$. Its decision regret is

$$
R(B)=\max_{m\in M} U(m)-U(m_B).
$$

A buyer can often answer a more immediate question. What does the additional evaluation earn relative to keeping the default $m_0$? Let $C_B$ be incremental evaluation cost over the same period. Incremental net value is

$$
V(B)=U(m_B)-U(m_0)-C_B.
$$

In this hypothetical quarter, humans finish all work the tools leave incomplete. Labor costs 50 yuan per hour. Both systems meet the quality threshold. Other benefits and downstream costs are equal.

| Quarterly cost | A, incumbent | B, recommended |
|---|---:|---:|
| Coding and takeover | 100 hours | 60 hours |
| Review and rework | 20 hours | 45 hours |
| Total labor | 6,000 yuan | 5,250 yuan |
| Tools and inference | 400 yuan | 900 yuan |
| Total delivery | 6,400 yuan | 6,150 yuan |

B saves 40 coding hours and adds 25 review hours. The net saving of 15 hours is worth 750 yuan. An extra 500 yuan in tool fees leaves 250 yuan for the quarter. At an evaluation price of 300 yuan, the recommended system has zero regret among the two candidates and the evaluation has negative net value of 50 yuan.

If the same 300-yuan purchase reliably selects B for two quarters, each saving 250 yuan, the net gain reaches 200 yuan. A major model revision next quarter would put that second saving in doubt. Shelf life changes the purchase decision.

The one-quarter break-even point is 16 net hours saved. With 40 hours saved in coding, review can grow by at most 24 hours. It grew by 25. The most valuable next measurement may be whether the team can consistently reduce review time.

### Step 5. Quantify uncertainty in the decision

In practice $U(m)$ is unknown. Picking the highest observed performer in a small sample and treating that estimate as an exact optimum rewards luck. Report the paired difference between the frozen recommendation and the incumbent as the primary result. When estimating an optimal reference, separate selection and valuation samples. A finite sample may still select the wrong reference.

Preserve within-project dependence during resampling. Report an interval for the cost difference and show where the conclusion changes as labor rates and useful life vary. If the interval spans zero, state which gains and losses remain plausible. One quarter cannot establish performance on the next generation of systems.

## What the buyer should receive

For the hypothetical case, the decision record can fit on one page.

| Field | Finding |
|---|---|
| Scope | Current versions, routine repairs, maintainer acceptance |
| Observed difference | B saves 250 yuan per quarter on the same workload |
| Sensitive assumption | Review rises by 25 hours against a one-quarter break-even increase of 24 |
| Missing evidence | Persistence across quarters, transfer to new repositories, later regressions |
| Purchase decision | Keep the current evaluation procedure for a one-off quarterly choice |
| Reconsider when | Evaluation costs fall below 250 yuan or evidence supports longer use |

Timing matters. Once the experiment has been paid for, the 300 yuan is sunk. Under the example assumptions the team should use B this quarter. Compare the fee with expected savings again when deciding whether to commission another evaluation.

Return to the function name. The examiner needs a test that accepts alternative correct implementations. The maintainer needs a record of why a patch came back. The buyer needs the time those returns consumed. Linking those records reveals whether fixing one exam question would change a real purchase.

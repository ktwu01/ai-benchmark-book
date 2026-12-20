<!-- book-nav-start -->
[← Prev](10-authoring-and-economics.md) · [Table of Contents](../README.md) · **English** · [简体中文](../book-zh/11-production-flywheels.md) · [Next →](12-human-oversight-and-provenance.md)
<!-- book-nav-end -->

# Chapter 11: Production Eval Flywheels, Trace Lakes, and Local Post-Training

Offline public benchmarks tell you which foundation model won last quarter's press
release; **production evaluation flywheels** determine whether *your* agent system
improves or regresses every Friday. In probabilistic software engineering, deterministic
specifications give way to **Evals as the new PRD**
([Why Braintrust Rebuilt the Database](https://benchmark-radar.org/blog/braintrust-observability-agent/)),
replacing `Problem → Spec → Code → Ship` with `Problem → Eval → Hillclimb → Ship` across
four maturity stages: **Stage 0** (vibes) $\to$**Stage 1** (ad-hoc static scripts)
$\to$**Stage 2** (CI/CD regression gates) $\to$**Stage 3** (continuous production
trace-to-dataset flywheels).

## Closing the Loop: Merged PR Transcripts and Self-Repairing Harnesses

Two complementary architectures turn raw production failures into durable regression
suites:

- **Pairing Merged PRs with Cloud Transcripts (Warp):** Git commit history alone loses the user's initial prompt and mid-session steering. Warp ([Warp on Evals](https://benchmark-radar.org/blog/warp-agent-evals/)) joins merged pull requests with centralized cloud-runner transcripts to recover `{initial_prompt, pinned_pre_work_sha, deterministic_checks + rubric}`, curating a balanced **`10–20` task** internal suite that catches scaffold regressions within hours.
- **Active Trace-to-Fix Sandboxes (Opik):** Open-source platforms such as Comet ML's Apache-2.0 **Opik** (`comet-ml/opik`, **23,673** GitHub stars as of December 2026; [Your Agent Harness Should Repair Itself](https://benchmark-radar.org/blog/akshay-self-repairing-agent-harness/)) wire four layers into one loop: `@opik.track` span capture $\to$ coding-agent root-cause diffing (`Ollie`) $\to$ natural-language regression `TestSuite` assertions $\to$ no-commit `Agent Sandbox` blueprint replay. *(Primary-source caveat: vendor blogs report zero controlled benchmarks on automated root-cause accuracy or judge drift, so human review gates remain mandatory before promoting fixes or test assertions.)*

## Physics of the Trace Lake: Tool Dominance and $O(T^2)$ Context Resending

Production agent traces look nothing like microservice APM logs or single-turn chat
prompts. At scale (`~100,000` spans/sec ingest, `~50 KB` mean span, `~10 MB` mean trace
rising to **tens of GB at `p90`**), **96.7% of spans in Braintrust's production agent
(`Loop`) are tool calls and only 3.3% are LLM calls**. Worse, multi-turn agents resend
their accumulated conversation and tool prefix on every turn. If each span
$t \in \{1,\dots,T\}$ adds $\Delta$ KiB of new payload and resends fraction
$r \in [0,1]$ of prior context, naive flat-span logging grows **quadratically**
(`python3 calculations/calc.py trace-bloat --turns 281 --avg-turn-kb 10 --reuse-ratio 0.882 --pack-overhead 0.10`):

$$B_{\text{naive}}(T) = \sum_{t=1}^{T}\bigl[\Delta + r(t-1)\Delta\bigr] = T\Delta\left(1 + \frac{r(T-1)}{2}\right), \qquad B_{\text{packed}}(T) = (1 + p)\,T\Delta$$

| Spans ($T$) | Unique Payload ($T\Delta$) | Naive Flat Log ($B_{\text{naive}}$) | Write Amplification | Tree-Packed ($p=0.10$) | Structural Compression |
|---:|---:|---:|---:|---:|---:|
| 20 | 0.20 MB | 1.83 MB | 9.38× | 0.21 MB | **8.53×** |
| 100 | 0.98 MB | 43.61 MB | 44.66× | 1.07 MB | **40.60×** |
| 281 | 2.74 MB | 341.59 MB | **124.48×** | 3.02 MB | **113.16×** |
| 500 | 4.88 MB | 1,079.39 MB | **221.06×** | 5.37 MB | **200.96×** |

Across coding-agent traces averaging **281.4 spans/trace** with **88.2% message reuse**
(`2,940.96 MB` raw), naive message deduplication broke forked/compacted subagent replay
and shrank ClickHouse storage only from `637.91 MB` to `279.78 MB`. Combining structural
span-tree **trace packing** (`113.2×` prefix deduplication above) with columnar block
compression shrank Brainstore storage to **`13.52 MB` (`~217×` vendor-reported
end-to-end compression)** and cut full-text search across `3.9M` traces from `9,587 ms`
to `401 ms` (**23.9×**; vendor-reported, awaiting third-party replication). Native
**Harbor / ATIF** plugins further unify Docker-sandboxed offline Terminal-Bench runs
with live production trace lakes.

## Production MCP Telemetry and Small-Model Log Post-Training (PostHog)

Real deployment telemetry from PostHog (`$50M → $100M` ARR in 7 months, `500,000+`
teams; [What PostHog Got Right](https://benchmark-radar.org/blog/posthog-100m-arr/))
reveals three empirical laws that offline leaderboards never surface:

1. **"Humans Watch, Agents Dig":** While AI now authors **58.7%** of PostHog insights, **56.4%** of dashboards, and **45.8%** of A/B experiments (`30%` human-tweaked pre-launch), MCP calls per UI pageview bifurcate sharply: visual judgment stays human (`0.04` on session replay, `0.06` on dashboards), whereas high-volume forensic digging is agent-dominated (**`1.10` on logs**, **`0.61` on error tracking**, **`0.50` on insights**).
2. **Behavioral Tool Fingerprints:** Over 50% of production MCP calls execute raw SQL rather than preset filters—yet **Claude** fires raw SQL immediately and repairs errors on retry (**66% SQL share**), whereas **Codex** queries table schemas and documentation before acting. Trace evaluations must score *tool-recovery efficiency*, not first-call syntax perfection alone.
3. **Domain Log Post-Training Beats Public Leaderboard Giants (`Grad`):** Off-the-shelf open-weight models topping public leaderboards performed barely better than random guessing on PostHog's internal routing and query-difficulty tasks. Post-training **`500M–4B` parameter small models** (`Gradiated` / `Grad`) on a few thousand anonymized production logs **outperformed frontier giants** at a fraction of inference cost and latency while keeping sensitive telemetry in-house (*the IQ-100 veteran specialist beating the IQ-200 outsider*).

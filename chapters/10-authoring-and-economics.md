# Chapter 10: Authoring Frontier Tasks & Evaluation Economics

Most evaluation guides explain how to score existing leaderboards, not how to **author a single frontier task** or navigate the market incentives that warp public rankings. Yet one great Terminal-Bench-caliber task is worth more than a thousand synthetic quiz items.

## Authoring from Trajectories: Find → Cut → Build → Run

The best raw material for frontier tasks sits in your own agent logs (Claude Code, Codex)—where an expert had to intervene after a plausible-looking wrong decision:

1. **Find:** Screen local trajectories for high-value rework: many turns, clear deliverables, and a specific mistake avoidable *using only pre-mistake context* (not missing user specs).
2. **Cut:** Slice the exact segment from just before the mistake to the unsatisfactory output. **Avoid the over-long horizon trap:** if big task $A$ requires sub-stages $B, C, D$ that models fail individually, build $B, C, D$ as standalone tasks first—otherwise signal is sparse and noisy.
3. **Build:** Condense pre-mistake context into a restrained prompt (no hidden hints) plus a starting database and pinned Docker environment.
4. **Run & Read Trajectories:** Test a clean agent repeatedly, attach a passing **oracle**, and **read every trajectory**. Check whether failures reflect real capability gaps, too-narrow verifiers, or leaked hints. *The essence of evaluation engineering is reading trajectories.*

## The Business & Incentives Behind Leaderboards

Once a benchmark shapes funding, launches, or procurement, market dynamics reshape the ruler itself:

| Ecosystem Role | Incentive Structure | Hidden Failure Mode |
|---|---|---|
| **Data Vendors** | Build open benchmark → sell private same-distribution data | Benchmarks optimized to sell pipelines; "one fish, many meals" |
| **Independent Referees** | Annual framework contracts & blind arenas | **DXOMARK trap:** paid "score-assist" subsets or sponsored boards |
| **Procurement Squeezes** | Cutting cost/item (e.g., 2,000+ RMB → 200 RMB) | **200-yuan trap:** loses top experts; gets 70% quality, misses SOTA |
| **Model Labs** | Release-cycle KPIs on public indices | **Benchmaxxing** on flawed boards instead of real-world capability |

## Beyond Verifiable Public Leaderboards

- **Hot public boards are already ground on:** Any popular verifiable leaderboard enters post-training quickly; unpopular ones are often low quality.
- **Closed-loop proprietary environments are the moat:** As base model capabilities commoditize, competitive advantage shifts to owning the real-world scene where you control task generation, execution, verification, and failure-case feedback—avoiding opaque vendor data whose filtering and synthetic mixing you cannot audit.
- **Internal frontier evals need OOD + human judgment:** Stay ahead of public leaderboards with out-of-distribution workflows and expert human taste where automated verifiers still fall short.

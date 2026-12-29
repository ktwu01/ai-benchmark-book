<!-- book-nav-start -->
[← 上一章](04-sample-size-and-power.md) · [目录](../docs/zh-CN/README.md) · [English](../chapters/05-stochasticity-and-cost.md) · **简体中文** · [下一章 →](06-saturation-and-half-life.md)
<!-- book-nav-end -->

# 第 5 章：随机性、pass@k 与 pass^k，以及成本—延迟前沿

大语言模型的输出来自随机采样。测试时推理智能体（test-time reasoning agents）还可以把额外的推理 token、工具重试和子智能体交接转化为更高的榜单分数。只用一次温度为 0 的调用评测模型，既看不到它在**外部验证器辅助下的能力上限**，也看不到它在**无辅助自主运行时的可靠性问题**。

## 潜在能力上限（`pass@k`）与自主运行可靠性（`pass^k`）

对同一项任务独立采样 $n$ 条轨迹（rollouts），其中 $c$ 次成功（单次经验通过率为 $p = c/n$）。生产环境的智能体评测常用以下两个指标（参见 [15 Agent Eval Techniques](https://benchmark-radar.org/blog/akshay-agent-eval-techniques/)），它们回答两个不同的部署问题：

- **`pass@k`（验证器辅助下的能力上限）：** $k$ 次独立采样中*至少一次*成功的概率的无偏估计量（Chen 等人，2021）：
  $$\text{pass@}k = 1 - \frac{\binom{n-c}{k}}{\binom{n}{k}}$$

  只有当运行时存在自动判定器（oracle）或低成本验证器（如编译器、单元测试套件、Lean 4 形式化内核），能够筛掉其余 $k - 1$ 次失败尝试时，`pass@k` 衡量的上限才有实际意义。

- **`pass^k`（自主运行的一致性与可靠性）：** 连续 $k$ 次独立运行（或一条包含 $k$ 个串行步骤的工作流）*全部*成功的概率：
  $$\text{pass}^k = p^k$$

  客户服务、生产数据库迁移和金融交易执行等场景的表现由 `pass^k` 决定。在这些场景中，副作用一旦提交，运行时没有判定器能在事故发生前拦截。

以单次运行准确率为 50% 的智能体为例（$n=16, c=8$；可通过 `python3 calculations/calc.py passk --n 16 --c 8 --k 4` 复现）：

| 采样预算（$k$） | `pass@k`（$k$ 次中 ≥1 次通过） | `pass^k`（$k$ 次全部通过） | 含义 |
|---:|---:|---:|---|
| 1 | 50.0% | 50.00% | 单次采样基线 |
| 2 | 76.7% | 25.00% | 二选一择优（Best-of-2）提高 +26.7 个百分点；连续两次都成功的概率降为一半 |
| 4 | 96.2% | 6.25% | 配合单元测试接近满分；在没有校验的四步工作流中，16 次有 15 次失败 |
| 8 | 100.0% | 0.39% | 在 `pass@8` 上显示为已解决；在没有验证器的生产环境中失败率为 99.61% |

> **算力对等原则（Compute-Parity Rule）：** 除非按总推理算力成本归一化，否则不应把单次推理模型的 `pass@1` 与 `best-of-16`、多数投票（`cons@64`）或不限次数重试的成绩直接排名比较。

## 协议混杂因子：Token 消耗、美元成本与挂钟时间

John Yang 在斯坦福 CS329Z 课程中指出（[What Makes an Agent Benchmark Good?](https://benchmark-radar.org/blog/stanford-cs329z-benchmark-design/)）：*“评测协议中没有固定的自由度，就是打榜者会调到最大的变量。”* 以下三类预算混杂因子常导致智能体榜单失真：

1. **步数上限（Step Caps）与美元上限（Dollar Caps）：** 把评测限制为最多 100 个交互轮次，会让每百万 token 价格仅为 `$0.15/1M` 的小模型，与每轮消耗 160K 思考 token 的前沿推理模型使用相同的预算。反过来，如果只设固定的 `$5.00` 上限，测得的结果混合了厂商的 API 定价和模型能力。评测应同时公布 token/轮次效率曲线和美元成本曲线。
2. **长时程任务的开销：** Mercor 发布的 **OWE-Bench** 包含 **26** 项开放式工程任务，覆盖软件工程、物理建模和 GPU 内核优化，单个任务运行 **4–18 小时**（详见 [Big Bench Theory](https://benchmark-radar.org/blog/big-bench-theory/)）。在该 benchmark 上，`Claude Fable 5.2` 平均每个任务消耗 **2.11 亿（211 million）token（约 `$105`/任务）**，`GPT-6 Astra` 的平均成本为 **`$234`/任务**。如果只报告 81% 与 78% 的准确率，不报告每题 `$100–$234` 的成本，就会掩盖两者约 2.2 倍的成本差异。
3. **停止信号与外部等待时间：** 评测协议应规定智能体如何结束任务（显式调用 `submit` 工具，或超时截断），并规定等待代码编译、Slurm 集群排队或外部测试运行器返回结果的挂钟时间是否计入智能体的执行时间预算。

## 生产环境脚手架中成本、准确率与延迟的权衡

公开榜单通常不考虑延迟，只追求最高准确率。实际生产工程需要在一个**三维帕累托曲面（正确率 × Token 成本 × 人类等待延迟）**上权衡。Warp 团队用已合并的 PR 和云端会话记录构建了内部生产 benchmark（[Warp on Evals](https://benchmark-radar.org/blog/warp-agent-evals/)），发现了两项与常见预期不同的脚手架权衡，静态公开榜单无法反映这些权衡：

- **自我内省（Self-Introspection）与干净上下文对抗式审查（Clean-Context Adversarial Review）：** 在 **7** 项高难度代码仓任务上（每项 $\times$ 2 次重复运行），另加一个使用干净上下文的独立对抗审查智能体后，由于需要重复加载代码仓上下文并进行多轮审查，**token 总开销增加了一倍以上**。让主智能体对自己生成的 diff 做一轮专门的自我内省检查，成本**不到前者的 50%**，缺陷拦截准确率与前者相当。
- **子智能体代码检索委派（Subagent Search Delegation）：** 把代码库搜索交给一个轻量子智能体（`GPT-5.6 Luna`）后，任务最终准确率提高，美元 token 总成本下降。但智能体之间的上下文交接使中位挂钟延迟增加到原来的 **2.3×**，从 `2m 30s` 增加到 `5m 50s`。

每份 benchmark 评测报告都应绘制准确率与对数美元/token 成本的前沿曲线，并附 95% Wilson 置信带；同时报告 $p50$ 和 $p95$ 挂钟延迟，并把所有超时运行计为**失败（failures）**，不从分母中剔除。

## 参与本书

- 如果你在为 benchmark 寻找资助，或者想资助 benchmark 研究，可以查看 [fundbenchmarks.com](https://fundbenchmarks.com)。网站列出需要资助的 benchmark 项目和公开的资助计划。
- 如果你的 benchmark 在招募合作者、任务作者或审稿人，或者你想作为作者参与一个 benchmark，可以查看 [benchmarkcoauthors.com](https://benchmarkcoauthors.com)。网站列出各项目的署名条件、报酬和截止日期。
- 两个网站由本书作者维护。每条记录来自公开信息并附有来源链接，读者可以逐条核实。
- 如果你觉得本书有什么问题，请提交 [Issue](https://github.com/ktwu01/ai-benchmark-book/issues) 或 [PR](https://github.com/ktwu01/ai-benchmark-book/pulls)，我们会据此修改，让本书更加完善。

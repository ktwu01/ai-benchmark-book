<!-- book-nav-start -->
[← 上一章](10-authoring-and-economics.md) · [目录](../docs/zh-CN/README.md) · [English](../chapters/11-production-flywheels.md) · **简体中文** · [下一章 →](12-human-oversight-and-provenance.md)
<!-- book-nav-end -->

# 第 11 章：生产级评测飞轮、轨迹湖与私有后训练

离线公开 benchmark 能说明哪家基础模型在上个季度的发布宣传中领先。**生产评测飞轮**（production eval flywheel）回答另一个问题：*你的* Agent 系统在每次周五上线后变好了还是变差了。在概率化软件工程中，确定性需求文档的作用下降，**评测即新一代 PRD（Evals as the new PRD）**（[Why Braintrust Rebuilt the Database](https://benchmark-radar.org/blog/braintrust-observability-agent/)）成为核心做法。它把传统流程 `问题 → 规约 → 代码 → 上线` 替换为 `问题 → 评测 → 爬山迭代 → 上线`，并分为四个成熟度阶段：**Stage 0**（凭主观感受判断）$\to$ **Stage 1**（临时静态脚本）$\to$ **Stage 2**（CI/CD 回归门禁）$\to$ **Stage 3**（持续把生产轨迹转化为数据集的闭环）。

## 闭环实现：已合并 PR 的会话记录与自修复评测外壳

以下两种互补的工程架构可以把生产环境中的故障转化为长期保留的回归测试套件：

- **已合并 PR 与云端会话记录配对（Warp）：** 只看 Git 提交历史，会丢失用户的初始提示词和会话中途的纠正指令。Warp（[Warp on Evals](https://benchmark-radar.org/blog/warp-agent-evals/)）把已合并的 Pull Request 与集中式云端执行器的会话记录关联起来，还原 `{initial_prompt, pinned_pre_work_sha, deterministic_checks + rubric}`。Warp 用这些记录整理出一套任务类型均衡的内部评测集，规模为 `10–20` 道任务，可在数小时内发现脚手架回归。
- **主动式“轨迹到修复”沙箱（Opik）：** **Opik** 是 Comet ML 旗下的 Apache-2.0 开源平台（`comet-ml/opik`，截至 2026 年 12 月有 **23,673** 个 GitHub Star；参见 [Your Agent Harness Should Repair Itself](https://benchmark-radar.org/blog/akshay-self-repairing-agent-harness/)）。这类系统把四个环节串成一个闭环：用 `@opik.track` 采集调用片段（span）$\to$ 由编程 Agent（`Ollie`）比较差异并定位根因 $\to$ 生成自然语言回归 `TestSuite` 断言 $\to$ 在免代码提交的 `Agent Sandbox` 中按蓝图重放。（一手文献说明：相关厂商博客尚未发布自动根因定位准确率或裁判漂移的受控对比 benchmark 数据。因此，修复补丁或测试断言合入主干之前，仍需人工审核。）

## 轨迹湖的数据特征：工具调用占多数与 $O(T^2)$ 上下文重发

生产环境中的 Agent 轨迹与传统微服务 APM 日志、单轮对话提示词有明显差别。在大规模吞吐下，写入速率约为 `~100,000` spans/秒，平均每条 span `~50 KB`，平均每条轨迹 `~10 MB`，`p90` 分位的轨迹达到数十 GB。**Braintrust 的生产 Agent（`Loop`）中，96.7% 的 span 是工具调用，3.3% 是 LLM 调用**。此外，多轮 Agent 每一轮都会重发累积的历史对话和工具前缀。设第 $t \in \{1,\dots,T\}$ 个 span 新增 $\Delta$ KiB 净载荷，并重发比例为 $r \in [0,1]$ 的历史前缀上下文，则朴素扁平日志的存储量按**二次方（$O(T^2)$）增长**（`python3 calculations/calc.py trace-bloat --turns 281 --avg-turn-kb 10 --reuse-ratio 0.882 --pack-overhead 0.10`）：

$$B_{\text{naive}}(T) = \sum_{t=1}^{T}\bigl[\Delta + r(t-1)\Delta\bigr] = T\Delta\left(1 + \frac{r(T-1)}{2}\right), \qquad B_{\text{packed}}(T) = (1 + p)\,T\Delta$$

| 调用片段数 ($T$) | 唯一净载荷 ($T\Delta$) | 朴素扁平日志 ($B_{\text{naive}}$) | 写放大倍数 | 树状轨迹打包 ($p=0.10$) | 结构化压缩比 |
|---:|---:|---:|---:|---:|---:|
| 20 | 0.20 MB | 1.83 MB | 9.38× | 0.21 MB | **8.53×** |
| 100 | 0.98 MB | 43.61 MB | 44.66× | 1.07 MB | **40.60×** |
| 281 | 2.74 MB | 341.59 MB | **124.48×** | 3.02 MB | **113.16×** |
| 500 | 4.88 MB | 1,079.39 MB | **221.06×** | 5.37 MB | **200.96×** |

在一个真实的编程 Agent 轨迹集上（原始体积 `2,940.96 MB`，平均每条轨迹 **281.4 个 span**，消息复用率 **88.2%**），朴素的消息级去重有两个问题。第一，它会破坏分叉（forked）子 Agent 和上下文压缩后子 Agent 的状态重放。第二，它只能把 ClickHouse 存储从 `637.91 MB` 减到 `279.78 MB`。把结构化 span 树的**轨迹打包**（即上表中 `113.2×` 的前缀去重）与列式块压缩结合后，Brainstore 存储降到 **`13.52 MB`**（厂商报告的端到端压缩比为 `~217×`）。覆盖 `3.9M` 条轨迹的全文检索延迟从 `9,587 ms` 降到 `401 ms`，速度提高 **23.9×**。以上均为厂商报告的数据，尚无第三方独立复现。另外，原生的 **Harbor / ATIF** 插件把在 Docker 沙箱中运行的离线 Terminal-Bench 评测与线上生产轨迹湖接入同一套系统。

## 生产环境 MCP 遥测与基于日志的小模型后训练（PostHog）

PostHog 的线上部署遥测数据（7 个月内 ARR 从 `$50M → $100M`，服务 `500,000+` 个团队；参见 [What PostHog Got Right](https://benchmark-radar.org/blog/posthog-100m-arr/)）给出了三条离线排行榜反映不出的实证规律：

1. **“人类负责看，Agent 负责挖”（"Humans Watch, Agents Dig"）：** PostHog 平台上已有 **58.7%** 的数据洞察（insights）、**56.4%** 的仪表盘和 **45.8%** 的 A/B 实验由 AI 创建，其中 `30%` 在上线前经过人工修改。但按每单位 UI 页面浏览量计算，各功能的 MCP 工具调用率差别很大。依赖视觉和审美判断的功能以人类使用为主（会话回放为 `0.04`，仪表盘为 `0.06`）。高频的排障查询以 Agent 使用为主（日志查询为 **`1.10`**，错误追踪为 `0.61`，数据洞察为 `0.50`）。
2. **工具调用的行为特征：** 超过 50% 的生产环境 MCP 调用直接执行原生 SQL，没有使用预设筛选器。不同模型的调用方式差别明显。**Claude** 倾向于直接执行原生 SQL，报错后在重试中修正，SQL 占比为 **66%**。**Codex** 先查询数据表结构（schema）和文档，再执行查询。因此，轨迹评测除了检查首次调用的语法是否正确，还应考核*工具报错后的恢复效率*。
3. **基于领域日志的私有后训练优于公开榜单上的大模型（`Grad`）：** 在公开排行榜上排名靠前的现成开源权重模型，在 PostHog 内部的任务路由和查询难度评估上只比随机猜测略好。用数千条脱敏生产日志对 **`500M–4B` 参数的小模型**（`Gradiated` / `Grad`）做私有后训练后，其准确率**超过前沿大模型**，推理成本和延迟只有前沿大模型的一小部分，敏感遥测数据也不需要离开内网。原文把这一结果比作“IQ-100 的资深专家胜过 IQ-200 的外行”。

## 参与本书

- 如果你在为 benchmark 寻找资助，或者想资助 benchmark 研究，可以查看 [fundbenchmarks.com](https://fundbenchmarks.com)。网站列出需要资助的 benchmark 项目和公开的资助计划。
- 如果你的 benchmark 在招募合作者、任务作者或审稿人，或者你想作为作者参与一个 benchmark，可以查看 [benchmarkcoauthors.com](https://benchmarkcoauthors.com)。网站列出各项目的署名条件、报酬和截止日期。
- 两个网站由本书作者维护。每条记录来自公开信息并附有来源链接，读者可以逐条核实。
- 如果你觉得本书有什么问题，请提交 [Issue](https://github.com/ktwu01/ai-benchmark-book/issues) 或 [PR](https://github.com/ktwu01/ai-benchmark-book/pulls)，我们会据此修改，让本书更加完善。

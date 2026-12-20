<!-- book-nav-start -->
[← 上一章](10-authoring-and-economics.md) · [目录](../docs/zh-CN/README.md) · [English](../chapters/11-production-flywheels.md) · **简体中文** · [下一章 →](12-human-oversight-and-provenance.md)
<!-- book-nav-end -->

# 第 11 章：生产级评测飞轮、轨迹湖与私有后训练

离线公开 benchmark 只能告诉你哪家基础模型赢下了上个季度的新闻稿；而**生产级评测飞轮**则决定*你的* Agent 系统在每个周五上线后究竟是在进化还是在退化。在概率化软件工程时代，确定性的需求文档退居幕后，**评测即新一代 PRD（Evals as the new PRD）**（[Why Braintrust Rebuilt the Database](https://benchmark-radar.org/blog/braintrust-observability-agent/)）成为核心范式——将传统的 `问题 → 规约 → 代码 → 上线` 替换为 `问题 → 评测 → 爬山迭代 → 上线`，并跨越四个成熟度阶段：**Stage 0**（凭体感盲测）$\to$ **Stage 1**（临时静态脚本）$\to$ **Stage 2**（CI/CD 回归门禁）$\to$ **Stage 3**（持续将生产轨迹转化为数据集的闭环飞轮）。

## 跑通闭环：已合并 PR 会话记录与自修复评测外壳

两种互补的工程架构可将原始生产故障转化为持久的回归测试套件：

- **将已合并 PR 与云端会话记录配对（Warp）：** 单靠 Git 提交历史会丢失用户的初始提示词以及会话中途的纠偏指令。Warp（[Warp on Evals](https://benchmark-radar.org/blog/warp-agent-evals/)）将已合并的 Pull Request 与集中式云端执行器会话记录关联起来，完整还原 `{initial_prompt, pinned_pre_work_sha, deterministic_checks + rubric}`，由此精选出一套均衡的 **`10–20` 道任务**内部评测集，在数小时内即可捕获脚手架回归。
- **主动式“轨迹到修复”沙箱（Opik）：** 以 Comet ML 旗下 Apache-2.0 开源平台 **Opik**（`comet-ml/opik`，截至 2026 年 12 月获 **23,673** 颗 GitHub Star；参见 [Your Agent Harness Should Repair Itself](https://benchmark-radar.org/blog/akshay-self-repairing-agent-harness/)）为代表的系统将四层能力串联进同一闭环：`@opik.track` 调用片段（span）采集 $\to$ 编程 Agent 根因差异定位（`Ollie`）$\to$ 自然语言回归 `TestSuite` 断言生成 $\to$ 免代码提交的 `Agent Sandbox` 蓝图重放。*（一手文献警示：相关厂商博客尚未公布关于自动根因定位准确率或裁判漂移的受控对比 benchmark 数据，因此在将修复补丁或测试断言晋升至主干前，人工审核门禁仍然不可或缺。）*

## 轨迹湖的物理定律：工具调用主导与 $O(T^2)$ 上下文重发

生产环境中的 Agent 轨迹与传统微服务 APM 日志或单轮对话提示词截然不同。在大规模吞吐下（约 `~100,000` spans/秒写入、平均每条 span `~50 KB`、平均每条轨迹 `~10 MB`，而在 `p90` 分位更飙升至**数十 GB**），**Braintrust 生产级 Agent（`Loop`）中有 96.7% 的 span 是工具调用，仅有 3.3% 是 LLM 调用**。更严峻的是，多轮 Agent 在每一轮都会重发累积的历史对话与工具前缀。若第 $t \in \{1,\dots,T\}$ 个 span 新增 $\Delta$ KiB 净载荷，并重发比例为 $r \in [0,1]$ 的历史前缀上下文，则朴素扁平日志的存储体积呈**二次方级（$O(T^2)$）膨胀**（`python3 calculations/calc.py trace-bloat --turns 281 --avg-turn-kb 10 --reuse-ratio 0.882 --pack-overhead 0.10`）：

$$B_{\text{naive}}(T) = \sum_{t=1}^{T}\bigl[\Delta + r(t-1)\Delta\bigr] = T\Delta\left(1 + \frac{r(T-1)}{2}\right), \qquad B_{\text{packed}}(T) = (1 + p)\,T\Delta$$

| 调用片段数 ($T$) | 唯一净载荷 ($T\Delta$) | 朴素扁平日志 ($B_{\text{naive}}$) | 写放大倍数 | 树状轨迹打包 ($p=0.10$) | 结构化压缩比 |
|---:|---:|---:|---:|---:|---:|
| 20 | 0.20 MB | 1.83 MB | 9.38× | 0.21 MB | **8.53×** |
| 100 | 0.98 MB | 43.61 MB | 44.66× | 1.07 MB | **40.60×** |
| 281 | 2.74 MB | 341.59 MB | **124.48×** | 3.02 MB | **113.16×** |
| 500 | 4.88 MB | 1,079.39 MB | **221.06×** | 5.37 MB | **200.96×** |

在平均每条轨迹包含 **281.4 个 span**、消息复用率高达 **88.2%** 的真实编程 Agent 轨迹集（原始体积 `2,940.96 MB`）上，朴素的消息级去重不仅会破坏分叉（forked）或上下文压缩后子 Agent 的状态重放，而且只能将 ClickHouse 存储从 `637.91 MB` 缩减至 `279.78 MB`。而将结构化 span 树**轨迹打包**（即上表 `113.2×` 的前缀去重）与列式块压缩相结合，可将 Brainstore 存储一举压缩至 **`13.52 MB`（厂商报告端到端压缩比达 `~217×`）**，并将横跨 `3.9M` 条轨迹的全文检索延迟从 `9,587 ms` 降至 `401 ms`（提速 **23.9×**；系厂商报告数据，有待第三方独立复现）。此外，原生的 **Harbor / ATIF** 插件进一步将 Docker 沙箱化的离线 Terminal-Bench 评测运行与线上生产轨迹湖打通统一。

## 生产环境 MCP 遥测与小模型日志后训练（PostHog）

来自 PostHog 的真实线上部署遥测数据（7 个月内 ARR 从 `$50M → $100M` 翻倍，服务 `500,000+` 团队；参见 [What PostHog Got Right](https://benchmark-radar.org/blog/posthog-100m-arr/)）揭示了离线排行榜永远无法浮现的三条实证定律：

1. **“人类负责看，Agent 负责挖”（"Humans Watch, Agents Dig"）：** 尽管目前 PostHog 平台上已有 **58.7%** 的数据洞察（insights）、**56.4%** 的仪表盘以及 **45.8%** 的 A/B 实验由 AI 创建（其中 `30%` 在上线前经过人工微调），但每单位 UI 页面浏览量对应的 MCP 工具调用率呈现出鲜明的两极分化：视觉与审美判断仍由人类主导（会话回放仅为 `0.04`，仪表盘为 `0.06`），而高吞吐的法证式深挖排障则完全由 Agent 主导（**日志查询高达 `1.10`**、**错误追踪达 `0.61`**、**数据洞察达 `0.50`**）。
2. **工具调用的行为指纹：** 超过 50% 的生产环境 MCP 调用直接执行原生 SQL 而非预设筛选器——然而不同模型的行为指纹迥异：**Claude** 倾向于立即发射原生 SQL 并在报错重试中即时修复（**SQL 占比达 66%**），而 **Codex** 则会先查询数据表结构（schema）与文档再谨慎出手。因此，轨迹评测必须考核*工具报错后的恢复效率*，而非仅看首次调用的语法完美度。
3. **领域日志私有后训练击败公开榜单巨无霸（`Grad`）：** 在公开排行榜上名列前茅的现成开源权重模型，在 PostHog 内部的任务路由与查询难度评估上表现仅略好于随机猜测。反之，使用数千条脱敏生产日志对 **`500M–4B` 参数规模的小模型**（`Gradiated` / `Grad`）进行私有后训练，不仅在准确率上**正面击败前沿巨无霸模型**，还将推理成本与延迟降低了数个数量级，同时确保敏感遥测数据完全不出内网（*恰如智商 IQ-100 的老练业务专家完胜智商 IQ-200 的局外通才*）。

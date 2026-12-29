<!-- book-nav-start -->
[← 上一章](11-production-flywheels.md) · [目录](../docs/zh-CN/README.md) · [English](../chapters/12-human-oversight-and-provenance.md) · **简体中文** · [下一章 →](13-design-checklist.md)
<!-- book-nav-end -->

# 第 12 章：可扩展监督、溯源审计与人类理解力

自主 Agent 可以在数小时的运行中产出数千行代码补丁、形式化数学证明或完整的科研手稿。此时，评测工程面临一种比准确率低更深层的失效模式：**生成能力与人类理解力之间的差距**。当 AI 产出的速度和复杂度超出人类验证构建产物、审计来源归属的能力时，benchmark 高分反而会加快人类失去对系统实际运行的控制。

## 度量“生成—验证差距”与防低质输出的可读性（Anti-Slop Legibility）

在 *Preserving Human Understanding in the Age of Superintelligence*（Kai Chen 与 OpenAI，2026 年 12 月；参见 [Benchmark Radar 双语精校版](https://benchmark-radar.org/blog/preserving-human-understanding/)）中，对齐研究者指出：要防止组织退化为*“被悉心供养的依附者”*，就需要把**人类可理解性作为 benchmark 中显式计分的核心目标**。新一代可扩展监督 benchmark 应量化以下五项能力：

1. **弱监督可验证性（Weaker-Supervision Verification）：** 在固定的时间预算内，受限的人类审阅者或能力更弱的监督模型，能否准确区分系统输出中的正确解法与隐蔽漏洞？
2. **可读性与低质输出惩罚（Legibility & Anti-Slop Penalization）：** 只按结果通过率训练的模型，常会输出冗长、防御性的低质代码和套话（slop），例如冗余抽象层、静默兜底分支和大段看似合理但缺少实际内容的论述。这些内容会掩盖深层缺陷。评分量表应惩罚由此产生的验证成本：两份补丁都通过测试时，人类代码审查耗时较短的一份得分更高。
3. **透明的测试时计算：** 多 Agent 协商过程和思维链轨迹应忠实且可检查。评测需要检查其中是否出现外人无法理解的私有用语，或带有欺骗性的事后合理化解释。
4. **内部表征偏差监测：** 把行为层面的黑盒测试与可解释性探针结合，实时检测模型内部表征与其文字解释之间的不一致。
5. **节奏门禁与可问责的安全论证（Safety Cases）：** 在 AI 辅助研发的全过程中持续追踪人类理解度的定量指标。技术评测应与**人工撰写的安全论证报告**绑定。报告由具名业务负责人签署，写明受限运行边界、沙箱隔离范围和事故问责机制。

## 溯源记录的缺失：Git 没有记录什么

学术出版机构、监管部门和 benchmark 维护者越来越多地通过审计 Git 代码仓，核实哪些代码、证明或评测任务由人类完成，哪些由 AI Agent 完成。在 **What Git Does Not Record: Provenance Legibility in Two AI-Assisted Research Repositories**（Wu、Huang 与 Geng，2026，[arXiv:2610.28655](https://arxiv.org/abs/2610.28655)）中，研究者对两个由单名研究者维护的科研代码仓（分别有 **466** 次和 **103** 次提交）做了实证审计。他们比较了*规约型痕迹*（不断覆盖旧状态的常驻规则文件）和*叙事型痕迹*（按事件顺序记录的 Agent 工作笔记），发现了三类溯源失效：

- **“原样采纳 / 未修改”无法区分：** Git 快照只记录采纳后的文件系统最终状态。人类原样采纳的一段 AI 生成函数，与人类自己编写的同一段函数，会产生相同的目录树对象（tree blob）和相同的 `git blame` 行归属。因此，从源代码中看不出哪些判断来自人类、哪些来自 AI。
- **提交尾注的灵敏度低（召回率为 `2.6%`）：** 自动化溯源扫描工具主要依赖 `Co-Authored-By` 提交尾注（commit trailers）。在直接修改 Agent 自身叙事工作笔记的 **39** 次提交中，**只有 1 次带有该尾注，灵敏度为 `2.6%`（`1/39`）**。在没有任何策略变更的情况下，全仓的尾注比例在不同周之间变化很大。
- **看似精确但缺乏依据的审计结论：** 只统计提交尾注频率或代码行 diff，得到的“AI 参与度百分比”可以精确到小数点后几位，但缺乏经验依据。

## 监督召回率与残余静默伪证书的数学模型

本节把第 8 章的规约归属问题（`VeriBench`）与不完美的人工或自动化溯源 / 规约审计放在一起建模（`python3 calculations/calc.py spec-gap --self-pass 1.00 --omit-rate 0.255 --oversight-recall 0.026`）。设某 Agent 在自拟测试或自拟定理上的通过比例为 $p_{\text{self}}$，但在比例为 $\delta_{\text{omit}}$ 的任务上遗漏了必需的规约条款。这些遗漏条款的任务满足完整参考规约的条件概率为 $p_{\text{omit}}$，默认为 `0`。此时，真实参考规约通过率为 $p_{\text{ref}} = p_{\text{self}}(1 - \delta_{\text{omit}}) + p_{\text{omit}}\delta_{\text{omit}}$，表观分数的虚高幅度为 $\Delta_{\text{spec}} = p_{\text{self}} - p_{\text{ref}}$。设监督审计对遗漏的检测召回率为 $r_{\text{audit}} \in [0, 1]$。**残余静默伪证书率**指违反了未声明的核心需求、却仍被标记为“已验证”并交付的运行所占的比例，其计算公式为：

$$R_{\text{silent}} = p_{\text{self}}\,\delta_{\text{omit}}(1 - p_{\text{omit}})(1 - r_{\text{audit}})$$

| 监督审计机制（以 `GPT-6 Astra` VeriBench 为基线：$p_{\text{self}}=100\%, \delta_{\text{omit}}=25.5\%$） | 审计召回率 ($r_{\text{audit}}$) | 真实参考通过率 ($p_{\text{ref}}$) | 原始规约虚高 ($\Delta_{\text{spec}}$) | 残余静默伪证书率 ($R_{\text{silent}}$) |
|---|---:|---:|---:|---:|
| 未经审计的自拟 Lean 定理 / 单元测试 | 0.0% | 74.5% | +25.5 pp | **25.50%**（每 4 题中有 1 题） |
| Git `Co-Authored-By` 尾注溯源扫描（`1/39`） | 2.6% | 74.5% | +25.5 pp | **24.84%**（与未审计几乎相同） |
| 粗略的人工 PR diff 审查 | 50.0% | 74.5% | +25.5 pp | **12.75%** |
| 独立规约归属 + 变异测试（mutation testing） | 90.0% | 74.5% | +25.5 pp | **2.55%** |

> **溯源与监督工程规则：** 不要只凭 Git 提交尾注推断 AI 溯源归属，也不要让负责实现代码的 Agent 掌控验收规约（规约归属）。应维护**仅追加（append-only）的会话证据账本**，对提示词、模型 ID、工具轨迹和人工采纳后的 diff 计算哈希并保存。同时应配备**由人工或红队独立编写的变异测试**，其审计召回率经校准满足 $r_{\text{audit}} \ge 0.90$。

## 参与本书

- 如果你在为 benchmark 寻找资助，或者想资助 benchmark 研究，可以查看 [fundbenchmarks.com](https://fundbenchmarks.com)。网站列出需要资助的 benchmark 项目和公开的资助计划。
- 如果你的 benchmark 在招募合作者、任务作者或审稿人，或者你想作为作者参与一个 benchmark，可以查看 [benchmarkcoauthors.com](https://benchmarkcoauthors.com)。网站列出各项目的署名条件、报酬和截止日期。
- 两个网站由本书作者维护。每条记录来自公开信息并附有来源链接，读者可以逐条核实。
- 如果你觉得本书有什么问题，请提交 [Issue](https://github.com/ktwu01/ai-benchmark-book/issues) 或 [PR](https://github.com/ktwu01/ai-benchmark-book/pulls)，我们会据此修改，让本书更加完善。

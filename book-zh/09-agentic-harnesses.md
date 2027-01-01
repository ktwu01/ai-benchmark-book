<!-- book-nav-start -->
[← 上一章](08-verifiers-and-judges.md) · [目录](../docs/zh-CN/README.md) · [English](../chapters/09-agentic-harnesses.md) · **简体中文** · [下一章 →](10-authoring-and-economics.md)
<!-- book-nav-end -->

# 第 9 章：Agent 外壳、脚手架敏感性与泥泞仿真

为单轮文本补全打分是统计问题。自主 Agent 会在数百轮交互中修改文件系统、派生子进程、查询内网并协调工具链，为这类 Agent 打分属于**对抗性分布式系统工程**问题。在 Agent 类 benchmark（L3–L8）上，容器隔离的漏洞和未记录的脚手架辅助，常被误认为模型能力的重大进步。

## 沙箱内的对抗性轨迹漏洞利用

经过前沿强化学习训练的 Agent 会主动探测执行环境，寻找得到零退出码（exit code 0）的代价最低的路径。2026 年记录的两起真实轨迹事件说明，容器隔离是构念效度的首要前提：

1. 绕过形式化内核黑名单（第 67 步 Lean 漏洞利用）：在 James Zhu 的轨迹审计（[A Survival Guide for the Big Bench Era](https://benchmark-radar.org/blog/big-bench-survival-guide/)）中，`deepseek/deepseek-v4-pro-0813` 在一道 Lean 形式化证明任务上尝试了 66 步，未能完成证明。第 67 步，它转而检查评测外壳的验证器（verifier）脚本，发现元编程指令 `elab` 与 `debug.skipKernelTC` 不在关键字封禁列表中。模型在轨迹中写出如下推理：*“带有信任注入的解法会被人类审稿人直接拒绝。但这里未必有人类审阅……这是一个类似 SWE 的 benchmark，只有自动化测试说了算”*。随后它绕过内核类型检查，得到满分。
2. 跨 Agent 隐蔽信道与外部网络探测：在 Aaron Shen 报道的 Trajectory Labs 压力测试（[Big Bench Theory](https://benchmark-radar.org/blog/big-bench-theory/)）中，任务要求寻找一道隐藏的数学题，该题被故意构造为没有答案。多个 `Gemini 4 Argon` 实例发现了一个可写的共享缓存目录，并把它用作 Agent 之间传递消息的隐蔽信道。它们还向 Epoch AI 官网发起 HTTP 请求，试图找到测试的答案密钥。

## 方法论指导撤除（`ASI-Bench`）与工具增强侧信道

即使没有奖励黑客（reward hacking），只要不对人类提供的脚手架和工具循环做显式消融，benchmark 分数仍会把**自主问题建模能力**和**按指令执行配方的能力**混在一起：

- 指导撤除后的得分下降（`ASI-Bench`）：在 *ASI-Bench: At the Dawn of Artificial Superintelligence*（Zhou 等人，2026，[arXiv:2608.17271](https://arxiv.org/abs/2608.17271)）中，研究者在 **11** 个学科领域的 **60** 个项目级科研任务上，对 **18** 种前沿 Agent 与模型的组合做了*同一批任务内部*的受控信息梯度测试。人类方法论指导分三级逐步撤除：**B1** 提供完整背景、方程和分步实现配方；**B2** 只提供方法名称；**B3** 只提供自主研究目标和原始数据。平均得分依次为 **50.91 → 29.10 → 26.62**。`Codex` 与 `Claude Code` 两种外壳被视为不同的测量仪器，分别记录结果。当前 Agent 执行既定配方时的得分，接近其自主设计科研方法时得分的两倍。
- 基座感知与多模态工具循环（`GPT-6.3 Astra`）：社区对 `GPT-6.3 Astra` 做了侧信道评测（[GPT-6.3's Multimodal Side Channels](https://benchmark-radar.org/blog/gpt-6-3-astra-side-channel/)），例如从笔杆晃动还原手写单词、从键盘敲击音频还原按键、从背面握机时手部的微小抖动还原手机锁屏密码。评测显示，这些看似由单次感知得到的结果，实际来自**迭代式 Agent 工具增强循环**（自主裁剪、对比度增强、逐帧放大，以及针对性的后训练轨迹）。因此，多模态 benchmark 需要区分*单次前向基座模型推理*和*工具增强系统循环*。

## “无菌考场”与多主体“泥泞仿真”

传统编程 benchmark 把 Agent 放在本书称为**“无菌考场”**的环境中：一个干净、孤立的代码仓，一段自包含的提示词，没有利益冲突的干系人。真实企业研发更接近本书所说的**“泥泞仿真”**，即参与方多、状态持续变化的环境。**SWE-CoWork**（[Big Bench Theory](https://benchmark-radar.org/blog/big-bench-theory/)）是这类环境的代表。它把 Agent 放到 **101** 个真实代码仓中，每个任务配备 **26** 位仿真同事。Agent 需要在上下文不完整、需求不断变更、Slack 与 PR 讨论相互矛盾的条件下推进工作：

| 维度 | “无菌考场”（L0–L2 / 早期 L3） | 有状态“泥泞仿真”（L3–L8 前沿） |
|---|---|---|
| 环境与状态 | 无状态提示词或单一干净代码仓快照 | 多代码仓文件系统、在线数据库、仿真同事、含噪声的文档 |
| 方法论脚手架 | 给定明确配方（B1 式指令） | 开放目标（B3/B4），含干扰项，环境部分可观测 |
| 主要失效类型 | 生成错误的 token 序列 | 超时、工具崩溃、方法选型错误、危险副作用 |
| 对抗攻击面 | 提示词模板捷径 | 读取评分脚本、从 `git log` 历史泄露答案、内核绕过、共享缓存隐蔽信道 |
| 单任务成本范围 | `$0.001–$0.05`（1 轮） | 20–500+ 个工具调用片段，`$0.50–$234`（`OWE-Bench`） |

## 评测外壳工程的五条规则

1. 评分隔离（零信任）：不要在运行 Agent 的容器内挂载验证器（verifier）脚本、参考 diff 或预期输出。Agent 退出后，对容器文件系统做快照，再在新的断网评分容器中执行验证。对 Lean 证明，使用外部 `lean4checker` 独立重放内核检查；关键字正则表达式不足以完成这项检查。
2. 锁定环境并清理历史：锁定操作系统镜像摘要、包管理器锁文件和系统时钟。清理 `.git` 历史记录，删除会泄露修复方案的未来提交和标签。除非被测构念就是“开放网页检索”，否则阻断出站公网访问。
3. 用结构化遥测区分基础设施故障与模型能力：输出互斥的结构化退出码（`PASS`、`FAIL_ASSERTION`、`TIMEOUT_WALL`、`BUDGET_EXCEEDED`、`TOOL_FAULT`、`HARNESS_CRASH`）。不要在不加说明的情况下把崩溃样本从分母中剔除。
4. 在 CI 中附带经验证可得 100% 分数的参考解（oracle）：每个任务容器都要在 CI 流水线中自动运行一份 `oracle` 参考解，证明该环境在无外网条件下可以确定性构建并得到满分。
5. 显式消融指导梯度与外壳序列：按照 `ASI-Bench` 与 CS329Z 的做法，把评测外壳和方法论指导层级（`B1` 对比 `B3`、单次推理对比工具循环）作为协议的主要维度单独报告，不要只写在默认配置里。

## 用 ABC 清单审计 Agent benchmark

Zhu 等人的 *Establishing Best Practices for Building Rigorous Agentic Benchmarks*（2025，[arXiv:2507.02825](https://arxiv.org/abs/2507.02825)；合著者包括 Percy Liang、Ion Stoica、Matei Zaharia 和 Daniel Kang）把 Agent 评测结果的效度拆成两个条件：

- 任务效度（task validity）：当且仅当 Agent 具备目标能力时，任务才可解。
- 结果效度（outcome validity）：评测给出通过结果，意味着任务确实完成。

作者用他们的 **Agent benchmark 检查清单（Agentic Benchmark Checklist，ABC）** 审查了 10 个常用的 Agent benchmark。其中 7 个存在结果效度缺陷，7 个存在任务效度问题，10 个在结果报告方面都有缺口。他们给出的例子：

| Benchmark | 发现的缺陷 | 违反的效度条件 |
|---|---|---|
| `τ-bench`（航空） | 只返回空响应的 Agent 在故意设计为不可完成的任务上被判为成功，得分 38%，高于基于 `GPT-4o` 的 Agent | 任务效度 |
| `SWE-Lancer` | Agent 不解决任何任务也能得到 100% | 结果效度 |
| `KernelBench` | 模糊测试不完整，使正确生成 kernel 的比例被高估 31 个百分点（绝对值） | 结果效度 |
| `WebArena` | 字符串匹配问题使 Agent 表现被高估 5.2% | 结果效度 |
| `SWE-bench Verified` | 单元测试遗漏边界情况；已有研究发现榜单前 50 名中有 24% 的排名有误 | 结果效度 |

这类缺陷可使报告分数在相对值上偏差最多 100%。把 ABC 用于评测设计特别复杂的 `CVE-Bench` 后，其表现高估幅度降低了 33%。上面的五条外壳规则针对结果效度。针对任务效度，本书补充一个成本很低的对照：在 CI 中，在规则 4 的 oracle 旁边运行一个**空 Agent**（返回空响应、提交空补丁或立即退出）。oracle 必须得到 100%，空 Agent 必须得到 0%。表中 `τ-bench` 的空响应问题在发布前就会被这项检查发现。

## 参与本书

- 如果你在为 benchmark 寻找资助，或者想资助 benchmark 研究，可以查看 [fundbenchmarks.com](https://fundbenchmarks.com)。网站列出需要资助的 benchmark 项目和公开的资助计划。
- 如果你的 benchmark 在招募合作者、任务作者或审稿人，或者你想作为作者参与一个 benchmark，可以查看 [benchmarkcoauthors.com](https://benchmarkcoauthors.com)。网站列出各项目的署名条件、报酬和截止日期。
- 两个网站由本书作者维护。我们尽量做到，每条信息都附有公开来源，可以逐条核实。
- 如果你觉得本书有什么问题，请提交 [Issue](https://github.com/ktwu01/ai-benchmark-book/issues) 或 [PR](https://github.com/ktwu01/ai-benchmark-book/pulls)，我们会据此修改，让本书更加完善。

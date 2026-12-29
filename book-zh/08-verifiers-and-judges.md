<!-- book-nav-start -->
[← 上一章](07-contamination-and-leakage.md) · [目录](../docs/zh-CN/README.md) · [English](../chapters/08-verifiers-and-judges.md) · **简体中文** · [下一章 →](09-agentic-harnesses.md)
<!-- book-nav-end -->

# 第 8 章：验证器、规约归属与裁判校准

当 benchmark 从 L1 简答题扩展到 L3 代码仓补丁、L5 专业交付物和 L7 科学重新发现时，精确字符串匹配就不再适用。用可执行测试套件、形式化证明助手或 `LLM-as-a-Judge` 评分量表代替字符串匹配，也不能自动保证真值。以下三个因素对最终分数差距的影响，常常大于模型之间的能力差异：谁撰写了规约（**规约归属**）、代理检查器是否真正执行，以及裁判能否在样本外泛化。

## 2×2 验证矩阵与 2026 年评分器缺陷审计

John Yang（[Stanford CS329Z Notes](https://benchmark-radar.org/blog/stanford-cs329z-benchmark-design/)）按评分粒度和参考锚点两个维度对 Agent 验证方式分类：

| 评分粒度 / 参考锚点 | 静态参考（固定真值 / 终态） | 相对参考（双盲或多方对抗） |
|---|---|---|
| 二值（`0 / 1`） | 单元测试、数据库终态、Lean 4（`SWE-bench`、`Terminal-Bench`、`τ-bench`） | 多轮程序对抗 → Elo 等级分（`CodeClash`、成对竞技场） |
| 连续值 | 加速比（`SWE-fficiency`：模型 `20×` / 人类 `50×` = `0.4`）、盈亏（`Vending-Bench`） | 相对连续前沿得分（`AIRS-bench`） |

可执行测试看起来客观，但 2026 年的一手审计在多个主要评测集中发现了验证器（verifier）缺陷：

- OpenAI 发现，高频失败题目中有 **≥59.4%** 会错误拒绝合法补丁，随后于 2026 年 2 月弃用 `SWE-bench Verified`。
- `SWE-bench Pro` 有 **~30%** 的任务损坏，于 2026 年 7 月不再获得官方推荐。
- Epoch AI 抽样审计 `HLE` 题目，发现 **46%**（`22/48`）存在实质性错误。
- `Terminal-Bench 2.1` 的审计发现，部分任务在工作区文件被删空后仍判定通过（[Big Bench Theory](https://benchmark-radar.org/blog/big-bench-theory/)）。

科学计算领域也有同类问题。**ESM-Bench**（Wu、Cao、Mai 与 Liu，2026，[arXiv:2611.28477](https://arxiv.org/abs/2611.28477)）审计了 **6** 个地球系统模式代码仓（`Noah-MP`、`CLM5`、`SUMMA`、`ParFlow`、`MOM6`、`VIC`）中的 **60** 个真实开发者提交任务。全部 60 个参考 diff 都能正常合入。但用本地代理检查器审计 **5** 个归档补丁夹具（patch fixtures）时，**5 个夹具 diff 中有 0 个**能应用到所提供的起始文件上，而 **5 个文本正则检查器中有 3 个**仍返回 `PASS`。审计还发现了物理逻辑错误：`ParFlow` 中存在坡度不匹配，`VIC` 中有一处赋值在不报错的情况下覆盖了植被特定反照率。

因此，审校每道题目时都需要检查五类缺陷：*(1) 参考答案错误或过时；(2) 评分条款未在题干中声明；(3) 代理评分器检查不足，产生假阳性；(4) 测试夹具泄漏到工作区；(5) 容器依赖损坏。*

## 规约归属问题（`VeriBench`）

即使使用 **Lean 4** 这样的形式化验证器，只要允许被测 Agent 自己编写规约，评测效度同样无法保证。在 **VeriBench**（Miranda 等人，2026；参见 [所有基准都是错的，但有些有用](https://benchmark-radar.org/blog/all-benchmarks-are-wrong-some-are-useful/)）中，四个前沿编程 Agent 把 **255** 个共享 Python 任务翻译成 Lean 4 实现和形式化正确性定理：

| 前沿 Agent | 自拟定理证出率 ($p_{\text{self}}$) | 人类参考规约覆盖率 ($p_{\text{ref}}$) | 规约未覆盖比例 | 问题 |
|---|---:|---:|---:|---|
| `Claude Fable 5.1` | 100.0% | **80.4%** (205/255) | 19.6% | 证明的是自拟的弱化后置条件（postconditions） |
| `GPT-5.6 Sol` | 96.0% | **77.3%** (197/255) | 22.7% | 只证明 `nonempty → product`，遗漏空列表情形 `product([]) == 1` |
| `GPT-6 Astra` | 100.0% | **74.5%** (190/255) | 25.5% | 平均每 4 题遗漏 1 题的边界或安全条款（`calc.py spec-gap`） |
| `Claude Opus 5` | 96.4% | **72.2%** (184/255) | 27.8% | 不变量规约不足，形式化内核仍返回 `QED` |

大模型裁判也有同样的问题（[15 Agent Eval Techniques](https://benchmark-radar.org/blog/akshay-agent-eval-techniques/)）。不要让执行任务的 Agent 给自己的输出打分，也不要让它编写评分量表。只要评分标准由被测 Agent 编写，即使换用一个上下文完全隔离的独立裁判模型，被遗漏的条款仍会被判为通过。在 Warp 工作流中，单 Agent 自我检查作为*推理期代码自检步骤*效率很高，但不应用作 benchmark 裁判。调用 LLM 裁判*之前*，应先运行确定性终态检查（如账本或数据库终态），并同时检查结果和轨迹，防止 Agent 通过越权读取数据表得到表面合法的终态。

## Rogan-Gladen 裁判校准与样本外失效（`CertJudge`）

设某 LLM 裁判在人类金标准标注集（样本量 $m_1, m_0$）上的灵敏度（真阳性率）为 $q_1 = P(\text{Judge}=1 \mid \text{True}=1)$，特异度（真阴性率）为 $q_0 = P(\text{Judge}=0 \mid \text{True}=0)$。此时原始观测通过率 $\hat{p}_{\text{obs}} = p\,q_1 + (1-p)(1-q_0)$ 存在系统性偏差。**Rogan-Gladen（1978）** 估计量给出真实通过率的无偏估计，并用 Delta 方法计算 95% 置信区间（`python3 calculations/calc.py judge --p-obs 0.45 --q1 0.95 --q0 0.70`）：

$$\hat{p}_{\text{true}} = \frac{\hat{p}_{\text{obs}} + q_0 - 1}{q_1 + q_0 - 1}$$

| 观测通过率 $\hat{p}_{\text{obs}}$ | $q_1$（TPR） | $q_0$（TNR） | 校准后真实率 $\hat{p}_{\text{true}}$ | 原始裁判偏差 | 校准后 95% CI（$n=500, m_1=m_0=100$） |
|---:|---:|---:|---:|---:|---:|
| 45.0% | 0.95 | 0.70 | **23.1%** | **+21.9 pp** | [10.4%, 35.7%] |
| 72.0% | 0.92 | 0.80 | **72.2%** | −0.2 pp | [64.0%, 80.4%] |
| 85.0% | 0.95 | 0.70 | **84.6%** | +0.4 pp | [77.0%, 92.3%] |

宽松的裁判（$q_0 = 0.70$）会把真实通过率为 23.1% 的弱模型抬高 **+21.9 pp**，对 84.6% 的强模型几乎没有影响，因此会缩小榜单上模型之间的分数差距。

另一个问题是，复合型裁判可信度指标容易在小规模验证集上过拟合。在 **CertJudge**（Miranda\*、Hersch\* 等人，ICML 2026 AI4Math）中，由 4 项检查构成的方差感知信任指数（$\text{TI}_{\text{var}}$）在 75 题开发面板上的 Spearman 秩相关为 $\rho = \mathbf{0.833}$–$\mathbf{0.905}$。在预先注册的保留测试面板（由 **18** 种新裁判配置组成）上，该相关降为 $\rho = \mathbf{-0.332}$（$p = 0.91$）。单一的可证伪性质测试（*删除必需定理后得分必须下降*）在样本外仍然有效，相关为 $\rho = \mathbf{+0.558}$（$p = 0.013$）。因此，采信任何自动裁判的排名之前，都需要在保留扰动集和人类金标准子集（$m \ge 100$）上完成样本外验证。

## 参与本书

- 如果你在为 benchmark 寻找资助，或者想资助 benchmark 研究，可以查看 [fundbenchmarks.com](https://fundbenchmarks.com)。网站列出需要资助的 benchmark 项目和公开的资助计划。
- 如果你的 benchmark 在招募合作者、任务作者或审稿人，或者你想作为作者参与一个 benchmark，可以查看 [benchmarkcoauthors.com](https://benchmarkcoauthors.com)。网站列出各项目的署名条件、报酬和截止日期。
- 两个网站由本书作者维护。每条记录来自公开信息并附有来源链接，读者可以逐条核实。
- 如果你觉得本书有什么问题，请提交 [Issue](https://github.com/ktwu01/ai-benchmark-book/issues) 或 [PR](https://github.com/ktwu01/ai-benchmark-book/pulls)，我们会据此修改，让本书更加完善。

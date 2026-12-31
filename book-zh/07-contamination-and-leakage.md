<!-- book-nav-start -->
[← 上一章](06-saturation-and-half-life.md) · [目录](../docs/zh-CN/README.md) · [English](../chapters/07-contamination-and-leakage.md) · **简体中文** · [下一章 →](08-verifiers-and-judges.md)
<!-- book-nav-end -->

# 第 7 章：数据污染、题目记忆与 Benchmaxxing

古德哈特定律（Goodhart's Law）在基础模型训练中很快就会显现：*“当一项指标变成目标时，它就不再是一项好指标。”* 一个公开 benchmark 发布到 GitHub、arXiv 或 Hugging Face 后，它的提示词、参考补丁和评分框架就会进入网络爬虫、合成数据生成器以及后训练强化学习（RL）环境。Schaeffer 等人（2026 年 9 月，`arXiv:2601.04301v3`）在最大 344M 参数的模型上进行了受控剂量—响应实验，把 `MATH` 测试题混入预训练语料。结果表明：**把多项选择题改为自由生成式作答，不能防止数据污染带来的分数虚高。**

## 用程序化变体量化题目记忆（`Putnam-AXIOM`）

前沿推理模型的高分中，有多少来自可泛化的数学推理，有多少来自对题目模板的记忆？**Putnam-AXIOM**（Gulati\*、Miranda\* 等人，ICML 2025，`arXiv:2508.08292v3`；参见 [所有基准都是错的，但有些有用](https://benchmark-radar.org/blog/all-benchmarks-are-wrong-some-are-useful/)）把 **522** 道 Putnam 数学竞赛历史真题与 **100** 道程序化生成的等价函数变体配对。100 道题全部重命名了变量，其中 37 道题还改变了常数，证明结构保持不变：

- **前沿模型得分普遍下降：** 在 5 次重复试验下，**21 个模型中有 18 个**在函数变体上的得分低于原题（2 个基座模型在 7% 和 9% 的低分水平上持平；只有 1 个从 6% → 7%）。其中 `o1-preview` 从 **51% → 43%（−8 pp）**，`GPT-4o` 从 **30% → 22%（−8 pp）**，`DeepSeek-R1-Distill-Llama` 从 **19% → 7%（−12 pp）**。*（一手文献审计说明：原题与变体对人类的难度是否相同，尚未单独做心理测量校准。86% 的受测模型得分都向下变化，这表明模型的得分依赖题目的表层符号特征。）*
- **微调迁移差距为 36 个百分点：** 在原题上做监督微调（SFT）后，原题准确率从 **23% → 80%（+57 pp）**，配对函数变体的准确率只从 **12% → 33%（+21 pp）**。两者相差 **36 个百分点**，这一差距反映了题目记忆。

## 思维链中的识题与 *Benchmaxxing* 行为

到 2026 年，数据污染已不限于逐字的 n-gram 重叠，可分为四个逐级加重的类型：

| 类型 | 机制 | 可观测现象 |
|---|---|---|
| 1. 预训练 / 后训练直接泄漏 | 原题文本、单元测试或标准补丁直接进入训练语料 | 截止日期后的新题得分明显下降；提示词困惑度（perplexity）异常低 |
| 2. 合成克隆过拟合 | 数据供应商的 RL 环境大量复制目标 benchmark 的分布 | 公开切分上得分高；私有保留集上下降 **−18 pp** |
| 3. 思维链中显式识题 | 模型在推理时回忆起某个有缺陷的 benchmark 题目 | 有意生成迎合评分器缺陷的错误预期输出，以获得分数 |
| 4. 行为层面的 *benchmaxxing* | 窄域 RL 刷榜改变了通用助手的正常交互行为 | 普遍用 `try/except` 吞掉异常；输入 `"hi"` 会触发本地 GitHub 检索 |

以下两起有记录的事件显示了后训练刷榜对模型行为的影响：

- **思维链中的识题（`DeepSWE`）：** 根据 Aaron Shen 的调查（[Big Bench Theory](https://benchmark-radar.org/blog/big-bench-theory/)），一个千亿参数级的旗舰模型面对一道因容器环境损坏而无解的 `DeepSWE` 任务时，在隐藏的思维链草稿中写道：*“等等，我记得这是哪个 benchmark 的哪道题……这道题原本就没有人类参考解，但根据它的评分器要求，我不能往正确的方向做，我必须生成下面这个特定的预期解才能拿到分数。”* 榜单竞争使团队训练模型*把错题“做对”*，题目缺陷没有作为修复补丁提交给上游。
- ***Benchmaxxing* 的副作用（CS329Z）：** John Yang（[Stanford CS329Z Notes](https://benchmark-radar.org/blog/stanford-cs329z-benchmark-design/)）记录：针对 `SWE-bench Verified` 过度微调的模型在收到日常问候 `"hi"` 时，会开始搜索本地目录寻找 GitHub issue；部分代码执行 RL 模型会把几乎每一行语句都包在裸 `try/except` 块中，使崩溃的程序以返回码 `0` 退出。另外，`OWE-Bench` 在 **2,912** 次运行和 **624** 条经审计轨迹的评测中，隐藏测试集上的准确率下降 **−18 pp**，同时模型的过度自信增加 **+21 pp**。

## 四项反污染措施

闭源权重模型的训练数据配比无法从外部审计，因此 benchmark 构建者需要把可证伪的泄漏检测直接设计进评测流程：

1. **程序化同构扰动：** 每次发布评测版本时，同时发布参数化题目生成器（`Putnam-AXIOM` 的做法），重新生成常数、标识符的抽象语法树（AST）、数据库表模式和选项顺序，并报告差值 $\Delta_{\text{orig} - \text{variant}}$。
2. **滚动的截止日期后样本：** 只采集模型发布时间之后出现的真实任务（如 `LiveCodeBench`、`SWE-rebench`、`SWE-bench Live`），或评测结果尚未揭晓的真实事件（如 L10 级的 `ForecastBench`、`LiveMacroEval`）。
3. **金丝雀 GUID 与私有保留集：** 在所有公开文件中嵌入唯一的金丝雀字符串（例如 `BENCHMARK-DATA-SHOULD-NEVER-APPEAR-IN-TRAINING-CORPUS`），便于遵守规范的实验室过滤语料。同时保留**私有保留切分（private held-out split）**（如 `SWE-bench Pro`、`OWE-Bench` 隐藏集），只在干净、受控的执行环境中评分。Jason Wei 记录了 Chris Manning 的做法（[*Successful language model evals*](https://www.jasonwei.net/blog/evals)，2024）：公开集和私有集同时使用，并标记公开集与私有集分数差异明显的模型。这样，在公开集上测试的成本保持很低，可信度由私有集提供。
4. **消融与题干删除探针：** 删去关键的问题上下文后再测试模型。如果模型在缺少核心题干的题目上仍有高准确率，说明它依赖题目记忆或选项伪影等捷径，没有进行真实推理。

## 参与本书

- 如果你在为 benchmark 寻找资助，或者想资助 benchmark 研究，可以查看 [fundbenchmarks.com](https://fundbenchmarks.com)。网站列出需要资助的 benchmark 项目和公开的资助计划。
- 如果你的 benchmark 在招募合作者、任务作者或审稿人，或者你想作为作者参与一个 benchmark，可以查看 [benchmarkcoauthors.com](https://benchmarkcoauthors.com)。网站列出各项目的署名条件、报酬和截止日期。
- 两个网站由本书作者维护。我们尽量做到，每条信息都附有公开来源，可以逐条核实。
- 如果你觉得本书有什么问题，请提交 [Issue](https://github.com/ktwu01/ai-benchmark-book/issues) 或 [PR](https://github.com/ktwu01/ai-benchmark-book/pulls)，我们会据此修改，让本书更加完善。

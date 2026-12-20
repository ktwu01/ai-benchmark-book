#!/usr/bin/env python3
"""Render high-resolution promotional launch card (2400x1350 PNG) for v0.2.0.

Uses WeasyPrint + pdftoppm so CJK typography, numbers, and vector badges render
with razor-sharp Retina fidelity and zero text distortion.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "docs" / "assets"
BUILD_DIR = ROOT / "build" / "promo-card"

HTML_CARD = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<style>
  @page {
    size: 1200px 675px;
    margin: 0;
  }
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }
  html, body {
    width: 1200px;
    height: 675px;
    overflow: hidden;
    background: #070d1a;
    color: #f8fafc;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  .canvas {
    position: relative;
    width: 1200px;
    height: 675px;
    padding: 28px 40px 22px 40px;
    background: linear-gradient(135deg, #070e1e 0%, #0d1b36 52%, #081529 100%);
  }
  .accent-bar {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 5px;
    background: linear-gradient(90deg, #38bdf8 0%, #2dd4bf 38%, #818cf8 72%, #f59e0b 100%);
  }

  /* Header */
  .top-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 10px;
  }
  .kicker {
    display: inline-block;
    padding: 4px 13px;
    border-radius: 999px;
    background: rgba(56, 189, 248, 0.14);
    border: 1px solid rgba(56, 189, 248, 0.42);
    color: #7dd3fc;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.03em;
    white-space: nowrap;
  }
  .edition-pill {
    display: inline-block;
    padding: 4px 13px;
    border-radius: 6px;
    background: rgba(45, 212, 191, 0.14);
    border: 1px solid rgba(45, 212, 191, 0.42);
    color: #5eead4;
    font-family: "SF Mono", "Menlo", "JetBrains Mono", monospace;
    font-size: 12px;
    font-weight: 700;
    white-space: nowrap;
  }
  .book-title {
    font-size: 34px;
    font-weight: 800;
    line-height: 1.2;
    color: #ffffff;
    letter-spacing: -0.01em;
    white-space: nowrap;
    margin-left: -10px;
  }
  .book-title .hl {
    color: #38bdf8;
  }
  .book-sub {
    margin-top: 5px;
    font-size: 14.5px;
    color: #cbd5e1;
    font-weight: 500;
    white-space: nowrap;
  }
  .book-sub .en {
    color: #94a3b8;
    font-weight: 400;
    margin-left: 10px;
    font-size: 13.5px;
  }

  /* Two-column main grid */
  .grid {
    display: flex;
    gap: 18px;
    margin-top: 16px;
    height: 468px;
  }
  .col-left {
    width: 534px;
    height: 468px;
    background: rgba(15, 23, 42, 0.76);
    border: 1px solid rgba(148, 163, 184, 0.24);
    border-radius: 14px;
    padding: 15px 16px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .col-right {
    width: 568px;
    height: 468px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }

  .section-label {
    font-size: 12px;
    font-weight: 700;
    color: #93c5fd;
    letter-spacing: 0.03em;
    margin-bottom: 10px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    white-space: nowrap;
  }
  .section-label span.sub {
    color: #94a3b8;
    font-weight: 500;
    font-size: 10.8px;
    font-family: "SF Mono", "Menlo", "PingFang SC", monospace;
  }

  /* 6 Benchmark Trench Cards (2x3) */
  .bench-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
  }
  .bench-card {
    width: 245px;
    height: 104px;
    background: rgba(30, 41, 59, 0.76);
    border: 1px solid rgba(100, 116, 139, 0.3);
    border-left: 3.5px solid #38bdf8;
    border-radius: 9px;
    padding: 9px 10px;
  }
  .bench-card.teal { border-left-color: #2dd4bf; }
  .bench-card.indigo { border-left-color: #818cf8; }
  .bench-card.amber { border-left-color: #fbbf24; }
  .bench-name {
    font-size: 12.8px;
    font-weight: 700;
    color: #f8fafc;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 5px;
    white-space: nowrap;
  }
  .role-tag {
    font-size: 9.6px;
    font-weight: 600;
    padding: 1.5px 6px;
    border-radius: 4px;
    background: rgba(56, 189, 248, 0.16);
    color: #7dd3fc;
    white-space: nowrap;
  }
  .bench-desc {
    font-size: 11px;
    line-height: 1.44;
    color: #cbd5e1;
  }
  .quote-strip {
    padding: 9px 12px;
    border-radius: 9px;
    background: rgba(56, 189, 248, 0.09);
    border: 1px solid rgba(56, 189, 248, 0.25);
    font-size: 11.3px;
    color: #e2e8f0;
    line-height: 1.48;
  }
  .quote-strip strong {
    color: #7dd3fc;
  }

  /* Right column: 4 Key Quantitative Numbers */
  .stats-row {
    display: flex;
    gap: 10px;
    height: 112px;
  }
  .stat-box {
    flex: 1;
    height: 112px;
    background: rgba(15, 23, 42, 0.8);
    border: 1px solid rgba(148, 163, 184, 0.24);
    border-radius: 12px;
    padding: 11px 11px;
  }
  .stat-num {
    font-family: "SF Mono", "Menlo", "JetBrains Mono", monospace;
    font-size: 17.5px;
    font-weight: 800;
    color: #38bdf8;
    line-height: 1.18;
    white-space: nowrap;
  }
  .stat-num.teal { color: #2dd4bf; }
  .stat-num.amber { color: #fbbf24; }
  .stat-num.rose { color: #fb7185; }
  .stat-cap {
    margin-top: 6px;
    font-size: 10.6px;
    line-height: 1.38;
    color: #cbd5e1;
  }

  /* Right column: BFE 1.1 L0-L12 4-Band Ladder */
  .ladder-card {
    width: 568px;
    background: rgba(15, 23, 42, 0.8);
    border: 1px solid rgba(148, 163, 184, 0.24);
    border-radius: 14px;
    padding: 13px 15px;
    height: 342px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .band-list {
    display: flex;
    flex-direction: column;
    gap: 7px;
  }
  .band-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 6.5px 10px;
    border-radius: 8px;
    background: rgba(30, 41, 59, 0.78);
    border: 1px solid rgba(148, 163, 184, 0.18);
  }
  .band-left {
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .band-text {
    display: flex;
    flex-direction: column;
    gap: 1.5px;
  }
  .band-badge {
    font-family: "SF Mono", "Menlo", "PingFang SC", monospace;
    font-size: 10.5px;
    font-weight: 700;
    padding: 4px 7px;
    border-radius: 5px;
    color: #0f172a;
    background: #93c5fd;
    white-space: nowrap;
  }
  .band-badge.b2 { background: #5eead4; }
  .band-badge.b3 { background: #fcd34d; }
  .band-badge.b4 { background: #fda4af; }
  .band-title {
    font-size: 11.8px;
    font-weight: 700;
    color: #f8fafc;
    white-space: nowrap;
  }
  .band-levels {
    font-size: 9.6px;
    color: #cbd5e1;
    font-weight: 400;
    white-space: nowrap;
  }
  .band-share {
    font-family: "SF Mono", "Menlo", "PingFang SC", monospace;
    font-size: 10px;
    font-weight: 700;
    color: #93c5fd;
    white-space: nowrap;
  }
  .band-share.b2 { color: #5eead4; }
  .band-share.b3 { color: #fcd34d; }
  .band-share.b4 { color: #fda4af; }

  .pillars {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
  }
  .pillar-chip {
    font-size: 10.3px;
    color: #e2e8f0;
    background: rgba(51, 65, 85, 0.62);
    border: 1px solid rgba(148, 163, 184, 0.24);
    padding: 3.5px 8px;
    border-radius: 5px;
    white-space: nowrap;
  }

  /* Footer */
  .footer {
    margin-top: 14px;
    padding-top: 10px;
    border-top: 1px solid rgba(148, 163, 184, 0.22);
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 11.8px;
    color: #cbd5e1;
    white-space: nowrap;
  }
  .author {
    font-weight: 700;
    color: #f8fafc;
    white-space: nowrap;
  }
  .author span {
    color: #94a3b8;
    font-weight: 400;
    margin-left: 8px;
  }
  .links {
    font-family: "SF Mono", "Menlo", "JetBrains Mono", monospace;
    font-size: 11.3px;
    color: #7dd3fc;
    font-weight: 600;
    white-space: nowrap;
  }
  .links span.sep {
    color: #475569;
    margin: 0 7px;
  }
</style>
</head>
<body>
  <div class="canvas">
    <div class="accent-bar"></div>

    <div class="header">
      <div class="top-row">
        <div class="kicker">开源 AI 评测工程专著 · Apache-2.0 · 14 章中英双语 PDF + arXiv 预印本 + 零依赖 Python 计算器</div>
        <div class="edition-pill">Edition v0.2.0 · BFE 1.1</div>
      </div>
      <div class="book-title">《<span class="hl">从零到一</span>理解 AI Benchmark》</div>
      <div class="book-sub">
        定量分析、能力分级与评测设计
        <span class="en">Understanding AI Benchmarks: Quantitative Analysis, Capability Grading &amp; Evaluation Design</span>
      </div>
    </div>

    <div class="grid">
      <!-- Left Column: 6 Firsthand Codebases -->
      <div class="col-left">
        <div>
          <div class="section-label">
            <span>源自 6 大一线评测与环境代码仓的真实踩坑</span>
            <span class="sub">Task · Harness · Verifier · Pipeline</span>
          </div>
          <div class="bench-grid">
            <div class="bench-card">
              <div class="bench-name"><span>ESM-Bench</span><span class="role-tag">Lead · 107 Tasks</span></div>
              <div class="bench-desc">地球系统模式评测：揭露前沿编程 Agent 在真实物理守恒与 Fortran 下匹配率 &lt;20%</div>
            </div>
            <div class="bench-card">
              <div class="bench-name"><span>Noah-MP-Bench</span><span class="role-tag">Lead &amp; AAAI-27</span></div>
              <div class="bench-desc">陆面过程能量与水分守恒检验（含 ResearchClawBench 任务），拦截表面跑通假阳性</div>
            </div>
            <div class="bench-card teal">
              <div class="bench-name"><span>TB-Science</span><span class="role-tag">Code Contributor</span></div>
              <div class="bench-desc">Terminal-Bench Science 容器化科学工作流：零信任隔离参考二进制、网络与容差漏洞</div>
            </div>
            <div class="bench-card teal">
              <div class="bench-name"><span>ASI-Bench</span><span class="role-tag">Core Contributor</span></div>
              <div class="bench-desc">编写地球科学任务并加固判分器效度；撤除人类分步方法指导后得分 50.9 → 26.6</div>
            </div>
            <div class="bench-card indigo">
              <div class="bench-name"><span>ScienceIDE</span><span class="role-tag">Core Author · HF #1</span></div>
              <div class="bench-desc">64 个上游科学代码仓 + 85 道难题：重编译+数值物理输出一致才能防止 RL 奖励作弊</div>
            </div>
            <div class="bench-card amber">
              <div class="bench-name"><span>MatrAIx</span><span class="role-tag">Core · 1,600 GPU-h</span></div>
              <div class="bench-desc">83 亿智能体世界仿真：vLLM 管线经模式校验与去重提取 38,000 零跨系统重叠画像</div>
            </div>
          </div>
        </div>

        <div class="quote-strip">
          <strong>为什么要开源这本书？</strong> 柱状图很少造假，真正弯曲的是那把尺子。把亲手写任务、搭沙箱、修判分器交过的学费，沉淀为 <strong>14 章第一性原理推演 + 10 个零依赖定量计算工具</strong>。
        </div>
      </div>

      <!-- Right Column: Empirical Numbers & BFE 1.1 Ladder -->
      <div class="col-right">
        <div class="stats-row">
          <div class="stat-box">
            <div class="stat-num">38,904</div>
            <div class="stat-cap">Benchmark Radar 实时追踪去重评测实体（42 源）</div>
          </div>
          <div class="stat-box">
            <div class="stat-num teal">15.0→3.8m</div>
            <div class="stat-cap">静态评测半衰期暴跌 75%；8 大榜首同协议 0/8 复现</div>
          </div>
          <div class="stat-box">
            <div class="stat-num amber">+21.9 pp</div>
            <div class="stat-cap">未校准 LLM 裁判偏差；自编 Lean 规约漏写 25.5%</div>
          </div>
          <div class="stat-box">
            <div class="stat-num rose">1 / 4,631</div>
            <div class="stat-cap">普查定级记录中真正检验运行前未知答案（L9+）</div>
          </div>
        </div>

        <div class="ladder-card">
          <div class="section-label" style="margin-bottom: 4px;">
            <span>BFE 1.1 · L0–L12 十三级能力标尺</span>
            <span class="sub">33,735 Records · 121 Model Cards</span>
          </div>
          <div class="band-list">
            <div class="band-row">
              <div class="band-left">
                <span class="band-badge">第 1 档 L0–L2</span>
                <div class="band-text">
                  <span class="band-title">单一已知答案（考场答题）</span>
                  <span class="band-levels">L0 检索 · L1 小测 · L2 专家题</span>
                </div>
              </div>
              <span class="band-share">74.0% 新发 / 90.4% 目录</span>
            </div>
            <div class="band-row">
              <div class="band-left">
                <span class="band-badge b2">第 2 档 L3–L5</span>
                <div class="band-text">
                  <span class="band-title">真实环境中工作（交互执行）</span>
                  <span class="band-levels">L3 真实编程 · L4 长程智能体任务 · L5 完整工作</span>
                </div>
              </div>
              <span class="band-share b2">18.5% 新发 / 36.1% 模型卡</span>
            </div>
            <div class="band-row">
              <div class="band-left">
                <span class="band-badge b3">第 3 档 L6–L8</span>
                <div class="band-text">
                  <span class="band-title">已知结论的科研与元检验</span>
                  <span class="band-levels">L6 检验测试 · L7 复现研究 · L8 自我改进</span>
                </div>
              </div>
              <span class="band-share b3">7.5% 新发 / 3.0% 模型卡</span>
            </div>
            <div class="band-row">
              <div class="band-left">
                <span class="band-badge b4">第 4 档 L9–L12</span>
                <div class="band-text">
                  <span class="band-title">运行前世上无人知晓答案</span>
                  <span class="band-levels">L9 开放问题 · L10 实时预测 · L11 品味与判断 · L12 提出问题</span>
                </div>
              </div>
              <span class="band-share b4">仅 1/4,631 (0.2%)</span>
            </div>
          </div>

          <div class="pillars">
            <span class="pillar-chip">五层测量栈 y=f(Model,D,S,H,V,M,t)</span>
            <span class="pillar-chip">配对 McNemar 省 2.7× 样本</span>
            <span class="pillar-chip">pass@k vs pass^k 前沿</span>
            <span class="pillar-chip">Rogan-Gladen 裁判校准</span>
            <span class="pillar-chip">O(T²) 轨迹湖 118× 树压缩</span>
            <span class="pillar-chip">14 项发布门禁清单</span>
          </div>
        </div>
      </div>
    </div>

    <div class="footer">
      <div class="author">Koutian Wu <span>UT Austin · Benchmark Radar</span></div>
      <div class="links">
        github.com/ktwu01/ai-benchmark-book<span class="sep">|</span>ktwu01.github.io/ai-benchmark-book/zh-CN/<span class="sep">|</span>benchmark-radar.org
      </div>
    </div>
  </div>
</body>
</html>
"""


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    html_path = BUILD_DIR / "promo-card-zh.html"
    pdf_path = BUILD_DIR / "promo-card-zh.pdf"
    png_prefix = OUT_DIR / "promo-card-zh"

    html_path.write_text(HTML_CARD, encoding="utf-8")
    subprocess.run(
        ["weasyprint", str(html_path), str(pdf_path)],
        check=True,
    )
    # 1200px @ 96dpi = 12.5 in -> 192 dpi = exact 2400x1350 Retina PNG
    subprocess.run(
        ["pdftoppm", "-png", "-r", "192", "-singlefile", str(pdf_path), str(png_prefix)],
        check=True,
    )
    shutil.rmtree(BUILD_DIR, ignore_errors=True)
    out_png = OUT_DIR / "promo-card-zh.png"
    print(f"Built {out_png} ({out_png.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()

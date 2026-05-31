"""
测试 humanizer-zh 模块 — 模拟完整的论文改写流程
==================================================
流程：
1. 读取样例论文初稿
2. 读取 AIGC 检测报告
3. 分析报告，定位高AI率段落
4. 执行人性化改写
5. 输出改写结果到当前目录
"""

import sys
import os
import re

# 确保 backend 在 path 中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.humanizer_zh import humanize


# ===================================================================
# 样例 AIGC 检测报告
# ===================================================================
AIGC_REPORT = """
知网 AIGC 检测报告
检测时间：2026-05-31
论文标题：人工智能技术对高等教育的影响研究
总体 AI 生成概率：68.7%

段落分析：
第1段 AI 概率 82.3% — 引言部分，大量使用首先/其次/最后等模板化过渡词，句号使用规律性极强
第2段 AI 概率 71.5% — 文献综述，同义词汇重复严重（"研究"出现8次、"表明"出现6次），句式单一
第3段 AI 概率 74.2% — 方法论，使用括号和引号结构明显
第4段 AI 概率 63.8% — 案例分析，过渡词"此外""同时"密集
第5段 AI 概率 55.1% — 结论，开头使用"综上所述"明显标记

建议：降低顺序词使用频率，增加词汇多样性，打破规律性断句模式，去除模板化表达。
"""

# ===================================================================
# 论文初稿
# ===================================================================
PAPER_DRAFT = """摘要
本研究探讨人工智能技术对高等教育领域的影响，主要关注AI辅助教学、智能评估系统和个性化学习推荐三个方面。研究表明，人工智能技术能够显著提高教学效率和学生的学习效果。此外，研究还发现人工智能技术的应用存在一些挑战和风险因素。

引言
首先，人工智能技术的迅速发展为高等教育带来了深刻的变革。近年来，许多高校开始引入AI辅助教学系统，这些系统通过智能算法分析学生的学习行为，从而提供个性化的学习建议。其次，智能评估系统也逐渐取代传统的考试评分方式，能够对学生的作业和论文进行自动评分。最后，个性化学习推荐系统通过分析学生的学习数据，为学生推荐合适的学习资源。

文献综述
研究表明，人工智能技术在教育领域的应用具有广阔的前景。一些研究表明，AI辅助教学系统能够提高学生的学习效率约30%。此外，另一些研究也表明，智能评估系统的评分准确率已经接近人工评分水平。同时，也有研究指出，人工智能技术的应用存在一些问题，例如数据隐私风险和算法偏见。此外，学生过度依赖AI系统也可能导致自主学习能力的下降。

研究方法
本研究采用混合研究方法，包括定量分析和定性分析两个部分。定量分析部分通过问卷调查收集了来自五所高校的500份有效样本，使用SPSS进行统计分析。定性分析部分通过对10名教师和20名学生进行深度访谈，了解他们对AI教学系统的使用体验和看法。

案例分析
此外，本研究选取了三所典型高校作为案例研究对象。A大学主要使用智能评估系统，该校的考试成绩和论文评分效率得到明显提升。同时，B大学则主要使用个性化学习推荐系统，该校学生的课程完成率提高了25%。另外，C大学还同时使用AI辅助教学系统和智能评估系统，取得了较好的综合效果。但是，三所高校也反映出一些问题，例如系统成本较高、教师培训不足等。

讨论与结论
综上所述，人工智能技术对高等教育产生了积极的影响，但在实际应用过程中仍然面临诸多挑战。此外，为了充分发挥AI技术的优势，高校需要采取相应的措施，包括加强教师培训、完善数据隐私保护机制和降低技术成本。最后，本研究也存在一定的局限性，未来研究可以进一步扩大样本范围和延长研究时间。"""


def analyze_report(report_text: str) -> list[dict]:
    """解析 AIGC 检测报告，提取高风险段落信息。"""
    findings = []
    lines = report_text.strip().split('\n')
    for line in lines:
        match = re.search(r'第(\d+)段.*?(\d+[\.\d]*)\s*%', line)
        if match:
            findings.append({
                'paragraph': int(match.group(1)),
                'ai_rate': float(match.group(2)),
                'description': line.strip(),
            })
    return findings


def analyze_draft(draft: str, report_findings: list[dict]) -> list[str]:
    """基于检测报告分析论文初稿的高风险特征。"""
    analysis = []
    paragraphs = [p.strip() for p in draft.split('\n\n') if p.strip()]

    for finding in report_findings:
        pnum = finding['paragraph']
        issues = []

        if pnum <= len(paragraphs):
            para = paragraphs[pnum - 1]

            # 检测顺序词
            trans_words = ['首先', '其次', '再者', '最后', '总之', '综上所述',
                           '此外', '另外', '同时', '然后', '接着']
            found_trans = [w for w in trans_words if w in para]
            if found_trans:
                issues.append(f"顺序/过渡词: {'、'.join(found_trans)}")

            # 检测重复词
            word_counts: dict[str, int] = {}
            words = re.findall(r'[一-鿿]{2,}', para)
            for w in words:
                word_counts[w] = word_counts.get(w, 0) + 1
            repeated = [w for w, c in word_counts.items() if c >= 3]
            if repeated:
                issues.append(f"高频重复词: {'、'.join(repeated[:5])}")

            # 检测括号/引号
            brackets = re.findall(r'[\(\)（）""''""]', para)
            if brackets:
                issues.append(f"括号/引号 {len(brackets)} 处")

            # 句号密度
            period_count = para.count('。')
            char_count = len(re.findall(r'[一-鿿]', para))
            if char_count > 0:
                period_ratio = period_count / (char_count / 50)  # 每50字
                if period_ratio > 0.8:
                    issues.append(f"句号密度每50字约 {period_ratio:.1f} 个，规律性强")

        analysis.append(
            f"第{pnum}段（AI率{finding['ai_rate']}%）：{'；'.join(issues) if issues else '无明显高风险特征'}"
        )

    return analysis


def main():
    print("=" * 60)
    print("Shadow-Ai humanizer-zh 论文人性化改写")
    print("=" * 60)

    # 步骤1：分析 AIGC 检测报告
    print("\n[步骤1] 分析 AIGC 检测报告...")
    report_findings = analyze_report(AIGC_REPORT)
    for f in report_findings:
        print(f"  第{f['paragraph']}段 → AI率 {f['ai_rate']}%")

    # 步骤2：分析论文初稿
    print("\n[步骤2] 分析论文初稿高风险特征...")
    draft_analysis = analyze_draft(PAPER_DRAFT, report_findings)
    for a in draft_analysis:
        print(f"  {a}")

    # 步骤3：执行人性化改写
    print("\n[步骤3] 执行 humanizer-zh 人性化改写...")
    original_chars = len(re.findall(r'[一-鿿]', PAPER_DRAFT))
    optimized = humanize(PAPER_DRAFT, preserve_length=True)
    optimized_chars = len(re.findall(r'[一-鿿]', optimized))

    print(f"  原文汉字数: {original_chars}")
    print(f"  改写后汉字数: {optimized_chars}")
    print(f"  字数保持率: {optimized_chars * 100 // original_chars}%")

    # 步骤4：保存结果
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "人性化改写结果.txt")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("=" * 60 + "\n")
        f.write("Shadow-Ai humanizer-zh 论文人性化改写结果\n")
        f.write("=" * 60 + "\n\n")

        f.write("【AIGC 检测报告分析】\n")
        f.write("-" * 40 + "\n")
        for find in report_findings:
            f.write(f"第{find['paragraph']}段 AI率: {find['ai_rate']}%\n")
            f.write(f"  {find['description']}\n\n")

        f.write("\n【论文初稿高风险特征分析】\n")
        f.write("-" * 40 + "\n")
        for a in draft_analysis:
            f.write(f"{a}\n")

        f.write("\n【原文】\n")
        f.write("-" * 40 + "\n")
        f.write(PAPER_DRAFT)
        f.write("\n\n")

        f.write("\n【人性化改写后】\n")
        f.write("-" * 40 + "\n")
        f.write(optimized)
        f.write("\n\n")

        f.write(f"\n统计：原文 {original_chars} 字 → 改写 {optimized_chars} 字 | 保持率 {optimized_chars * 100 // original_chars}%\n")

    print(f"\n[完成] 改写结果已保存至: {output_path}")

    # 打印改写后的文本
    print("\n" + "=" * 60)
    print("改写后文本预览:")
    print("=" * 60)
    print(optimized[:800])
    if len(optimized) > 800:
        print(f"\n... (共 {len(optimized)} 字符，完整内容见文件)")


if __name__ == '__main__':
    main()

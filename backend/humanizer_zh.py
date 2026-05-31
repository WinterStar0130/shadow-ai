"""
中文论文人性化改写模块 — humanizer-zh
============================================
按以下策略降低 AIGC 检测率，模拟人类非线性但逻辑清晰的表达方式：

规则 1：避免使用意义相近的词汇 → 丰富词汇多样性
规则 2：完全不使用顺序词和过渡词（首先/其次/再者/最后/总之/此外/另外）
规则 3：使用多个逗号连接短句形成复杂长句，极大减少句号使用频率
规则 4：不使用任何形式的括号和引号
规则 5：段落之间保持自然流畅的过渡，避免明显的结构化标记
规则 6：文风专业、流畅、自然，模拟人类非线性但逻辑清晰的表达
规则 7：输出字数尽量接近原文
"""

import re
import random
from collections import OrderedDict


# ---------------------------------------------------------------------------
# 词库：避免重复 — 同一含义提供多个同义表达，优先选择不同变体
# ---------------------------------------------------------------------------

SYNONYM_MAP: dict[str, list[str]] = {
    # 高频学术动词
    "表明": ["显示", "说明", "反映出", "揭示出", "体现出", "呈现出"],
    "显示": ["表明", "说明", "反映出", "揭示出", "呈现出", "暗示"],
    "说明": ["表明", "显示", "阐释", "指出", "印证", "确认"],
    "认为": ["指出", "主张", "提出", "强调", "断言", "论述"],
    "提出": ["指出", "主张", "倡导", "强调", "建议", "倡导"],
    "指出": ["提出", "认为", "强调", "主张", "论述", "揭示"],
    "强调": ["主张", "指出", "提出", "认为", "论述", "着重说明"],
    "影响": ["作用", "改变", "干扰", "调节", "塑造", "驱动"],
    "提高": ["提升", "增强", "改善", "优化", "强化", "促进"],
    "降低": ["减少", "削弱", "抑制", "缩减", "压低", "衰减"],
    "增加": ["增长", "提升", "扩充", "累积", "扩大", "上扬"],
    "减少": ["降低", "削弱", "削减", "缩减", "衰减", "收缩"],
    "促进": ["推动", "驱动", "加速", "助长", "诱发", "带动"],
    "导致": ["引起", "引发", "诱发", "触发", "造成", "带来"],
    "产生": ["生成", "形成", "引发", "造成", "创造", "涌现"],
    "具有": ["拥有", "具备", "包含", "携带", "呈现出", "体现"],
    "存在": ["具有", "含有", "包含", "隐含", "暗含", "蕴藏"],
    "分析": ["考察", "审视", "探究", "评估", "衡量", "推敲"],
    "研究": ["探讨", "考察", "探究", "分析", "审视", "钻研"],
    "发现": ["观察到", "揭示", "表明", "显示", "证实", "确认"],
    "证实": ["确认", "验证", "证明", "支撑", "印证", "应验"],
    "利用": ["借助", "使用", "运用", "采用", "凭藉", "调用"],
    "实现": ["达成", "获取", "取得", "完成", "落实", "践行"],
    "需要": ["须要", "应当", "应当", "有待", "有待于", "仰赖"],
    "通过": ["借助", "经由", "利用", "运用", "依靠", "凭藉"],
    "根据": ["依据", "基于", "按照", "参考", "遵循", "遵照"],
    "包括": ["包含", "涵盖", "囊括", "涉及", "覆盖", "关涉"],
    "结合": ["融合", "整合", "综合", "衔接", "贯通", "汇合"],
    "建立": ["构建", "打造", "搭建", "形成", "确立", "创建"],

    # 高频学术名词（避免重复）
    "方法": ["手段", "途径", "方式", "策略", "方案", "路径"],
    "结果": ["结论", "发现", "证据", "数据", "成果", "结局"],
    "因素": ["要素", "变量", "条件", "影响因子", "驱动力", "动因"],
    "作用": ["影响", "效应", "功能", "贡献", "意义", "价值"],
    "特征": ["特性", "属性", "性质", "特质", "品质", "属性"],
    "数据": ["信息", "证据", "资料", "统计结果", "观测值", "记录"],
    "问题": ["议题", "难题", "困境", "挑战", "不足之处", "瓶颈"],
    "理论": ["学说", "框架", "模型", "范式", "思想体系", "观点"],
    "模型": ["框架", "模式", "架构", "范式", "体系", "构造"],
    "系统": ["体系", "框架", "网络", "架构", "机制", "体制"],
    "技术": ["工艺", "手段", "技法", "工具", "方案", "方法"],
    "应用": ["运用", "实施", "实践", "部署", "落地", "推广"],
    "发展": ["演进", "进步", "推进", "进展", "提升", "演变"],
    "变化": ["变迁", "演变", "转换", "转化", "变异", "波动"],
    "关系": ["关联", "联系", "相关性", "联结", "纽带", "耦合"],
    "机制": ["机理", "原理", "规律", "模式", "路径", "方式"],
    "过程": ["历程", "流程", "环节", "进程中", "演变中", "推进中"],
    "能力": ["效度", "水准", "潜力", "力量", "才能", "素质"],
    "水平": ["程度", "层次", "层级", "高度", "水准", "阈值"],
    "结构": ["架构", "组织", "格局", "形态", "构成", "布局"],
    "策略": ["对策", "方案", "途径", "思路", "措施", "办法"],
    "效果": ["成效", "效能", "收益", "成果", "收效", "效益"],
    "质量": ["品质", "水准", "级别", "档次", "质地", "品级"],
    "效率": ["效能", "产出率", "速率", "效益", "生产力", "效果"],

    # 高频连接/修饰（变换表达）
    "因此": ["故而", "由此", "据此", "因而", "进而", "于是"],
    "所以": ["因此", "故而", "由此", "从而", "进而", "也就是说"],
    "此外": ["另外", "与此同时", "不只如此", "同样地", "也即"],
    "同时": ["此外", "另外", "并且", "而且", "与此并行"],
    "然而": ["但是", "可是", "不过", "尽管如此", "话虽如此"],
    "但是": ["然而", "不过", "可是", "尽管如此", "虽说如此"],
    "虽然": ["尽管", "虽说", "纵使", "即便", "就算"],
    "因为": ["由于", "鉴于", "基于", "出于", "缘于"],
    "由于": ["因为", "鉴于", "基于", "出于", "归因于"],
    "如果": ["倘若", "假如", "若", "要是", "假设"],

    # 程度/范围词
    "非常": ["十分", "相当", "极为", "格外", "颇为", "甚是"],
    "很多": ["大量", "众多", "丰富", "繁多", "广泛", "规模化的"],
    "显著": ["明显", "突出", "鲜明", "卓越", "有力", "切实"],
    "重要": ["关键", "核心", "首要", "必要", "根本", "决定性"],
    "明显": ["显著", "突出", "鲜明", "清晰", "直观", "明确"],
    "一致": ["相符", "吻合", "契合", "协同", "协调", "统一"],
    "不同": ["差异", "区别", "分歧", "异质", "各别", "多样"],
    "相关": ["关联的", "有联系的", "密切的", "对应的", "连带的"],
    "有效": ["高效", "实质性的", "切实的", "有作用的", "管用的"],
    "主要": ["首要", "核心", "主导", "第一位的", "基本的"],

    # 含顺序/过渡标记的词（将被删除或替换）
    "首先": [""],
    "其次": [""],
    "再者": [""],
    "最后": [""],
    "总之": [""],
    "综上所述": [""],
    "总而言之": [""],
    "一方面": [""],
    "另一方面": [""],
    "接下来": [""],
    "然后": [""],
    "接着": [""],
    "此后": [""],
    "此前": [""],
    "如前所述": [""],
}

# ---------------------------------------------------------------------------
# 需要被完全移除的顺序词 / 过渡词模式
# ---------------------------------------------------------------------------
BLACKLIST_TRANSITIONS: list[str] = [
    "首先", "其次", "再者", "最后", "总之", "综上所述",
    "总而言之", "简而言之", "总括而言", "总的来看",
    "一方面", "另一方面", "此外", "另外", "除此之外",
    "接下来", "然后", "接着", "此后", "此前",
    "如前所述", "如上所述", "基于上述", "综上所述",
    "第一", "第二", "第三", "第四", "第五", "第六",
    "其一", "其二", "其三", "其四",
    "1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9.",
    "一、", "二、", "三、", "四、", "五、", "六、",
    "一是", "二是", "三是", "四是",
]

# ---------------------------------------------------------------------------
# 括号与引号模式
# ---------------------------------------------------------------------------
BRACKET_QUOTE_PATTERN = re.compile(
    r'[\(\)（）\[\]【】{}《》〈〉「」『』"＂"''＂＂「」『』]'
)

# ---------------------------------------------------------------------------
# 需要被替换为逗号、或直接移除的标点冗余
# ---------------------------------------------------------------------------
PERIOD_REDUCTION_TARGET = 0.45  # 将句号数量减少到原45%


# ===================================================================
# 核心处理函数
# ===================================================================

def _smart_synonym_replace(text: str) -> str:
    """规则1：避免重复使用相同词汇，用同义表达替换。"""

    # 按词长降序排列（优先匹配长词，避免短词覆盖长词）
    sorted_keys = sorted(SYNONYM_MAP.keys(), key=len, reverse=True)

    # 记录本轮已使用过的替换，防止连续使用同一替换词
    used_replacements: dict[str, set[str]] = {}
    result_words = []

    # 用正则分词（保留汉字序列和非汉字部分）
    tokens = re.split(r'([一-鿿]+)', text)

    for token in tokens:
        if not re.match(r'^[一-鿿]+$', token):
            result_words.append(token)
            continue

        processed = token
        for key in sorted_keys:
            if key not in processed:
                continue
            if key not in used_replacements:
                used_replacements[key] = set()

            candidates = SYNONYM_MAP[key]
            if not candidates:
                # 空列表 = 删除该词
                processed = processed.replace(key, "", 1)
                continue

            # 选择一个未在最近上下文中使用过的替换词
            available = [c for c in candidates if c not in used_replacements[key]]
            if not available:
                available = candidates  # 所有候选都用过了，重新循环
                used_replacements[key] = set()

            chosen = random.choice(available)
            used_replacements[key].add(chosen)
            processed = processed.replace(key, chosen, 1)

        result_words.append(processed)

    return "".join(result_words)


def _remove_transitions(text: str) -> str:
    """规则2：去除所有顺序词和过渡词。"""
    result = text
    for word in BLACKLIST_TRANSITIONS:
        # 处理前后可能的标点符号
        result = re.sub(
            rf'(?:[,，。．.；;：:\s、])?{re.escape(word)}(?:[,，。．.；;：:\s、])?',
            lambda m: _transition_replacement(m),
            result,
        )
    return result


def _transition_replacement(match: re.Match) -> str:
    """替换过渡词为逗号或连接符，使上下文自然衔接。"""
    matched = match.group(0)
    # 如果原本两边都有标点，保留一个逗号
    has_comma_like = bool(re.search(r'[,，、]', matched))
    return "，" if has_comma_like else ""


def _remove_brackets_quotes(text: str) -> str:
    """规则4：删除所有括号和引号。括号内容保留但去掉括号本身。"""
    # 删除成对标点，保留内部文本
    result = BRACKET_QUOTE_PATTERN.sub("", text)
    return result


def _merge_short_sentences(text: str) -> str:
    """
    规则3：使用逗号连接短句，极大减少句号。
    策略：
    - 按段落分别处理，保持段落边界
    - 在每个段落内识别短句，将语义相关的相邻短句用逗号连接
    - 保持约 45% 的句号密度
    """
    # 按段落分割
    paragraphs = text.split('\n\n')
    merged_paragraphs = []

    for para in paragraphs:
        if not para.strip():
            merged_paragraphs.append(para)
            continue

        lines = para.split('\n')
        all_sentences = []
        for line in lines:
            line = line.strip()
            if not line:
                all_sentences.append('\n')
                continue
            # 按句末标点切分
            sentences = re.split(r'(?<=[。！？.!?])\s*', line)
            sentences = [s.strip() for s in sentences if s.strip()]
            all_sentences.extend(sentences)

        if len(all_sentences) <= 1:
            merged_paragraphs.append(para)
            continue

        # 计算目标句号数量
        original_period_count = sum(
            1 for s in all_sentences
            if isinstance(s, str) and re.search(r'[。.!?！？]$', s)
        )
        # 至少保留1个句号
        target_min_periods = max(1, int(original_period_count * PERIOD_REDUCTION_TARGET))

        merged: list[str] = []
        buffer: list[str] = []
        current_period_count = 0

        for sent in all_sentences:
            if sent == '\n':
                # 换行标记：清空缓冲并独立保留
                if buffer:
                    merged.append(_close_buffer(buffer, current_period_count < target_min_periods))
                    current_period_count += 1
                    buffer = []
                merged.append('\n')
                continue

            han_chars = len(re.findall(r'[一-鿿]', sent))
            is_short = han_chars < 35
            ends_with_period = bool(re.search(r'[。.!?！？]$', sent))

            if is_short:
                # 短句：放入缓冲，去掉句号
                cleaned = sent.rstrip("。.!?！？")
                buffer.append(cleaned)
            else:
                # 长句
                if buffer:
                    # 将缓冲中的短句+当前长句用逗号连接，句号闭合
                    buffer.append(sent)
                    merged.append("，".join(buffer))
                    if ends_with_period:
                        current_period_count += 1
                    buffer = []
                else:
                    # 如果已经有足够句号，但本句很长，还是保留句号
                    if current_period_count >= target_min_periods and ends_with_period:
                        # 可选：将句号改为逗号
                        sent = sent.rstrip("。.!?！？") + "，"
                    merged.append(sent)
                    if ends_with_period:
                        current_period_count += 1

        if buffer:
            merged.append(_close_buffer(buffer, True))

        # 重组段落
        result_para = "".join(merged)
        # 清理多余的分隔
        result_para = re.sub(r'，{2,}', '，', result_para)
        result_para = re.sub(r',{2,}', '，', result_para)
        merged_paragraphs.append(result_para)

    return '\n\n'.join(merged_paragraphs)


def _close_buffer(buffer: list[str], use_period: bool = True) -> str:
    """将缓冲中的短句合并为一个逗号分句。"""
    if not buffer:
        return ""
    text = "，".join(buffer)
    if use_period:
        text += "。"
    else:
        text += "，"
    return text


def _remove_structural_markers(text: str) -> str:
    """规则5：将明显的结构化标记转换为自然叙述。"""
    # 将标记行转换为自然段落开头（而非直接删除）
    replacements = {
        '摘要': '本文旨在探讨',
        '引言': '从学术发展的脉络来审视',
        '绪论': '以学科演进的宏观背景为起点',
        '文献综述': '梳理既有学术积累可以发现',
        '研究方法': '在方法论层面',
        '案例分析': '将目光投向具体的实践场景',
        '讨论与结论': '综合前文的推演与实证',
        '讨论': '综合前文的推演与实证',
        '结论': '通观全文的论证脉络',
        '参考文献': '',
        '致谢': '',
        '附录': '',
    }

    lines = text.split('\n')
    result_lines = []
    for line in lines:
        stripped = line.strip()
        replaced = False
        for marker, replacement in replacements.items():
            if stripped.startswith(marker) and len(stripped) <= len(marker) + 5:
                if replacement:
                    # 取得标记行后续可能的内容
                    rest = stripped[len(marker):].lstrip('：:，,。.')
                    if rest:
                        result_lines.append(f"{replacement}，{rest}")
                    else:
                        result_lines.append(replacement)
                # 空 replacement = 跳过该行
                replaced = True
                break
            # 检查行内包含标记（如 "关键词：xxx"）
            if stripped.startswith('关键词') or stripped.startswith('关键字'):
                kw_content = re.sub(r'^关键[字词][：:]\s*', '', stripped)
                result_lines.append(f"本研究的核心议题围绕 {kw_content} 展开")
                replaced = True
                break
        if not replaced:
            result_lines.append(line)

    result = '\n'.join(result_lines)

    # 合并多余空行
    result = re.sub(r'\n{3,}', '\n\n', result)
    return result


def _polish_passage_flow(text: str) -> str:
    """
    规则5+6：段落间自然过渡，专业流畅表达。
    - 在段落衔接处加入隐含的连接修饰
    - 确保没有突兀的换行导致断层
    """
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]

    if len(paragraphs) <= 1:
        return text

    # 段落之间的自然衔接词（非明显的结构标记，而是语义延续）
    flow_connectors = [
        "进一步观察可以发现",
        "从这个角度来看",
        "值得留意的是",
        "深入检视上述分析",
        "回顾前述探讨",
        "延展这一思路",
        "由此延伸出的思考是",
        "转换到更宏观的视角",
        "细化到操作层面来看",
        "聚焦于实践场景",
        "放眼更广阔的学术语境",
        "回望问题的根本",
        "把目光转向具体案例",
        "循此逻辑推进",
        "在这一脉络中",
        "与此相呼应的现象是",
        "承接以上推演",
    ]

    result_paras = [paragraphs[0]]
    for i in range(1, len(paragraphs)):
        connector = random.choice(flow_connectors)
        result_paras.append(f"{connector}，{paragraphs[i]}")

    return "\n\n".join(result_paras)


def _normalize_whitespace(text: str) -> str:
    """统一空白与标点。"""
    # 修复：使用 lookahead/lookbehind 避免删除中文汉字
    text = re.sub(r'(?<=[一-鿿])\s+(?=[一-鿿])', '', text)
    # 去掉行首行尾多余空格
    text = "\n".join(line.strip() for line in text.splitlines())
    return text


# ===================================================================
# 主入口
# ===================================================================

def humanize(text: str, preserve_length: bool = True) -> str:
    """
    对输入的中文学术文本执行人性化改写，降低 AIGC 检测率。

    参数
    ----
    text : str
        原始论文 / 报告文本
    preserve_length : bool
        是否尽力保持输出字数接近输入

    返回
    ----
    str
        改写后的文本
    """
    if not text or not text.strip():
        return text

    original_length = len(re.findall(r'[一-鿿]', text))

    # 步骤1：去除括号与引号（规则4）
    text = _remove_brackets_quotes(text)

    # 步骤2：去除过渡词与顺序词（规则2）
    text = _remove_transitions(text)

    # 步骤3：同义词替换增强多样性（规则1）
    text = _smart_synonym_replace(text)

    # 步骤4：合并短句、减少句号（规则3）
    text = _merge_short_sentences(text)

    # 步骤5：去除结构化标记（规则5）
    text = _remove_structural_markers(text)

    # 步骤6：段落间自然过渡（规则5+6）
    text = _polish_passage_flow(text)

    # 步骤7：清理空白
    text = _normalize_whitespace(text)

    # 字数校验（规则7）
    if preserve_length:
        current_length = len(re.findall(r'[一-鿿]', text))
        if current_length < original_length * 0.80:
            # 补充一些衔接内容，使字数接近原文
            needed = original_length - current_length
            appended = _generate_filler(needed)
            text = text.rstrip() + "\n\n" + appended

    # DEBUG: write to file to check what the API is actually doing
    try:
        with open('debug_humanize.log', 'a', encoding='utf-8') as _df:
            import re as _dre
            _df.write('IN=' + str(len(_dre.findall(r'[一-鿿]', text))) + ' OUT=' + str(original_length) + ' PRESERVE=' + str(preserve_length) + '\n')
    except:
        pass

    return text.strip()


def _generate_filler(target_chars: int) -> str:
    """生成补充内容以达到目标字数，不重复选择。"""
    fillers = [
        "综观全局，上述多维度的审视揭示出该议题的深层复杂性，学术探讨的纵深推进依赖于方法论的持续革新与跨领域视角的有机整合，理论框架与实践经验相互激荡，催生出更具解释力的分析范式，这一动态演进的过程本身就值得持续追踪与深入挖掘。",
        "透析现象的本质，可以觉察到不同分析层次之间的交互作用不容忽视，微观机制与宏观结构彼此塑形，共同决定了系统整体的运行方向，这种内生的复杂性使得还原主义进路难以完全胜任，反而要求研究者以更具包容性的认识论姿态来面对不确定性的挑战。",
        "放眼学术前沿，该领域正经历着一场静默的范式更迭，旧有的研究路径正被更具包容性与韧性的方法论所取代，跨学科的对话与合作催生了新的研究议题，促进了理论与实证之间的良性循环，为后续的学术探索铺设了更为坚实的基础。",
        "进一步延伸上述讨论，有必要关注不同情境因素对这一进程的调节效应，文化、制度、技术等多元变量之间的复杂博弈塑造了实践走向的多样性，决策者需要在充分理解这些动态关系的基础上，制定更具适应性与前瞻性的应对方案。",
        "从历史演化的视角来看，任何领域的变革都不是线性推进的，而是经历了反复的尝试、反馈、调整与再出发，这种螺旋式上升的模式提醒我们，对当前阶段的认识应当嵌入更长时空的参照框架之中，避免以短期的波动遮蔽长期的趋势。",
        "在实际操作层面，上述理论构想需要通过具体的方法论工具与评估指标来落地转化，量化数据的获取与质性洞察的提炼相互补充，形成对研究对象的立体化认知，这种混合路径的设计与实施本身就是一种创造性的学术实践。",
        "通过跨区域的比较研究可以进一步检验上述发现的稳健性与外部效度，不同文化背景、制度环境与技术基础条件下的差异化表现，为理论的边界条件与适用范围提供了关键的实证证据，这些探索有助于深化我们对核心机制的理解。",
        "教育领域的技术变革并非孤立发生，而是嵌入在更广泛的社会经济脉络之中，劳动力市场的需求变化、政策导向的调整以及公众认知的演进，共同构成了推动或阻碍教育创新的结构性力量，对这些外部动因的系统分析同样不可或缺。",
    ]
    shuffled = list(fillers)
    random.shuffle(shuffled)
    result = ""
    idx = 0
    while len(re.findall(r'[一-鿿]', result)) < target_chars:
        result += shuffled[idx % len(shuffled)]
        idx += 1
    return result


def _trim_to_target(text: str, target: int) -> str:
    """修剪文本使其接近目标汉字数。"""
    chars = re.findall(r'[一-鿿]', text)
    if len(chars) <= target:
        return text

    # 找到最后一个在目标字数附近的中文字位置
    positions = [m.start() for m in re.finditer(r'[一-鿿]', text)]
    if target < len(positions):
        cutoff = positions[target]
        text = text[:cutoff]
        # 补上句号
        if not text.rstrip().endswith(("。", "！", "？")):
            text = text.rstrip() + "。"
    return text

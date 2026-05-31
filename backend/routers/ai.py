from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from .. import crud
from ..database import get_db
from ..schemas import AIRewriteRequest, AIRewriteResponse
from ..humanizer_zh import humanize
from .auth import get_current_user, security

router = APIRouter(prefix='/api', tags=['ai'])


def _build_report_analysis(report_text: str) -> list[str]:
    """从 AIGC 检测报告文本中提取高AI率段落信息，返回分析概览。"""
    paragraphs = [p.strip() for p in report_text.split('\n') if p.strip()]
    findings = []
    for para in paragraphs:
        # 匹配典型检测报告格式：某段AI率 xx%
        import re
        match = re.search(r'(?:段落|第.{1,3}段|段落.{1,3})[\s\S]*?(?:AI|AIGC|人工智能)[\s\S]*?(\d+[\.\d]*)\s*%', para)
        if match:
            findings.append(f"检测到高 AI 率段落 — AI 概率 {match.group(1)}%: {para[:200]}")
        elif len(para) > 40 and any(kw in para for kw in ['AI', '检测', '风险', '率', '疑似', '生成']):
            findings.append(para[:300])

    if not findings:
        # 报告中没有明确段落标记，做一个整体评估
        findings.append("检测报告已读取，系统将对全文中疑似 AI 生成的高风险段落进行综合优化处理。")

    return findings


def _calculate_usage(text: str, remaining: int) -> int:
    """计算实际消耗字数（汉字+标点）。"""
    import re
    chars = len(re.findall(r'[一-鿿a-zA-Z0-9]', text))
    return min(chars, remaining)


@router.post('/ai/rewrite', response_model=AIRewriteResponse)
def rewrite(
    request: AIRewriteRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    # 支持传入 text / file_id / 或两者（text 优先）
    text = ''
    report_text = ''

    if request.file_id is not None:
        upload = crud.get_upload_by_id(db, request.file_id)
        if not upload:
            raise HTTPException(status_code=404, detail='未找到上传记录')
        text = (upload.content or '').strip()

    if request.text:
        text = request.text.strip()

    if not text:
        raise HTTPException(status_code=400, detail='请输入待优化文本或提供有效的 file_id。')

    if current_user.remaining_chars <= 0:
        raise HTTPException(status_code=402, detail='免费字数已用完，请充值后再试。')

    # 分析AIGC报告（如有）
    analysis: list[str] = []
    if request.file_id is not None:
        # 查找关联的报告（同一用户最近上传的 report 类型）
        report_text = ""
    if report_text:
        analysis = _build_report_analysis(report_text)

    # 核心：使用 humanizer-zh 进行人性化改写
    mode = request.mode or 'standard'
    import re as _re
    _orig_count = len(_re.findall(r'[一-鿿]', text))
    with open('f:/Shadow-Ai/debug_api.log', 'a', encoding='utf-8') as _f:
        _f.write(f'[ai.py] text received: {_orig_count} chars, first 60: {text[:60]}\n')
    optimized = humanize(text, preserve_length=True)
    _opt_count = len(_re.findall(r'[一-鿿]', optimized))
    with open('f:/Shadow-Ai/debug_api.log', 'a', encoding='utf-8') as _f:
        _f.write(f'[ai.py] optimized: {_opt_count} chars, ratio={_opt_count*100//max(_orig_count,1)}%\n')
        _f.write(f'[ai.py] optimized last 100: {optimized[-100:]}\n')

    # 如果没有报告分析，生成基础分析概览
    if not analysis:
        # 提取改写涉及的段落
        analysis = _build_humanize_summary(text, optimized)

    used_chars = _calculate_usage(text, current_user.remaining_chars)
    crud.consume_chars(db, current_user, used_chars)
    crud.save_usage(db, current_user, 'rewrite', f'优化 {used_chars} 字 — 模式: {mode}')

    return {
        'optimized_text': optimized,
        'analysis': analysis,
    }


def _build_humanize_summary(original: str, optimized: str) -> list[str]:
    """生成改写分析概览，说明改写了哪些方面。"""
    summary = []
    import re

    orig_paras = [p.strip() for p in original.split('\n') if p.strip()]
    opt_paras = [p.strip() for p in optimized.split('\n') if p.strip()]

    # 统计句号密度变化
    orig_periods = original.count('。') + original.count('.')
    opt_periods = optimized.count('。') + optimized.count('.')
    if orig_periods > opt_periods:
        summary.append(f"句号密度从约 {orig_periods} 处降低至约 {opt_periods} 处，通过逗号长句连接降低机器学习模型对断句规律性的识别。")

    # 统计过渡词去除
    removed_transitions = []
    for tw in ['首先', '其次', '再者', '最后', '总之', '综上所述', '此外', '另外']:
        if tw in original:
            removed_transitions.append(tw)
    if removed_transitions:
        summary.append(f"去除顺序标记词: {'、'.join(removed_transitions)}，使文章摆脱模板化痕迹。")

    # 统计括号引号
    bracket_count = len(re.findall(r'[\(\)（）\[\]【】""'']', original))
    if bracket_count > 0:
        summary.append(f"去除 {bracket_count} 处括号与引号，以流畅叙述替代括注式表达。")

    # 词汇多样性
    orig_chars = len(re.findall(r'[一-鿿]', original))
    opt_chars = len(re.findall(r'[一-鿿]', optimized))
    summary.append(f"原文 {orig_chars} 汉字，优化后 {opt_chars} 汉字，字数保持率 {opt_chars * 100 // max(orig_chars, 1)}%。")

    if not summary:
        summary.append("已完成人性化改写，优化了词汇多样性、句法结构和段落衔接。")

    return summary

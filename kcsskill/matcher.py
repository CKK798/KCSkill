"""Small, deterministic bilingual matcher. Scores are ranking signals, not probabilities."""
import re
import math
from .models import Match, Skill

SYNONYMS = {
    "鸿蒙": " harmonyos harmony arkui arkts ", "华为": " harmonyos ", "界面": " ui ux layout ",
    "页面": " ui page frontend ", "开发": " development coding implementation ", "设计稿": " design mockup figma mastergo ",
    "日志": " logs hilog diagnostics ", "崩溃": " crash debugging ", "性能": " performance profiling ",
    "视频": " video media avplayer playback ", "音频": " audio media playback ", "测试": " test testing qa ",
    "文档": " docs documentation writing ", "搜索": " search discovery ", "技能": " skill skills ",
}

STOPWORDS = {
    "帮我", "帮忙", "请问", "一下", "如何", "怎么", "怎样", "需要", "想要", "希望", "可以", "是否",
    "这个", "那个", "相关", "使用", "实现", "进行", "当前", "现在", "一个", "一些", "以及", "之后",
    "里面", "帮我", "用于", "工具", "程序", "代码", "开发", "工作", "任务", "需求", "问题", "方法",
}

PHRASES = (
    "音画不同步", "音视频播放", "视频播放", "商品详情页", "商品列表页", "设计稿还原", "内存泄漏",
    "自动化测试", "性能优化", "日志分析", "崩溃分析", "页面布局", "界面开发", "代码审查", "接口调试",
    "导航转场", "长标题", "技能匹配", "技能搜索", "网页布局", "应用启动", "数据同步",
)


def terms(text: str) -> set[str]:
    expanded = f" {text.casefold()} "
    for key, value in SYNONYMS.items():
        if key in expanded:
            expanded += value
    raw = re.findall(r"[a-z0-9_+#.-]+|[\u3400-\u9fff]+", expanded)
    result: set[str] = set()
    for token in raw:
        if all("\u3400" <= ch <= "\u9fff" for ch in token):
            if len(token) > 1 and token not in STOPWORDS:
                result.add(token)
            result.update(token[i:i + 2] for i in range(len(token) - 1)
                          if token[i:i + 2] not in STOPWORDS)
        else:
            result.update(part for part in re.split(r"[^a-z0-9_+#]+", token) if len(part) > 1)
    for phrase in PHRASES:
        if phrase in expanded:
            result.add(phrase)
    return result


def match_skills(query: str, skills: list[Skill], limit: int = 3) -> list[Match]:
    q = terms(query)
    if not q:
        return []
    results: list[Match] = []
    documents = [(terms(skill.name), terms(skill.description)) for skill in skills]
    document_frequency: dict[str, int] = {}
    for name, desc in documents:
        for term in name | desc:
            document_frequency[term] = document_frequency.get(term, 0) + 1
    weights = {}
    for term in q:
        idf = math.log(1 + (len(skills) + 1) / (1 + document_frequency.get(term, 0)))
        cjk_bigram = len(term) == 2 and all("\u3400" <= char <= "\u9fff" for char in term)
        weights[term] = idf * (0.65 if cjk_bigram else 1.2 if len(term) > 2 else 1.0)
    total_weight = sum(weights.values()) or 1.0
    for skill, (name, desc) in zip(skills, documents):
        title_hits, desc_hits = q & name, q & desc
        matched_weight = sum(weights[t] * (2.2 if t in title_hits else 0.0) +
                             weights[t] * (1.0 if t in desc_hits else 0.0) for t in q)
        score = min(1.0, matched_weight / (total_weight * 2.2))
        if query.casefold().strip() in skill.name.casefold():
            score = min(1.0, score + 0.12)
        if score < 0.16:
            continue
        reasons = []
        if title_hits:
            visible = sorted(title_hits, key=lambda t: (-weights[t], t))[:5]
            reasons.append("名称命中：" + ", ".join(visible))
        if desc_hits:
            visible = sorted(desc_hits, key=lambda t: (-weights[t], t))[:6]
            reasons.append("描述命中：" + ", ".join(visible))
        results.append(Match(skill, score, tuple(reasons)))
    return sorted(results, key=lambda m: (-m.score, m.skill.name.casefold()))[:limit]

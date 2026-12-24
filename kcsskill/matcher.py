"""Small, deterministic bilingual matcher. Scores are ranking signals, not probabilities."""
import re
from .models import Match, Skill

SYNONYMS = {
    "鸿蒙": " harmonyos harmony arkui arkts ", "华为": " harmonyos ", "界面": " ui ux layout ",
    "页面": " ui page frontend ", "开发": " development coding implementation ", "设计稿": " design mockup figma mastergo ",
    "日志": " logs hilog diagnostics ", "崩溃": " crash debugging ", "性能": " performance profiling ",
    "视频": " video media avplayer playback ", "音频": " audio media playback ", "测试": " test testing qa ",
    "文档": " docs documentation writing ", "搜索": " search discovery ", "技能": " skill skills ",
}


def terms(text: str) -> set[str]:
    expanded = f" {text.casefold()} "
    for key, value in SYNONYMS.items():
        if key in expanded:
            expanded += value
    raw = re.findall(r"[a-z0-9_+#.-]+|[\u3400-\u9fff]+", expanded)
    result = {t for t in raw if len(t) > 1}
    for token in raw:
        if token and all("\u3400" <= ch <= "\u9fff" for ch in token):
            result.update(token[i:i + 2] for i in range(len(token) - 1))
    return result


def match_skills(query: str, skills: list[Skill], limit: int = 10) -> list[Match]:
    q = terms(query)
    if not q:
        return []
    results: list[Match] = []
    for skill in skills:
        name, desc = terms(skill.name), terms(skill.description)
        title_hits, desc_hits = q & name, q & desc
        score = min(1.0, len(title_hits) / len(q) * 0.68 + len(desc_hits) / len(q) * 0.32)
        if query.casefold().strip() in skill.name.casefold():
            score = min(1.0, score + 0.12)
        if score < 0.10:
            continue
        reasons = []
        if title_hits:
            reasons.append("名称命中：" + ", ".join(sorted(title_hits)))
        if desc_hits:
            reasons.append("描述命中：" + ", ".join(sorted(desc_hits)))
        results.append(Match(skill, score, tuple(reasons)))
    return sorted(results, key=lambda m: (-m.score, m.skill.name.casefold()))[:limit]

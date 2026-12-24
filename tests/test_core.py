import tempfile
import unittest
from pathlib import Path

from kcsskill.catalog import scan_roots
from kcsskill.matcher import match_skills, terms
from kcsskill.models import Skill


SCENARIOS = [
    ("arkui", "做一个 HarmonyOS ArkUI 页面布局"), ("arkui", "鸿蒙界面组件开发"), ("arkui", "implement an ArkTS UI page"),
    ("logs", "分析 HiLog 日志和崩溃"), ("logs", "debug crash diagnostics from logs"), ("logs", "鸿蒙日志排查"),
    ("media", "排查 AVPlayer 视频播放"), ("media", "audio playback media issue"), ("media", "音视频播放实现"),
    ("design", "把 MasterGo 设计稿转换成 ArkUI"), ("design", "Figma mockup to UI implementation"), ("design", "鸿蒙设计稿还原"),
    ("performance", "分析应用性能和内存"), ("performance", "profile UI performance"), ("performance", "性能 profiling 优化"),
    ("docs", "生成项目技术文档"), ("docs", "write documentation for a repository"), ("docs", "文档编写整理"),
    ("web", "实现前端网页页面"), ("web", "build a web frontend interface"), ("web", "网页 UI layout"),
    ("tests", "为功能编写自动化测试"), ("tests", "test automation QA"), ("tests", "验证代码单元测试"),
    ("automation", "自动化处理文件和重复任务"), ("automation", "automate repetitive workflow"), ("automation", "脚本自动化工作流"),
    ("discovery", "寻找适合任务的 Skill"), ("discovery", "discover skills for coding"), ("discovery", "技能搜索和匹配"),
]

SKILLS = [
    Skill("arkui", "ArkUI UI Development", "HarmonyOS ArkUI ArkTS UI layout page component frontend implementation"),
    Skill("logs", "Log Diagnostics", "HiLog logs diagnostics crash debugging analysis"),
    Skill("media", "Media Playback", "AVPlayer media video audio playback troubleshooting"),
    Skill("design", "Design Conversion", "MasterGo Figma design mockup convert ArkUI implementation"),
    Skill("performance", "Performance Profiling", "application performance memory profiling optimization"),
    Skill("docs", "Documentation", "project technical documentation writing"),
    Skill("web", "Web Frontend", "web frontend page interface UI layout development"),
    Skill("tests", "Test Automation", "test automation QA unit testing verification"),
    Skill("automation", "Workflow Automation", "automate repetitive tasks files scripts workflow"),
    Skill("discovery", "Skill Discovery", "search find match relevant skills for tasks"),
]


class CoreTests(unittest.TestCase):
    def test_chinese_text_produces_search_terms(self):
        self.assertTrue(terms("鸿蒙 UI 页面"))

    def test_ranked_results_have_explanations(self):
        result = match_skills("ArkUI UI page implementation", SKILLS)
        self.assertTrue(result)
        self.assertTrue(result[0].reasons)

    def test_unrelated_query_returns_no_match(self):
        self.assertEqual(match_skills("天气预报", SKILLS), [])

    def test_catalog_reads_metadata_and_ignores_oversized_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            valid = root / "one" / "SKILL.md"
            valid.parent.mkdir()
            valid.write_text("---\nname: Example\ndescription: Useful skill\n---\n", encoding="utf-8")
            large = root / "large" / "SKILL.md"
            large.parent.mkdir()
            large.write_bytes(b"x" * (1024 * 1024 + 1))
            skills = scan_roots([root])
            self.assertEqual([s.name for s in skills], ["Example"])

    def test_fixed_30_scenario_hit_at_3_target(self):
        hits = sum(any(m.skill.id == expected for m in match_skills(query, SKILLS, limit=3))
                   for expected, query in SCENARIOS)
        self.assertGreaterEqual(hits / len(SCENARIOS), 0.80)


if __name__ == "__main__":
    unittest.main()

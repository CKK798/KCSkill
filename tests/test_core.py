import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from kcsskill.catalog import discover_roots, scan_roots
from kcsskill.cli import run
from kcsskill.matcher import match_skills, terms
from kcsskill.models import Skill
from kcsskill.providers.tencent import ProviderError, search as search_tencent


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

    def test_project_root_is_scanned_and_invalid_path_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            skill_file = root / ".agents" / "skills" / "layout" / "SKILL.md"
            skill_file.parent.mkdir(parents=True)
            skill_file.write_text("---\nname: ArkUI Layout\ndescription: HarmonyOS UI layout\n---\n", encoding="utf-8")
            result = run("ArkUI layout", project_root=root)
            self.assertEqual(result["local_matches"][0]["skill"]["name"], "ArkUI Layout")
        with self.assertRaises(ValueError):
            run("ArkUI", project_root=Path(tempfile.gettempdir()) / "missing-kcsskill-folder")

    def test_scans_multiple_agent_layouts_and_deduplicates_shared_roots(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            files = [root / ".agents/skills/common/SKILL.md", root / ".claude/skills/claude/SKILL.md",
                     root / ".gemini/skills/gemini/SKILL.md", root / ".github/skills/copilot/SKILL.md"]
            for file in files:
                file.parent.mkdir(parents=True)
                file.write_text(f"---\nname: {file.parent.name}\ndescription: test skill\n---\n", encoding="utf-8")
            found = scan_roots(discover_roots(root))
            self.assertTrue({"common", "claude", "gemini", "copilot"}.issubset({item.name for item in found}))
            common = next(item for item in found if item.name == "common")
            self.assertIn("Codex·项目", common.agents)
            self.assertEqual(len(scan_roots(discover_roots(root, "claude"))), 1)

    def test_custom_skills_directory_can_be_scanned(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            skill = root / "unlisted-agent" / "SKILL.md"
            skill.parent.mkdir()
            skill.write_text("---\nname: Custom Agent Skill\ndescription: custom marker\n---\n", encoding="utf-8")
            result = run("custom marker", project_root=root, skill_dirs=[root])
            self.assertEqual(result["local_matches"][0]["skill"]["name"], "Custom Agent Skill")
        with self.assertRaises(ValueError):
            run("task", skill_dirs=[Path(tempfile.gettempdir()) / "missing-kcsskill-skills"])

    @patch("kcsskill.providers.tencent.urlopen")
    def test_tencent_response_is_parsed_and_invalid_shape_is_reported(self, open_url):
        open_url.return_value = BytesIO(
            b'{"code":0,"data":{"skills":[{"slug":"demo","name":"Demo Skill","description":"UI"}]}}')
        result = search_tencent("demo")
        self.assertEqual(result[0].id, "tencent:demo")
        self.assertFalse(result[0].installed)
        open_url.return_value = BytesIO(b'{"code":0,"data":{}}')
        with self.assertRaises(ProviderError):
            search_tencent("demo")

    def test_fixed_30_scenario_hit_at_3_target(self):
        hits = sum(any(m.skill.id == expected for m in match_skills(query, SKILLS, limit=3))
                   for expected, query in SCENARIOS)
        self.assertGreaterEqual(hits / len(SCENARIOS), 0.80)


if __name__ == "__main__":
    unittest.main()

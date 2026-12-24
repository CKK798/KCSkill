import argparse
import json
from pathlib import Path

from .catalog import AGENT_LABELS, discover_roots, scan_roots
from .matcher import match_skills
from .providers.tencent import ProviderError, search as search_online


def run(query: str, online: bool = False, project_root: Path | None = None, agent: str = "all",
        skill_dirs: list[Path] | None = None) -> dict:
    if project_root is not None:
        project_root = project_root.expanduser().resolve()
        if not project_root.is_dir():
            raise ValueError("项目目录不存在或不可访问")
    if agent != "all" and agent not in AGENT_LABELS:
        raise ValueError("不支持的 Agent 类型")
    roots = discover_roots(project_root, agent)
    for skill_dir in skill_dirs or []:
        path = skill_dir.expanduser().resolve()
        if not path.is_dir():
            raise ValueError(f"Skill 目录不存在或不可访问：{path}")
        roots.append((path, "自定义目录"))
    local = scan_roots(roots)
    result = {"query": query, "local_count": len(local),
              "agent": agent, "supported_agents": {"all": "所有目录", **AGENT_LABELS},
              "local_matches": [m.to_dict() for m in match_skills(query, local)],
              "online_searched": online, "online_matches": [], "provider_error": None}
    if online:
        try:
            remote = search_online(query)
            result["online_matches"] = [m.to_dict() for m in match_skills(query, remote)]
        except ProviderError as exc:
            result["provider_error"] = str(exc)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(prog="kcsskill", description="Find relevant local Agent Skills")
    sub = parser.add_subparsers(dest="command", required=True)
    match = sub.add_parser("match", help="match a task description against local Skills")
    match.add_argument("query")
    match.add_argument("--online", action="store_true", help="also search Tencent SkillHub")
    match.add_argument("--project-root", type=Path)
    match.add_argument("--agent", choices=["all", *AGENT_LABELS], default="all")
    match.add_argument("--skills-dir", type=Path, action="append", default=[],
                       help="额外扫描的 Skills 根目录；可重复指定")
    match.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = run(args.query, args.online, args.project_root, args.agent, args.skills_dir)
    except ValueError as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"本地已发现 {result['local_count']} 个 Skill")
        for label, items in (("本地匹配", result["local_matches"]), ("腾讯 SkillHub", result["online_matches"])):
            if items:
                print(f"\n{label}：")
                for item in items:
                    skill = item["skill"]
                    print(f"- {skill['name']} [{item['score']:.2f}] — {'；'.join(item['reasons'])}")
                    print(f"  {skill.get('path') or skill.get('url')}")
        if result["provider_error"]:
            print(f"\n{result['provider_error']}")
        if not result["local_matches"] and not result["online_matches"]:
            print("未找到可靠匹配。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

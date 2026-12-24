"""Read-only adapter for Tencent SkillHub's public skill search API."""
import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from ..models import Skill

API = "https://api.skillhub.cn/api/skills"


class ProviderError(RuntimeError):
    pass


def search(query: str, timeout: float = 8.0, limit: int = 30) -> list[Skill]:
    params = urlencode({"keyword": query, "sortBy": "score", "order": "desc", "page": 1, "pageSize": limit})
    request = Request(f"{API}?{params}", headers={"Accept": "application/json", "User-Agent": "KCSkill/0.1"})
    try:
        with urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read(2_000_000).decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ProviderError(f"腾讯 SkillHub 查询失败：{exc}") from exc
    data = payload.get("data", {})
    rows = data.get("skills", []) if isinstance(data, dict) else []
    result = []
    for row in rows:
        slug = str(row.get("slug", "")).strip()
        if not slug:
            continue
        result.append(Skill(id=f"tencent:{slug}", name=str(row.get("name") or slug),
                            description=str(row.get("description_zh") or row.get("description") or ""),
                            source="Tencent SkillHub", url=f"https://skillhub.cn/skills/{slug}", installed=False,
                            compatibility="目标 Agent 兼容性未验证"))
    return result

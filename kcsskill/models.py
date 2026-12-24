from dataclasses import asdict, dataclass
from typing import Optional


@dataclass(frozen=True)
class Skill:
    id: str
    name: str
    description: str
    path: Optional[str] = None
    source: str = "local"
    url: Optional[str] = None
    installed: bool = True
    compatibility: str = "未验证"
    agents: tuple[str, ...] = ()

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class Match:
    skill: Skill
    score: float
    reasons: tuple[str, ...]

    def to_dict(self) -> dict:
        return {"skill": self.skill.to_dict(), "score": round(self.score, 4), "reasons": list(self.reasons)}

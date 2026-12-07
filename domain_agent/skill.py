"""Reusable research-brief skill, independent of the agent runtime."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class ResearchBrief:
    topic: str
    findings: tuple[str, ...]
    caveats: tuple[str, ...] = ()

    def render_markdown(self) -> str:
        lines = [f"# Research brief: {self.topic}", "", "## Findings"]
        lines.extend(f"- {item}" for item in self.findings)
        lines.extend(["", "## Caveats"])
        lines.extend(f"- {item}" for item in self.caveats)
        return "\n".join(lines) + "\n"


def build_research_brief(topic: str, findings: Iterable[str], caveats: Iterable[str] = ()) -> ResearchBrief:
    clean_findings = tuple(x.strip() for x in findings if x and x.strip())
    if not topic.strip() or not clean_findings:
        raise ValueError("A topic and at least one finding are required.")
    return ResearchBrief(topic.strip(), clean_findings, tuple(x.strip() for x in caveats if x and x.strip()))

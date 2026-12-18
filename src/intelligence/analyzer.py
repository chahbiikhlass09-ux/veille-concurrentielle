"""Couche 5 - Intelligence : analyses (tendances, concurrents, SWOT...)."""
from collections import Counter
from datetime import datetime

from src.common.models import CleanDocument


def keyword_trends(docs: list[CleanDocument]) -> dict[str, int]:
    return dict(Counter(k for d in docs for k in d.keywords).most_common())


def week_of(published: str) -> str | None:
    """'2026-12-15T10:00:00+00:00' -> '2026-W51'. None si la date est absente ou illisible."""
    try:
        d = datetime.fromisoformat(published)
    except (TypeError, ValueError):
        return None
    year, week, _ = d.isocalendar()
    return f"{year}-W{week:02d}"


def keyword_trends_by_week(docs: list[CleanDocument]) -> dict[str, dict[str, int]]:
    """Compte les documents par mot-clé et par semaine : {'2026-W51': {'AI': 2}}."""
    result: dict[str, dict[str, int]] = {}
    for doc in docs:
        week = week_of(doc.published)
        if week is None:
            continue
        counts = result.setdefault(week, {})
        for keyword in doc.keywords:
            counts[keyword] = counts.get(keyword, 0) + 1
    return dict(sorted(result.items()))
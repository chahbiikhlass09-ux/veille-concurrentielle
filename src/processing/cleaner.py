import html
import re

from bs4 import BeautifulSoup

from src.common.models import CleanDocument, RawDocument


def clean_text(raw_text: str | None) -> str:
    if not raw_text:
        return ""
    unescaped = html.unescape(raw_text)
    soup = BeautifulSoup(unescaped, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    text = soup.get_text(separator=" ")
    text = re.sub(r"[\x00-\x1f\x7f]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def normalize_for_comparison(text: str) -> str:
    return re.sub(r"\s+", " ", clean_text(text).lower()).strip()


def find_keywords(text: str, keywords: list[str]) -> list[str]:
    return [k for k in keywords
            if re.search(rf"(?<!\w){re.escape(k)}(?!\w)", text, re.IGNORECASE)]


def process(docs: list[RawDocument], keywords: list[str]) -> list[CleanDocument]:
    unique = {}
    for d in docs:
        title, content = clean_text(d.title), clean_text(d.content)
        if not title and not content:
            continue
        unique[d.url or title.lower()] = CleanDocument(
            d.source, d.url, title, content, d.published,
            find_keywords(f"{title} {content}", keywords))
    return list(unique.values())

"""A deterministic ingestion component. Accept an already fetched search page."""
from hashlib import sha256
from haystack import Document, component


def text(value):
    return value.strip() if isinstance(value, str) else ""


@component
class SocialSearchDocuments:
    """Convert a RedNote or WeChat search response into deduplicated documents."""

    @component.output_types(documents=list[Document], skipped=int, next_cursor=str)
    def run(self, page: dict, capability: str):
        if capability not in ("xiaohongshu.notes.search", "wechat.posts.search"):
            raise ValueError("Expected a RedNote or WeChat search page")
        if not isinstance(page, dict) or page.get("code", "ok") != "ok":
            raise ValueError("Unsuccessful search response")
        data = page.get("data")
        if not isinstance(data, dict) or not isinstance(data.get("items"), list):
            raise ValueError("Expected data.items as a list")
        seen = set()
        documents = []
        for item in data["items"]:
            if not isinstance(item, dict):
                continue
            title = text(item.get("title"))
            summary = text(item.get("description")) or text(item.get("desc")) or text(item.get("text"))
            identity = next((str(item[k]).strip() for k in ("id", "note_id", "article_id")
                             if type(item.get(k)) in (str, int) and str(item[k]).strip()), "")
            if not identity or identity in seen or not (title or summary):
                continue
            seen.add(identity)
            documents.append(Document(
                id=sha256((capability + ":" + identity).encode()).hexdigest(),
                content="\n".join(dict.fromkeys(filter(None, [title, summary]))),
                meta={"source": capability, "source_id": identity},
            ))
        pagination = page.get("page")
        cursor = pagination.get("next_cursor") if isinstance(pagination, dict) else None
        return {"documents": documents, "skipped": len(data["items"]) - len(documents),
                "next_cursor": str(cursor) if type(cursor) in (str, int) else ""}

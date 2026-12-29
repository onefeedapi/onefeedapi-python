"""Run a local ingestion pipeline with a synthetic response, without credentials."""
from haystack import Pipeline
from haystack.components.writers import DocumentWriter
from haystack.document_stores.in_memory import InMemoryDocumentStore
from haystack.document_stores.types import DuplicatePolicy
from onefeedapi_haystack import SocialSearchDocuments


def build(store):
    pipe = Pipeline()
    pipe.add_component("convert", SocialSearchDocuments())
    pipe.add_component("write", DocumentWriter(document_store=store, policy=DuplicatePolicy.SKIP))
    pipe.connect("convert.documents", "write.documents")
    return pipe


if __name__ == "__main__":
    store = InMemoryDocumentStore()
    pipe = build(store)
    page = {"code": "ok", "data": {"items": [
        {"id": "A", "title": "City walks", "desc": "A short walk around the lake"},
        {"id": "A", "title": "City walks"},
        {"id": "B", "title": "City walks", "desc": "An evening route through the market"},
    ]}}
    for _ in range(2):
        result = pipe.run({"convert": {"page": page, "capability": "xiaohongshu.notes.search"}})
        print("Written:", result["write"]["documents_written"], "Stored:", store.count_documents())
    store.shutdown()

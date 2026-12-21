"""Retriever interface. Start with keyword search; swap for a vector store (pgvector, Vertex AI Search,
OpenSearch) behind the same function signature."""

from dataclasses import dataclass


@dataclass
class Doc:
    id: str
    text: str


DOCS: list[Doc] = [
    Doc("doc-1", "Replace these with your real documents or a vector store query."),
]


def retrieve(query: str, k: int = 4) -> list[Doc]:
    words = set(query.lower().split())
    scored = sorted(DOCS, key=lambda d: -len(words & set(d.text.lower().split())))
    return scored[:k]

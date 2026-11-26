"""Two-stage multi-vector page retrieval fused with text retrieval."""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path

Vector = list[float]


def unit(v: Vector) -> Vector:
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


def dot(a: Vector, b: Vector) -> float:
    return sum(x * y for x, y in zip(a, b))


def mean(vectors: list[Vector]) -> Vector:
    return unit([sum(c) / len(vectors) for c in zip(*vectors)])


@dataclass
class Page:
    id: str
    patches: list[Vector]
    text_vector: Vector
    image_path: str


class PageIndex:
    def __init__(self, pages: list[Page]) -> None:
        self.pages = {p.id: p for p in pages}
        self.pooled = {p.id: mean([unit(v) for v in p.patches]) for p in pages}

    def visual(self, query_tokens: list[Vector], shortlist: int = 10) -> list[str]:
        q = [unit(v) for v in query_tokens]
        coarse = sorted(self.pages, key=lambda i: dot(mean(q), self.pooled[i]), reverse=True)[:shortlist]

        def maxsim(page_id: str) -> float:
            patches = [unit(v) for v in self.pages[page_id].patches]
            return sum(max(dot(t, p) for p in patches) for t in q)

        return sorted(coarse, key=maxsim, reverse=True)

    def textual(self, query_vector: Vector) -> list[str]:
        q = unit(query_vector)
        return sorted(self.pages, key=lambda i: dot(q, unit(self.pages[i].text_vector)), reverse=True)

    def search(self, query_tokens: list[Vector], query_vector: Vector, k: int = 2, rrf_k: int = 60) -> list[str]:
        scores: dict[str, float] = {}
        for ranking in (self.visual(query_tokens), self.textual(query_vector)):
            for rank, page_id in enumerate(ranking, 1):
                scores[page_id] = scores.get(page_id, 0) + 1 / (rrf_k + rank)
        return sorted(scores, key=scores.get, reverse=True)[:k]


def vlm_request(question: str, pages: list[Page]) -> dict:
    """Provider-neutral payload for a vision-language model."""
    return {"instruction": "Answer only from the attached pages and cite page ids.",
            "question": question,
            "images": [{"page_id": p.id, "path": p.image_path} for p in pages]}


if __name__ == "__main__":
    raw = json.loads(Path(__file__).with_name("pages.json").read_text(encoding="utf-8"))
    index = PageIndex([Page(**p) for p in raw["pages"]])
    query = raw["query"]
    hits = index.search(query["tokens"], query["vector"])
    print(vlm_request(query["text"], [index.pages[h] for h in hits]))

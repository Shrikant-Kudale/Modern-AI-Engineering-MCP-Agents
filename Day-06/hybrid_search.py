"""BM25 + dense retrieval fused with RRF and an optional reranker."""
from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Callable

Embed = Callable[[str], list[float]]
Rerank = Callable[[str, str], float]


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+(?:[-.][a-z0-9]+)*", text.lower())


def trigram_embed(text: str, dim: int = 256) -> list[float]:
    vec = [0.0] * dim
    padded = f"  {text.lower()}  "
    for i in range(len(padded) - 2):
        slot = int(hashlib.md5(padded[i:i + 3].encode()).hexdigest(), 16) % dim
        vec[slot] += 1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


class BM25:
    def __init__(self, docs: dict[str, str], k1: float = 1.5, b: float = 0.75) -> None:
        if not docs:
            raise ValueError("BM25 needs at least one document")
        self.k1, self.b = k1, b
        self.tf = {i: Counter(tokenize(t)) for i, t in docs.items()}
        self.length = {i: sum(c.values()) for i, c in self.tf.items()}
        self.avg = sum(self.length.values()) / len(docs) or 1.0
        df = Counter(term for c in self.tf.values() for term in c)
        self.idf = {t: math.log(1 + (len(docs) - n + 0.5) / (n + 0.5)) for t, n in df.items()}

    def rank(self, query: str, n: int = 20) -> list[str]:
        scores: dict[str, float] = {}
        for doc, counts in self.tf.items():
            norm = self.k1 * (1 - self.b + self.b * self.length[doc] / self.avg)
            score = sum(self.idf.get(t, 0) * counts[t] * (self.k1 + 1) / (counts[t] + norm)
                        for t in tokenize(query) if counts[t])
            if score > 0:
                scores[doc] = score
        return sorted(scores, key=scores.get, reverse=True)[:n]


def rrf(rankings: list[list[str]], weights: list[float] | None = None, k: int = 60) -> list[tuple[str, float]]:
    weights = weights or [1.0] * len(rankings)
    fused: dict[str, float] = {}
    for ranking, weight in zip(rankings, weights):
        for rank, doc in enumerate(ranking, start=1):
            fused[doc] = fused.get(doc, 0.0) + weight / (k + rank)
    return sorted(fused.items(), key=lambda item: (-item[1], item[0]))


class HybridRetriever:
    def __init__(self, docs: dict[str, str], embed: Embed = trigram_embed) -> None:
        self.docs, self.embed = docs, embed
        self.bm25 = BM25(docs)
        self.vectors = {i: embed(t) for i, t in docs.items()}

    def dense(self, query: str, n: int = 20) -> list[str]:
        q = self.embed(query)
        sim = lambda i: sum(a * b for a, b in zip(q, self.vectors[i]))
        return sorted(self.docs, key=sim, reverse=True)[:n]

    def search(self, query: str, k: int = 3, rerank: Rerank | None = None) -> list[str]:
        candidates = [d for d, _ in rrf([self.bm25.rank(query), self.dense(query)])][: max(k * 5, 10)]
        if rerank:
            candidates.sort(key=lambda d: rerank(query, self.docs[d]), reverse=True)
        return candidates[:k]


def overlap_reranker(query: str, doc: str) -> float:
    q, d = set(tokenize(query)), set(tokenize(doc))
    return len(q & d) / (len(q) or 1)


def load_corpus(path: Path) -> dict[str, str]:
    rows = (json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip())
    return {row["id"]: row["text"] for row in rows}


if __name__ == "__main__":
    engine = HybridRetriever(load_corpus(Path(__file__).with_name("corpus.jsonl")))
    for question in ("fault E31", "motor running too hot"):
        print(question, "->", engine.search(question, rerank=overlap_reranker))

"""Teaching implementations of HNSW, Product Quantization and MaxSim."""
from __future__ import annotations

import heapq
import math
import random

Vector = list[float]


def l2(a: Vector, b: Vector) -> float:
    return sum((x - y) ** 2 for x, y in zip(a, b))


class HNSW:
    def __init__(self, m: int = 8, ef_construction: int = 64, seed: int = 7) -> None:
        self.m, self.efc = m, ef_construction
        self.rng = random.Random(seed)
        self.vectors: list[Vector] = []
        self.links: list[list[set[int]]] = []  # links[node][layer]
        self.entry: int | None = None

    def _search_layer(self, q: Vector, entry: int, ef: int, layer: int) -> list[tuple[float, int]]:
        d0 = l2(q, self.vectors[entry])
        visited, frontier, best = {entry}, [(d0, entry)], [(-d0, entry)]
        while frontier:
            dist, node = heapq.heappop(frontier)
            if dist > -best[0][0] and len(best) >= ef:
                break
            for nb in self.links[node][layer]:
                if nb in visited:
                    continue
                visited.add(nb)
                d = l2(q, self.vectors[nb])
                if len(best) < ef or d < -best[0][0]:
                    heapq.heappush(frontier, (d, nb))
                    heapq.heappush(best, (-d, nb))
                    if len(best) > ef:
                        heapq.heappop(best)
        return sorted((-d, n) for d, n in best)

    def add(self, vector: Vector) -> int:
        node = len(self.vectors)
        level = int(-math.log(1.0 - self.rng.random()) / math.log(self.m))
        self.vectors.append(vector)
        self.links.append([set() for _ in range(level + 1)])
        if self.entry is None:
            self.entry = node
            return node
        current, top = self.entry, len(self.links[self.entry]) - 1
        for layer in range(top, level, -1):
            current = self._search_layer(vector, current, 1, layer)[0][1]
        for layer in range(min(level, top), -1, -1):
            found = self._search_layer(vector, current, self.efc, layer)
            limit = self.m * 2 if layer == 0 else self.m
            for _, nb in found[: self.m]:
                self.links[node][layer].add(nb)
                self.links[nb][layer].add(node)
                if len(self.links[nb][layer]) > limit:
                    keep = sorted(self.links[nb][layer], key=lambda x: l2(self.vectors[nb], self.vectors[x]))[:limit]
                    for dropped in self.links[nb][layer] - set(keep):
                        self.links[dropped][layer].discard(nb)
                    self.links[nb][layer] = set(keep)
            current = found[0][1]
        if level > top:
            self.entry = node
        return node

    def search(self, q: Vector, k: int = 5, ef: int = 50) -> list[int]:
        if self.entry is None:
            return []
        current = self.entry
        for layer in range(len(self.links[current]) - 1, 0, -1):
            current = self._search_layer(q, current, 1, layer)[0][1]
        return [n for _, n in self._search_layer(q, current, max(ef, k), 0)[:k]]


def kmeans(points: list[Vector], k: int, iterations: int = 10, seed: int = 3) -> list[Vector]:
    centroids = random.Random(seed).sample(points, k)
    for _ in range(iterations):
        buckets: list[list[Vector]] = [[] for _ in range(k)]
        for p in points:
            buckets[min(range(k), key=lambda i: l2(p, centroids[i]))].append(p)
        centroids = [[sum(c) / len(b) for c in zip(*b)] if b else centroids[i]
                     for i, b in enumerate(buckets)]
    return centroids


class ProductQuantizer:
    def __init__(self, m: int, k: int = 16) -> None:
        self.m, self.k = m, k
        self.books: list[list[Vector]] = []

    def _split(self, v: Vector) -> list[Vector]:
        if len(v) % self.m:
            raise ValueError("dimension must be divisible by m")
        step = len(v) // self.m
        return [v[i:i + step] for i in range(0, len(v), step)]

    def fit(self, data: list[Vector]) -> None:
        columns = zip(*(self._split(v) for v in data))
        self.books = [kmeans(list(col), self.k) for col in columns]

    def encode(self, v: Vector) -> list[int]:
        return [min(range(self.k), key=lambda i: l2(sub, book[i])) for sub, book in zip(self._split(v), self.books)]

    def search(self, q: Vector, codes: list[list[int]], k: int = 5) -> list[int]:
        table = [[l2(sub, c) for c in book] for sub, book in zip(self._split(q), self.books)]
        return heapq.nsmallest(k, range(len(codes)), key=lambda i: sum(table[j][c] for j, c in enumerate(codes[i])))


def maxsim(query_tokens: list[Vector], doc_tokens: list[Vector]) -> float:
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    return sum(max(dot(q, d) for d in doc_tokens) for q in query_tokens)


if __name__ == "__main__":
    rng = random.Random(1)
    data = [[rng.random() for _ in range(16)] for _ in range(1500)]
    index = HNSW()
    for vec in data:
        index.add(vec)
    pq = ProductQuantizer(m=4)
    pq.fit(data)
    codes = [pq.encode(v) for v in data]
    queries = [[rng.random() for _ in range(16)] for _ in range(30)]
    recall = {"hnsw": 0.0, "pq": 0.0}
    for q in queries:
        truth = set(heapq.nsmallest(10, range(len(data)), key=lambda i: l2(q, data[i])))
        recall["hnsw"] += len(truth & set(index.search(q, 10))) / 10
        recall["pq"] += len(truth & set(pq.search(q, codes, 10))) / 10
    print({name: round(total / len(queries), 3) for name, total in recall.items()})

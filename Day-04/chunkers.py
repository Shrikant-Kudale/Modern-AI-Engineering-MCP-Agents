"""Recursive, semantic, late, parent-child, table and code chunkers."""
from __future__ import annotations

import ast
import hashlib
import math
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Callable, Sequence


@dataclass
class Chunk:
    text: str
    meta: dict = field(default_factory=dict)

    @property
    def id(self) -> str:
        return hashlib.sha256(self.text.encode()).hexdigest()[:12]


def recursive(text: str, size: int = 400, seps: Sequence[str] = ("\n## ", "\n\n", "\n", ". ", " ")) -> list[str]:
    if len(text) <= size:
        return [text.strip()] if text.strip() else []
    if not seps:
        return [text[i:i + size] for i in range(0, len(text), size)]
    sep, rest = seps[0], seps[1:]
    out, buf = [], ""
    for i, piece in enumerate(text.split(sep)):
        piece = piece if i == 0 else sep + piece
        if len(buf) + len(piece) <= size:
            buf += piece
            continue
        out.extend(recursive(buf, size, rest))
        buf = piece
    out.extend(recursive(buf, size, rest))
    return out


def bow(sentence: str) -> Counter:
    return Counter(re.findall(r"[a-z0-9]+", sentence.lower()))


def cosine(a: Counter, b: Counter) -> float:
    dot = sum(a[k] * b[k] for k in a.keys() & b.keys())
    norm = math.sqrt(sum(v * v for v in a.values())) * math.sqrt(sum(v * v for v in b.values()))
    return dot / norm if norm else 0.0


def semantic(text: str, embed: Callable[[str], Counter] = bow, threshold: float = 0.1) -> list[str]:
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]
    if not sentences:
        return []
    groups = [[sentences[0]]]
    for prev, cur in zip(sentences, sentences[1:]):
        if cosine(embed(prev), embed(cur)) < threshold:
            groups.append([])
        groups[-1].append(cur)
    return [" ".join(g) for g in groups]


def late_chunk(token_vectors: list[list[float]], spans: list[tuple[int, int]]) -> list[list[float]]:
    """Mean-pool contextual token vectors over each [start, end) span."""
    pooled = []
    for start, end in spans:
        window = token_vectors[start:end]
        if not window:
            raise ValueError(f"empty span {(start, end)}")
        pooled.append([sum(col) / len(window) for col in zip(*window)])
    return pooled


def parent_child(text: str, parent_size: int = 900, child_size: int = 220) -> tuple[dict[str, Chunk], list[Chunk]]:
    parents: dict[str, Chunk] = {}
    children: list[Chunk] = []
    for block in recursive(text, parent_size):
        parent = Chunk(block)
        parents[parent.id] = parent
        children += [Chunk(c, {"parent_id": parent.id}) for c in recursive(block, child_size)]
    return parents, children


def table_chunks(markdown_table: str, rows_per_chunk: int = 20) -> list[str]:
    lines = [ln for ln in markdown_table.strip().splitlines() if ln.strip()]
    header, body = lines[:2], lines[2:]
    return ["\n".join(header + body[i:i + rows_per_chunk]) for i in range(0, len(body), rows_per_chunk)]


def code_chunks(source: str, path: str) -> list[Chunk]:
    tree = ast.parse(source)
    wanted = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
    return [Chunk(ast.get_source_segment(source, node) or "", {"path": path, "symbol": node.name})
            for node in tree.body if isinstance(node, wanted)]


if __name__ == "__main__":
    from pathlib import Path
    doc = (Path(__file__).parent / "sample_manual.md").read_text(encoding="utf-8")
    print(len(recursive(doc, 200)), "recursive chunks")
    print(len(semantic(doc)), "semantic chunks")
    parents, children = parent_child(doc, 300, 120)
    print(len(parents), "parents /", len(children), "children")

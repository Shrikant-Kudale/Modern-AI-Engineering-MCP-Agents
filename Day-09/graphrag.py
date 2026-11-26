"""Triple extraction, community detection, local and global graph search."""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

RELATIONS = ("supplies", "depends on", "is part of", "is owned by")


@dataclass(frozen=True)
class Triple:
    subject: str
    relation: str
    object: str
    source: str


def extract(doc_id: str, text: str, aliases: dict[str, str]) -> list[Triple]:
    pattern = re.compile(rf"^(.+?)\s+({'|'.join(RELATIONS)})\s+(.+?)$", re.I)
    canon = lambda name: aliases.get(name.strip().lower(), name.strip())
    triples = []
    for sentence in re.split(r"\.\s*", text):
        match = pattern.match(sentence.strip())
        if match:
            s, r, o = match.groups()
            triples.append(Triple(canon(s), r.lower(), canon(o), doc_id))
    return triples


class Graph:
    def __init__(self, triples: list[Triple]) -> None:
        self.triples = triples
        self.adj: dict[str, set[str]] = defaultdict(set)
        for t in triples:
            self.adj[t.subject].add(t.object)
            self.adj[t.object].add(t.subject)

    def local(self, query: str, hops: int = 2, fanout: int = 20) -> list[Triple]:
        frontier = {n for n in self.adj if n.lower() in query.lower()}
        seen = set(frontier)
        for _ in range(hops):
            frontier = {nb for n in frontier for nb in sorted(self.adj[n])[:fanout]} - seen
            seen |= frontier
        return [t for t in self.triples if t.subject in seen and t.object in seen]

    def communities(self, rounds: int = 10) -> list[set[str]]:
        label = {n: n for n in self.adj}
        for _ in range(rounds):
            changed = False
            for node in sorted(self.adj):
                votes = Counter(label[nb] for nb in self.adj[node])
                votes[label[node]] += 1
                best = min(votes, key=lambda k: (-votes[k], k))
                changed |= best != label[node]
                label[node] = best
            if not changed:
                break
        groups: dict[str, set[str]] = defaultdict(set)
        for node, lab in label.items():
            groups[lab].add(node)
        return list(groups.values())

    def summarize(self, members: set[str]) -> str:
        facts = [f"{t.subject} {t.relation} {t.object} [{t.source}]"
                 for t in self.triples if t.subject in members and t.object in members]
        return "; ".join(facts)

    def global_search(self, query: str, top: int = 2) -> list[str]:
        q = set(re.findall(r"[a-z]+", query.lower()))
        summaries = [s for s in (self.summarize(c) for c in self.communities()) if s]
        return sorted(summaries, key=lambda s: len(q & set(re.findall(r"[a-z]+", s.lower()))), reverse=True)[:top]


if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("documents.json").read_text(encoding="utf-8"))
    triples = [t for d in data["documents"] for t in extract(d["id"], d["text"], data["aliases"])]
    graph = Graph(triples)
    for fact in graph.local("What is exposed if Acme Metals is delayed?", hops=3):
        print(fact)
    print(graph.global_search("which supplier dependencies exist"))

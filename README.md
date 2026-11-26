# Modern AI Engineering, MCP & Agents

A 30-day curriculum, from compound AI systems to a Forward Deployed Engineering capstone.

> **Status:** AI-generated first draft (27 November 2026). The code has **not been executed or tested**. September 2026 dates are curriculum slots, not a record of when the work was done. Case studies are illustrative composites, not real customers.

## The stack

```mermaid
flowchart LR
  U[User or system] --> G[Guardrails] --> R[Router and cache] --> A[Agent workflow]
  A --> RAG[Hybrid, graph and multimodal RAG]
  A --> MCP[MCP gateway and tool servers]
  A --> A2A[A2A specialist agents]
  A --> H[Human approval]
  A --> O[Tracing, evals and FinOps]
```

| Layer | Question it answers | Days |
|---|---|---|
| Foundations | How is the system decomposed and budgeted? | 1-3 |
| RAG | What evidence reaches the model? | 4-10 |
| MCP | How do agents reach tools and data? | 11-14 |
| Agentic workflows | How is multi-step work controlled? | 15-19 |
| A2A | How do independent agents cooperate? | 20 |
| LLMOps | Is it fast, safe, affordable and correct? | 21-26 |
| FDE | Does it solve a customer's problem in production? | 27-30 |

## Setup
Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Run each day's commands from inside its folder, as listed in its README. Days 12-14, 28 and 30 import modules from earlier days. Docker is needed for the Day 18 sandbox, and a GPU host for Day 22 serving.

## Scope
Protocol code (Days 11-14 and 20) is a compact educational subset of MCP 2026-07-28 and A2A v1.0. Check it against the official specifications and use official SDKs for production. Several model calls are replaced by deterministic stand-ins so no API key is needed. Prices and thresholds are examples.

## Committing your progress
`python commit_pipeline.py` initialises Git on `main` and commits the next day, a chosen day, or all pending days, using the real time of each commit.

## Folder index and 30-day roadmap
| Folder | Curriculum date | Topic |
|---|---|---|
| [Day-01](Day-01/README.md) | 2026-09-01 | The 2026 Modern AI Engineering Stack & Compound AI Systems |
| [Day-02](Day-02/README.md) | 2026-09-02 | Structured Outputs, Constrained Decoding & Function Calling |
| [Day-03](Day-03/README.md) | 2026-09-03 | Context Engineering, Prompt Caching & Token Economics |
| [Day-04](Day-04/README.md) | 2026-09-04 | Document Ingestion & Layout-Aware Semantic Chunking |
| [Day-05](Day-05/README.md) | 2026-09-05 | Embeddings, Vector Databases & HNSW/PQ Internals |
| [Day-06](Day-06/README.md) | 2026-09-06 | Hybrid Search (BM25 + Dense) & Reciprocal Rank Fusion |
| [Day-07](Day-07/README.md) | 2026-09-07 | Query Transformation: HyDE, Step-Back, Multi-Query, Decomposition |
| [Day-08](Day-08/README.md) | 2026-09-08 | Corrective RAG, Self-RAG & Citation Grounding |
| [Day-09](Day-09/README.md) | 2026-09-09 | GraphRAG: Knowledge Graphs & Community Summarization |
| [Day-10](Day-10/README.md) | 2026-09-10 | Multimodal RAG: Vision-Language Retrieval |
| [Day-11](Day-11/README.md) | 2026-09-11 | MCP 2026-07-28: Stateless Core & Primitives |
| [Day-12](Day-12/README.md) | 2026-09-12 | Production Python MCP Server: Tools, Resources & Cache Hints |
| [Day-13](Day-13/README.md) | 2026-09-13 | MCP Multi Round-Trip Requests, Elicitation & Tasks |
| [Day-14](Day-14/README.md) | 2026-09-14 | Enterprise MCP Gateway, OAuth 2.1 & Governance |
| [Day-15](Day-15/README.md) | 2026-09-15 | Agentic Patterns: ReAct, Plan-and-Execute & Reflection |
| [Day-16](Day-16/README.md) | 2026-09-16 | Stateful Orchestration with LangGraph-Style State Machines |
| [Day-17](Day-17/README.md) | 2026-09-17 | Agent Memory Systems |
| [Day-18](Day-18/README.md) | 2026-09-18 | Human-in-the-Loop Approvals & Sandboxed Execution |
| [Day-19](Day-19/README.md) | 2026-09-19 | Multi-Agent Orchestration: Supervisor, Swarm, Hierarchical, Debate |
| [Day-20](Day-20/README.md) | 2026-09-20 | Agent2Agent (A2A v1.0) Interoperability |
| [Day-21](Day-21/README.md) | 2026-09-21 | Model Routing, Speculative Decoding & Semantic Caching |
| [Day-22](Day-22/README.md) | 2026-09-22 | Inference Optimization: Quantization, vLLM, KV Cache, Edge SLMs |
| [Day-23](Day-23/README.md) | 2026-09-23 | Fine-Tuning & Alignment: LoRA, QLoRA, DPO, Distillation |
| [Day-24](Day-24/README.md) | 2026-09-24 | AI Guardrails: Injection Defense, PII Redaction & Output Safety |
| [Day-25](Day-25/README.md) | 2026-09-25 | RAG & Agent Evaluation |
| [Day-26](Day-26/README.md) | 2026-09-26 | LLMOps Observability: OpenTelemetry & W3C Trace Context |
| [Day-27](Day-27/README.md) | 2026-09-27 | FDE: Discovery, Scoping & Rapid Prototyping |
| [Day-28](Day-28/README.md) | 2026-09-28 | FDE: Legacy ERP/CRM Integration & Shadow Mode |
| [Day-29](Day-29/README.md) | 2026-09-29 | FDE: Production Hardening, FinOps & Handover |
| [Day-30](Day-30/README.md) | 2026-09-30 | Capstone: Enterprise FDE Support & Operations Copilot |
# Modern-AI-Engineering-MCP-Agents

"""Memory and concurrency planning for LLM serving."""
from __future__ import annotations

import math
from dataclasses import dataclass

GIB = 1024 ** 3


@dataclass(frozen=True)
class Model:
    params_billion: float
    layers: int
    kv_heads: int
    head_dim: int


def weight_gib(model: Model, bits: float, overhead: float = 1.05) -> float:
    return model.params_billion * 1e9 * bits / 8 * overhead / GIB


def kv_bytes_per_token(model: Model, bytes_per_value: int = 2) -> int:
    return 2 * model.layers * model.kv_heads * model.head_dim * bytes_per_value


def max_sequences(model: Model, gpu_gib: float, bits: float, context: int, reserve: float = 0.1) -> int:
    free = gpu_gib * (1 - reserve) - weight_gib(model, bits)
    return max(0, int(free * GIB // (kv_bytes_per_token(model) * context)))


def paged_waste(lengths: list[int], block: int = 16, preallocated: int = 8192) -> dict:
    used = sum(lengths)
    paged = sum(math.ceil(n / block) * block for n in lengths)
    return {"paged_waste": paged - used, "contiguous_waste": len(lengths) * preallocated - used}


if __name__ == "__main__":
    example = Model(params_billion=8, layers=32, kv_heads=8, head_dim=128)
    for name, bits in (("fp16", 16), ("fp8", 8), ("4-bit", 4)):
        print(name, round(weight_gib(example, bits), 1), "GiB;", max_sequences(example, 24, bits, 8192), "sequences")
    print(paged_waste([300, 1200, 75]))

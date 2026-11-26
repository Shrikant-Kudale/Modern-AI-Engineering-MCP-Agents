"""Run untrusted Python in a restricted, disposable container."""
from __future__ import annotations

import secrets
import shutil
import subprocess
from dataclasses import dataclass


@dataclass(frozen=True)
class Result:
    exit_code: int
    stdout: str
    stderr: str


def command(name: str, image: str = "python:3.12-slim") -> list[str]:
    return ["docker", "run", "--rm", "-i", "--name", name, "--network", "none", "--read-only",
            "--tmpfs", "/tmp:rw,size=16m", "--memory", "256m", "--memory-swap", "256m", "--cpus", "0.5",
            "--pids-limit", "64", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
            "--user", "65534:65534", image, "python", "-I", "-"]


def run_untrusted(code: str, timeout_s: int = 10, max_output: int = 10_000) -> Result:
    """Output is truncated after capture; stream with a byte cap for hostile workloads."""
    if not shutil.which("docker"):
        raise RuntimeError("Docker is required; refusing to run code without isolation")
    name = "sbx-" + secrets.token_hex(6)
    try:
        done = subprocess.run(command(name), input=code, capture_output=True, text=True, timeout=timeout_s)
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "kill", name], capture_output=True)
        return Result(124, "", "timed out")
    return Result(done.returncode, done.stdout[:max_output], done.stderr[:max_output])


if __name__ == "__main__":
    print(run_untrusted("print(sum(range(10)))"))

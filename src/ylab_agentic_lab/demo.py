"""Command-line demo for the public YLab Agentic Lab prototype."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from .runtime import AgentLabRuntime, load_plan


def main() -> None:
    plan_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("examples/agent_plan.json")
    runtime = AgentLabRuntime()
    summary = runtime.run_plan(load_plan(plan_path))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()


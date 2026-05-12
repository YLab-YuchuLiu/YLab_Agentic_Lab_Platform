"""Agent-facing runtime for executing command-block plans."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .actions import collect_actions
from .mock_instruments import default_instruments
from .models import CommandBlock, CommandResult, Measurement
from .recorder import DataRecorder


class AgentLabRuntime:
    """Execute JSON plans against registered instruments."""

    def __init__(self, instruments: dict[str, Any] | None = None) -> None:
        self.instruments = instruments or default_instruments()

    def describe_actions(self) -> dict[str, Any]:
        """Return actions available to a planner or AI agent."""

        return {
            name: {action: meta.to_dict() for action, meta in collect_actions(obj).items()}
            for name, obj in self.instruments.items()
        }

    def run_plan(self, plan: dict[str, Any], *, output_dir: str | Path = "demo_runs") -> dict[str, Any]:
        experiment_name = plan.get("experiment_name", "unnamed_experiment")
        submitter_id = plan.get("submitter_id", "unknown_submitter")
        recorder = DataRecorder(output_dir, experiment_name)
        results: list[CommandResult] = []

        for raw_block in plan.get("blocks", []):
            block = CommandBlock.from_dict(raw_block)
            recorder.record_started(block, submitter_id)
            result = self._execute_block(block)
            recorder.record_measurements(result.measurements)
            recorder.record_completed(result)
            results.append(result)

        recorder.write_summary(results)
        return {
            "experiment_name": experiment_name,
            "submitter_id": submitter_id,
            "output_dir": str(recorder.run_dir),
            "available_actions": self.describe_actions(),
            "results": [result.to_dict() for result in results],
        }

    def _execute_block(self, block: CommandBlock) -> CommandResult:
        instrument = self.instruments.get(block.instrument)
        if instrument is None:
            return CommandResult(
                request_id=block.request_id,
                instrument=block.instrument,
                action=block.action,
                status="failed",
                error=f"unknown instrument: {block.instrument}",
            )

        method = getattr(instrument, block.action, None)
        if method is None:
            return CommandResult(
                request_id=block.request_id,
                instrument=block.instrument,
                action=block.action,
                status="failed",
                error=f"unknown action: {block.action}",
            )

        try:
            output = method(**block.params, request_id=block.request_id)
            if isinstance(output, list) and all(isinstance(item, Measurement) for item in output):
                return CommandResult(
                    request_id=block.request_id,
                    instrument=block.instrument,
                    action=block.action,
                    status="completed",
                    measurements=output,
                )
            return CommandResult(
                request_id=block.request_id,
                instrument=block.instrument,
                action=block.action,
                status="completed",
                output=output if isinstance(output, dict) else {"value": output},
            )
        except Exception as exc:  # pragma: no cover - returned as structured failure
            return CommandResult(
                request_id=block.request_id,
                instrument=block.instrument,
                action=block.action,
                status="failed",
                error=str(exc),
            )


def load_plan(path: str | Path) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


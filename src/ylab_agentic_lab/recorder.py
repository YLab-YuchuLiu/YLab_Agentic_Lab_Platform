"""Append-only data and provenance recorder."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import CommandBlock, CommandResult, Measurement


class DataRecorder:
    """Record command lifecycle events and measurements."""

    def __init__(self, base_dir: str | Path, experiment_name: str) -> None:
        self.run_dir = Path(base_dir) / experiment_name
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.events_path = self.run_dir / "events.jsonl"
        self.measurements_path = self.run_dir / "measurements.jsonl"
        self.summary_path = self.run_dir / "summary.json"

    def record_started(self, block: CommandBlock, submitter_id: str) -> None:
        self._append_jsonl(
            self.events_path,
            {
                "event": "block_started",
                "submitter_id": submitter_id,
                "block": block.to_dict(),
            },
        )

    def record_completed(self, result: CommandResult) -> None:
        self._append_jsonl(
            self.events_path,
            {
                "event": "block_completed",
                "result": {
                    "request_id": result.request_id,
                    "instrument": result.instrument,
                    "action": result.action,
                    "status": result.status,
                    "error": result.error,
                    "output": result.output,
                },
            },
        )

    def record_measurements(self, measurements: list[Measurement]) -> None:
        for measurement in measurements:
            self._append_jsonl(self.measurements_path, measurement.to_dict())

    def write_summary(self, results: list[CommandResult]) -> None:
        summary = {
            "run_dir": str(self.run_dir),
            "n_blocks": len(results),
            "n_measurements": sum(len(r.measurements) for r in results),
            "results": [r.to_dict() for r in results],
        }
        self.summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    @staticmethod
    def _append_jsonl(path: Path, payload: dict[str, Any]) -> None:
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, ensure_ascii=False) + "\n")


# YLab Agentic Lab Demo

YLab Agentic Lab Demo is a minimal, hardware-free prototype for agent-ready
laboratory automation in complex soft-materials research.

The goal is to demonstrate the execution layer of an agentic laboratory without
exposing hardware-specific drivers, local instrument settings, experimental
records, or non-public research data. The repository uses mock instruments and
synthetic outputs only.

It demonstrates five core ideas:

- a unified `CommandBlock` protocol for experimental actions;
- self-describing instrument actions through an `@action` decorator;
- a runtime that can execute JSON plans from a GUI, script, or AI agent;
- automatic data and provenance recording for each command;
- mock planning, formulation, film-preparation, routing, electrochemical,
  mechanical, and thermal modules that make the demo runnable without hardware.

## Why This Exists

Complex polymer and soft-materials experiments are difficult to automate because
material performance depends on formulation, processing history, instrument
state, test conditions, and failure events. A useful AI-assisted lab therefore
needs more than a property-prediction model. It needs an execution layer that can
translate model-generated hypotheses into traceable experimental actions.

YLab Agentic Lab provides a small, runnable reference implementation of that
execution layer.

## Quick Start

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
ylab-demo examples/agent_plan.json
ylab-demo examples/formulation_screen.json
ylab-demo examples/multiobjective_plan.json
```

On macOS/Linux:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
ylab-demo examples/agent_plan.json
ylab-demo examples/formulation_screen.json
ylab-demo examples/multiobjective_plan.json
```

Each demo writes traceable run data to `demo_runs/`.

## Agent-Facing Workflow

An AI agent or script submits a JSON plan:

```json
{
  "experiment_name": "demo_polymer_electrolyte_screen",
  "blocks": [
    {
      "instrument": "switcher",
      "action": "set_channel",
      "params": { "channel": 1 },
      "data_context": { "sample_label": "SPE-001" }
    },
    {
      "instrument": "eis",
      "action": "measure_eis",
      "params": { "f_start_hz": 100000, "f_stop_hz": 1, "points": 8 },
      "data_context": { "sample_label": "SPE-001", "temperature_c": 25 }
    }
  ]
}
```

The runtime executes each command, records measurements and metadata, and returns
a machine-readable summary.

## Repository Layout

```text
src/ylab_agentic_lab/
  actions.py          # @action metadata and action discovery
  models.py           # CommandBlock, DataContext, Measurement, CommandResult
  mock_instruments.py # mock switcher, temperature controller, EIS analyzer
  recorder.py         # append-only data/provenance recorder
  runtime.py          # agent-plan execution runtime
  demo.py             # command-line demo entry point
docs/
  architecture.md
  modules.md
examples/
  agent_plan.json
  formulation_screen.json
  multiobjective_plan.json
tests/
  test_runtime.py
```

## Demo Modules

The demo includes several synthetic modules:

- `optimizer`: suggests a candidate formulation for an objective;
- `liquid_handler`: checks and dispenses synthetic component volumes;
- `film_maker`: simulates casting and drying a film;
- `temperature`: controls a synthetic temperature setpoint;
- `switcher`: selects a sample channel;
- `eis`: returns synthetic impedance spectra;
- `mechanical`: returns synthetic stress-strain measurements;
- `thermal`: returns synthetic transition metrics.

See `docs/modules.md` for details.

## Scope

This public demo intentionally excludes:

- real instrument addresses or device identifiers;
- hardware drivers and lab-specific configuration files;
- experimental data, sample metadata, or non-public results;
- local paths, credentials, and network settings.

The full research system can extend the same design with distributed instrument
services, hardware drivers, streaming data, GUI clients, safety limits,
cancellation, error recovery, and multi-objective optimization. Those pieces are
not required for this public demo.

## Public-Release Hygiene

Before publishing a fork of this repository, run:

```bash
python -m pytest
ylab-demo examples/agent_plan.json
```

Also run your preferred repository hygiene scanner before making the repository public.

## Citation

If this repository is useful, cite it through the metadata in `CITATION.cff`.
After creating the GitHub repository, connect it to Zenodo and add the DOI to
`CITATION.cff`.

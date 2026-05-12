# Demo Modules

This demo uses synthetic modules that mimic the interfaces of a modular
agentic-lab system. They do not connect to real hardware.

## Planning Module

`optimizer.suggest_candidate`

- returns a synthetic candidate formulation;
- illustrates how a planner can submit a recommendation before execution;
- includes a short rationale field for traceability.

## Formulation Module

`liquid_handler.dispense_formulation`

- accepts a component-fraction dictionary;
- checks that fractions sum to approximately one;
- returns synthetic dispensed volumes.

## Film Preparation Module

`film_maker.cast_film`

- represents casting and drying;
- returns a synthetic final thickness;
- records preparation context through `DataContext`.

## Environment and Routing Modules

`temperature.set_temperature`

- represents temperature control.

`switcher.set_channel`

- represents sample routing or channel selection.

## Characterization Modules

`eis.measure_eis`

- returns synthetic real and imaginary impedance values;
- demonstrates long-running measurement metadata.

`mechanical.tensile_test`

- returns synthetic stress-strain points;
- demonstrates mechanical-property acquisition.

`thermal.dsc_scan`

- returns synthetic thermal transition metrics;
- demonstrates non-electrochemical characterization.

## Data and Provenance

All plans write:

- `events.jsonl` for command start/completion records;
- `measurements.jsonl` for measurement-like records;
- `summary.json` for a machine-readable run summary.

The same runtime can execute plans from a script, GUI, notebook, or AI agent as
long as they produce the same JSON command-block format.

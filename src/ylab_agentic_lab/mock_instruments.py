"""Mock instruments used by the public demo."""

from __future__ import annotations

import math
from typing import Any

from .actions import action
from .models import Measurement


class MockTemperatureController:
    def __init__(self) -> None:
        self.temperature_c = 25.0

    @action(param_schema={"temperature_c": "float"})
    def set_temperature(self, *, temperature_c: float, request_id: str = "") -> dict[str, Any]:
        self.temperature_c = float(temperature_c)
        return {"temperature_c": self.temperature_c, "request_id": request_id}


class MockSampleSwitcher:
    def __init__(self) -> None:
        self.channel = 0

    @action(param_schema={"channel": "int"})
    def set_channel(self, *, channel: int, request_id: str = "") -> dict[str, Any]:
        if channel < 0:
            raise ValueError("channel must be non-negative")
        self.channel = int(channel)
        return {"channel": self.channel, "request_id": request_id}


class MockLiquidHandler:
    """Formulation module for small-volume composition design."""

    @action(
        param_schema={
            "sample_label": "str",
            "components": "dict[str, float]",
            "total_volume_ul": "float",
        }
    )
    def dispense_formulation(
        self,
        *,
        sample_label: str,
        components: dict[str, float],
        total_volume_ul: float,
        request_id: str = "",
    ) -> dict[str, Any]:
        if total_volume_ul <= 0:
            raise ValueError("total_volume_ul must be positive")
        total_fraction = sum(float(v) for v in components.values())
        if not 0.99 <= total_fraction <= 1.01:
            raise ValueError("component fractions should sum to approximately 1")
        dispensed = {
            name: round(float(fraction) * total_volume_ul, 3)
            for name, fraction in components.items()
        }
        return {
            "sample_label": sample_label,
            "dispensed_ul": dispensed,
            "total_volume_ul": total_volume_ul,
            "request_id": request_id,
        }


class MockFilmMaker:
    """Film preparation module for casting, drying, and thickness control."""

    @action(param_schema={"target_thickness_um": "float", "drying_temperature_c": "float"})
    def cast_film(
        self,
        *,
        target_thickness_um: float,
        drying_temperature_c: float = 60.0,
        drying_time_min: float = 30.0,
        request_id: str = "",
    ) -> dict[str, Any]:
        if target_thickness_um <= 0:
            raise ValueError("target_thickness_um must be positive")
        final_thickness = target_thickness_um * (1.0 + 0.015 * math.sin(target_thickness_um))
        return {
            "target_thickness_um": target_thickness_um,
            "final_thickness_um": round(final_thickness, 2),
            "drying_temperature_c": drying_temperature_c,
            "drying_time_min": drying_time_min,
            "request_id": request_id,
        }


class MockEISAnalyzer:
    """Simple impedance analyzer simulator.

    The generated values are synthetic and only support software demonstration.
    They must not be interpreted as experimental data.
    """

    @action(
        long_running=True,
        cancellable=True,
        chart_type="eis",
        param_schema={"f_start_hz": "float", "f_stop_hz": "float", "points": "int"},
    )
    def measure_eis(
        self,
        *,
        f_start_hz: float,
        f_stop_hz: float,
        points: int = 8,
        amplitude_mv: float = 10.0,
        request_id: str = "",
    ) -> list[Measurement]:
        if points < 2:
            raise ValueError("points must be at least 2")
        if f_start_hz <= f_stop_hz:
            raise ValueError("f_start_hz must be greater than f_stop_hz")

        measurements: list[Measurement] = []
        log_start = math.log10(f_start_hz)
        log_stop = math.log10(f_stop_hz)
        for i in range(points):
            frac = i / (points - 1)
            freq = 10 ** (log_start + frac * (log_stop - log_start))
            resistance = 1200.0 + 60.0 * math.sin(i)
            capacitance = 1e-7
            z_imag = -1.0 / (2.0 * math.pi * freq * capacitance)
            measurements.append(
                Measurement(
                    instrument="eis",
                    quantity="impedance_real",
                    value=resistance,
                    unit="ohm",
                    request_id=request_id,
                    metadata={"frequency_hz": freq, "amplitude_mv": amplitude_mv},
                )
            )
            measurements.append(
                Measurement(
                    instrument="eis",
                    quantity="impedance_imag",
                    value=z_imag,
                    unit="ohm",
                    request_id=request_id,
                    metadata={"frequency_hz": freq, "amplitude_mv": amplitude_mv},
                )
            )
        return measurements


class MockMechanicalTester:
    """Mechanical test module returning synthetic stress-strain points."""

    @action(long_running=True, chart_type="stress_strain", param_schema={"strain_max": "float"})
    def tensile_test(
        self,
        *,
        strain_max: float = 0.2,
        points: int = 8,
        request_id: str = "",
    ) -> list[Measurement]:
        if points < 2:
            raise ValueError("points must be at least 2")
        measurements: list[Measurement] = []
        modulus_mpa = 18.0
        for i in range(points):
            strain = strain_max * i / (points - 1)
            stress = modulus_mpa * strain * (1.0 - 0.15 * strain)
            measurements.append(
                Measurement(
                    instrument="mechanical",
                    quantity="stress",
                    value=stress,
                    unit="MPa",
                    request_id=request_id,
                    metadata={"strain": strain},
                )
            )
        return measurements


class MockThermalAnalyzer:
    """Thermal analysis module returning synthetic transition metrics."""

    @action(long_running=True, chart_type="thermal", param_schema={"ramp_rate_c_min": "float"})
    def dsc_scan(
        self,
        *,
        start_c: float = -50.0,
        stop_c: float = 150.0,
        ramp_rate_c_min: float = 10.0,
        request_id: str = "",
    ) -> dict[str, Any]:
        if stop_c <= start_c:
            raise ValueError("stop_c must be greater than start_c")
        return {
            "start_c": start_c,
            "stop_c": stop_c,
            "ramp_rate_c_min": ramp_rate_c_min,
            "glass_transition_c": round(-32.0 + 0.2 * ramp_rate_c_min, 2),
            "melting_peak_c": round(58.0 + 0.03 * (stop_c - start_c), 2),
            "request_id": request_id,
        }


class MockOptimizer:
    """Planner module that returns the next synthetic candidate formulation."""

    @action(param_schema={"objective": "str", "iteration": "int"})
    def suggest_candidate(
        self,
        *,
        objective: str,
        iteration: int = 1,
        request_id: str = "",
    ) -> dict[str, Any]:
        if iteration < 1:
            raise ValueError("iteration must be positive")
        peo = min(0.75, 0.45 + 0.03 * iteration)
        anion = min(0.35, 0.18 + 0.01 * iteration)
        return {
            "objective": objective,
            "candidate": {
                "peo_fraction": round(peo, 3),
                "fixed_anion_fraction": round(anion, 3),
                "fluorinated_fraction": round(max(0.0, 1.0 - peo - anion), 3),
            },
            "rationale": "synthetic demo recommendation based on exploration/exploitation balance",
            "request_id": request_id,
        }


def default_instruments() -> dict[str, Any]:
    return {
        "liquid_handler": MockLiquidHandler(),
        "film_maker": MockFilmMaker(),
        "temperature": MockTemperatureController(),
        "switcher": MockSampleSwitcher(),
        "eis": MockEISAnalyzer(),
        "mechanical": MockMechanicalTester(),
        "thermal": MockThermalAnalyzer(),
        "optimizer": MockOptimizer(),
    }

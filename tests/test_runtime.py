from pathlib import Path

from ylab_agentic_lab.runtime import AgentLabRuntime, load_plan


def test_demo_plan_runs(tmp_path: Path) -> None:
    plan = load_plan(Path(__file__).parents[1] / "examples" / "agent_plan.json")
    summary = AgentLabRuntime().run_plan(plan, output_dir=tmp_path)

    assert summary["experiment_name"] == "demo_polymer_electrolyte_screen"
    assert len(summary["results"]) == 3
    assert summary["results"][-1]["status"] == "completed"
    assert summary["results"][-1]["measurements"]


def test_actions_are_discoverable() -> None:
    actions = AgentLabRuntime().describe_actions()

    assert "eis" in actions
    assert "measure_eis" in actions["eis"]
    assert actions["eis"]["measure_eis"]["chart_type"] == "eis"
    assert "liquid_handler" in actions
    assert "dispense_formulation" in actions["liquid_handler"]
    assert "mechanical" in actions
    assert "tensile_test" in actions["mechanical"]


def test_additional_example_plans_run(tmp_path: Path) -> None:
    examples = Path(__file__).parents[1] / "examples"
    runtime = AgentLabRuntime()

    formulation = runtime.run_plan(load_plan(examples / "formulation_screen.json"), output_dir=tmp_path)
    multiobjective = runtime.run_plan(load_plan(examples / "multiobjective_plan.json"), output_dir=tmp_path)

    assert len(formulation["results"]) == 5
    assert formulation["results"][0]["action"] == "suggest_candidate"
    assert formulation["results"][-1]["measurements"]
    assert len(multiobjective["results"]) == 4
    assert multiobjective["results"][2]["action"] == "tensile_test"
    assert multiobjective["results"][3]["output"]["glass_transition_c"]

"""Reproduce selected characterizer behaviors without PDK/EDA initialization.

All timings below are synthetic sentinels, not SRAM simulation results.
The original upstream method bodies are loaded from the pinned source AST.
"""

import ast
import json
from pathlib import Path
from types import SimpleNamespace

from probe_source import EXPECTED_COMMIT, OUT, SOURCE
import subprocess


def method(relative, class_name, name, namespace):
    path = SOURCE / relative
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == class_name)
    node = next(node for node in reversed(cls.body)
                if isinstance(node, ast.FunctionDef) and node.name == name)
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), "exec"), namespace)
    return namespace[name], {"path": relative, "line": node.lineno, "end_line": node.end_lineno}


def main():
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=SOURCE, text=True).strip()
    assert commit == EXPECTED_COMMIT
    calls = []

    class SetupHoldSpy:
        def __init__(self, corner):
            self.corner = corner
            calls.append(corner)

        def analyze(self, related_slews, constrained_slews):
            return {"synthetic_measured_corner": self.corner}

    setup_method, setup_source = method("compiler/characterizer/lib.py", "lib", "compute_setup_hold",
                                        {"setup_hold": SetupHoldSpy})
    obj = SimpleNamespace(corner=("TT", 1.8, 25), use_model=False, slews=[0.1])
    setup_method(obj)
    obj.corner = ("SS", 1.62, 125)
    setup_method(obj)
    assert len(calls) == 1 and obj.times["synthetic_measured_corner"] == ("TT", 1.8, 25)

    alter_method, alter_source = method("compiler/characterizer/delay.py", "delay", "alter_lh_char_data", {})
    synthetic = {0: {"delay_lh": [101.0], "delay_hl": [202.0],
                     "slew_lh": [303.0], "slew_hl": [404.0]}}
    alter_method(SimpleNamespace(all_ports=[0]), synthetic)
    assert synthetic[0]["delay_lh"] == [202.0] and synthetic[0]["slew_lh"] == [404.0]

    opts = SimpleNamespace(temperatures=[-40, 25, 125], supply_voltages=[1.62, 1.8, 1.98],
                           process_corners=["TT", "SS", "FF"], use_specified_corners=None,
                           only_use_config_corners=False, nominal_corner_only=False)
    corners_method, corners_source = method(
        "compiler/characterizer/lib.py", "lib", "create_corners",
        {"OPTS": opts, "tech": SimpleNamespace(spice={"nom_temperature": 25, "nom_supply_voltage": 1.8}),
         "debug": SimpleNamespace(warning=lambda *args: None)})
    corner_obj = SimpleNamespace()
    corner_obj.add_corner = lambda *values: corner_obj.corners.append(values)
    corners_method(corner_obj)
    # Upstream iterates a set; keep the evidence stable across hash seeds.
    default_corners = sorted(corner_obj.corners)
    assert len(default_corners) == 7 and ("SS", 1.62, 125) not in default_corners
    opts.only_use_config_corners = True
    try:
        corners_method(corner_obj)
    except UnboundLocalError as error:
        config_only_error = str(error)
    else:
        raise AssertionError("The expected config-only corner issue was not reproduced")

    report = {
        "commit": commit,
        "scope": "Isolated original source methods with spies/synthetic sentinels; no circuit or Liberty validation.",
        "setup_hold_reused_across_corners": {
            "source": setup_source, "requested_corners": [["TT", 1.8, 25], ["SS", 1.62, 125]],
            "actual_spy_calls": calls, "last_table_source_corner": obj.times["synthetic_measured_corner"]},
        "rise_fall_overwrite": {"source": alter_source, "synthetic_output": synthetic},
        "default_corner_selection": {"source": corners_source, "requested_grid_size": 27,
                                     "selected_corners": default_corners},
        "only_use_config_corners_error": config_only_error,
        "notes": [
            "PVT values are synthetic inputs to control-flow probes, not process operating-range recommendations.",
            "The source checkout was not modified. Per-corner process isolation avoids reuse but does not fix macro-level constraints.",
        ],
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "characterizer_audit.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

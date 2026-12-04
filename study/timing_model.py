"""Illustrative timing budgets for OpenRAM's default 1RW RBL control.

The values are dimensionless teaching units, not simulation data. N/F are
overlaid alternative accesses to different cell/SA/WD locations. Controller
events are deliberately held fixed to isolate distribution/path differences.
"""

from pathlib import Path
import json


MODEL = {
    "scope": "Illustration only; not SPICE/PEX, silicon results, or guaranteed margins.",
    "unit": "u (dimensionless illustrative time)",
    "source_commit": "2f7b3866418ac1ce17ad959207a1489033d8c577",
    "assumptions": [
        "Default 1RW, 1 bank, RBL-based control, local_array_size=0.",
        "Steady continuous access; R starts high from the previous access, not power-up.",
        "N and F are alternative accesses, not two selected rows in one single-port cycle.",
        "N uses a lower-left candidate and SA/WD jN; F an upper-right candidate and SA/WD jF.",
        "Rows sharing the same physical SA share its local SAE; SAE is not independently assigned per cell.",
        "Controller/RBL events are fixed in this illustration; real address/PVT/mismatch dependence must be simulated.",
        "Delta BL is the correctly signed differential at the SA input, normalized by an assumed required differential.",
        "Write BL intervals denote guaranteed write-support conditions, not literal BL voltage waveforms.",
        "Critical write durations and SA budgets are assumed, not measured.",
        "Q/QB plots show the intended successful response; release/retention/re-read require actual simulation.",
    ],
    "clock": {"rise": [0, 200], "fall": [100, 300], "buffer_delay": 2,
              "B_access_start": 104, "deadline": 198},
    "controller": {
        "wl_high": [[0, 12], [112, 212]],
        "precharge_low": [[30, 68], [230, 268]],
        "rbl_high": [[43, 150], [243, 300]],
        "R_high": [[0, 63], [167, 263]],
        "sen_high_read": [[0, 7], [171, 207]],
        "wen_high_write": [[108, 172]],
        "write_gate_reset": 65,
    },
    "read_budget": {"sa_setup": 4, "uncertainty": 2},
    "paths": {
        "N": {"wl_high": [[0, 18], [118, 218]],
              "precharge_high": [[35, 73], [235, 273]],
              "sae_high": [[0, 11], [175, 211]],
              "wen_local_high": [[112, 176]],
              "read_diff_start": 124, "read_ready": 145, "dout_valid": 185,
              "write_support": [116, 177], "write_required": 40,
              "q_transition": [150, 158]},
        "F": {"wl_high": [[0, 30], [130, 230]],
              "precharge_high": [[38, 76], [238, 276]],
              "sae_high": [[0, 17], [181, 217]],
              "wen_local_high": [[118, 182]],
              "read_diff_start": 138, "read_ready": 161, "dout_valid": 193,
              "write_support": [126, 183], "write_required": 43,
              "q_transition": [165, 173]},
    },
}


def metrics(model=MODEL):
    result = {}
    for name, path in model["paths"].items():
        wl_on, wl_off = path["wl_high"][1]
        sa_on = path["sae_high"][1][0]
        write_start = max(wl_on, path["write_support"][0])
        write_end = min(wl_off, path["write_support"][1])
        result[name] = {
            "wl_rise_distribution": wl_on - model["controller"]["wl_high"][1][0],
            "sae_distribution": sa_on - model["controller"]["sen_high_read"][1][0],
            "read_available_gap": sa_on - path["read_ready"],
            "read_net_margin": sa_on - path["read_ready"] - sum(model["read_budget"].values()),
            "read_deadline_margin": model["clock"]["deadline"] - path["dout_valid"],
            "write_start": write_start, "write_end": write_end,
            "write_effective_width": write_end - write_start,
            "write_width_margin": write_end - write_start - path["write_required"],
            "write_support_end_to_wl_off": wl_off - path["write_support"][1],
            "wd_enable_fall_to_wl_off": wl_off - path["wen_local_high"][0][1],
        }
    paths = list(model["paths"].values())
    result["envelope"] = {
        "next_precharge_nonoverlap": min(p["precharge_high"][1][0] for p in paths)
                                     - max(p["wl_high"][1][1] for p in paths),
        "precharge_release_to_wl": min(p["wl_high"][1][0] for p in paths)
                                    - max(p["precharge_high"][0][1] for p in paths),
        "R_reset_recovery": model["clock"]["B_access_start"] - model["controller"]["write_gate_reset"],
    }
    return result


def validate():
    m = metrics()
    assert [m[p]["read_net_margin"] for p in ("N", "F")] == [24, 14]
    assert [m[p]["write_width_margin"] for p in ("N", "F")] == [19, 10]
    assert m["envelope"]["next_precharge_nonoverlap"] == 5
    assert m["envelope"]["R_reset_recovery"] == 39
    for p in MODEL["paths"].values():
        assert p["read_diff_start"] < p["read_ready"] < p["sae_high"][1][0] < p["dout_valid"]
        assert p["q_transition"][1] < p["write_support"][1] < p["wl_high"][1][1]
        assert p["precharge_high"][0][1] < p["wl_high"][1][0]
    # A slower data path can fail even with the same controller/RBL event.
    assert m["F"]["read_net_margin"] - 15 == -1
    assert m["F"]["write_width_margin"] - 11 == -1
    return m


if __name__ == "__main__":
    data = {"model": MODEL, "metrics": validate()}
    output = Path(__file__).resolve().parent / "results" / "timing_events.json"
    output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(data["metrics"], indent=2))

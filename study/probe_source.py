"""Execute selected OpenRAM source methods without starting its EDA flow.

Run: uv run --no-project python study/probe_source.py

This probe checks address organization, address-to-core-cell mapping, and the
behavioral Verilog writer. It does not initialize a PDK, compile a macro,
simulate a circuit, generate a layout, or run DRC/LVS/PEX.
"""

import ast
import csv
import hashlib
import json
import math
from pathlib import Path
import subprocess
from types import SimpleNamespace


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "OpenRAM"
OUT = Path(__file__).resolve().parent / "results"
EXPECTED_COMMIT = "2f7b3866418ac1ce17ad959207a1489033d8c577"


def load_class(relative_path, class_name, namespace):
    """Compile the unmodified class AST; omit its EDA-dependent imports."""
    path = SOURCE / relative_path
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    node = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == class_name)
    module = ast.Module(body=[node], type_ignores=[])
    exec(compile(module, str(path), "exec"), namespace)
    return namespace[class_name]


def source_index():
    files = [
        "compiler/sram.py", "compiler/sram_config.py", "compiler/sram_factory.py",
        "compiler/modules/sram_1bank.py", "compiler/modules/bank.py",
        "compiler/modules/port_address.py", "compiler/modules/port_data.py",
        "compiler/modules/column_mux_array.py", "compiler/modules/control_logic.py",
        "compiler/modules/control_logic_base.py", "compiler/modules/control_logic_delay.py",
        "compiler/modules/bitcell_array.py", "compiler/modules/capped_replica_bitcell_array.py",
        "compiler/modules/local_bitcell_array.py", "compiler/modules/global_bitcell_array.py",
        "compiler/base/verilog.py", "compiler/characterizer/delay.py",
        "technology/sky130/custom/sky130_bitcell_array.py",
        "technology/sky130/tech/tech.py",
        "technology/sky130/tech/tech_configs/tech_cypress_cell.py",
    ]
    entries = []
    for relative in files:
        path = SOURCE / relative
        # Git may check out CRLF on Windows. Hash canonical LF content so that
        # identical source revisions have identical indexes across platforms.
        data = path.read_bytes().replace(b"\r\n", b"\n")
        tree = ast.parse(data, filename=str(path))
        symbols = []
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                # Preserve duplicate method definitions to expose overwritten stubs.
                for method in node.body:
                    if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        symbols.append({"symbol": node.name + "." + method.name,
                                        "line": method.lineno, "end_line": method.end_lineno})
        entries.append({"path": relative, "sha256": hashlib.sha256(data).hexdigest(),
                        "symbols": symbols})
    return entries


def main():
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=SOURCE, text=True).strip()
    if commit != EXPECTED_COMMIT:
        raise RuntimeError("Source revision changed; review the study before regenerating results.")
    OUT.mkdir(parents=True, exist_ok=True)
    opts = SimpleNamespace(num_rw_ports=1, num_w_ports=0, num_r_ports=0)
    ns = {"__name__": "openram_source_probe", "math": math,
          "ceil": math.ceil, "log": math.log, "sqrt": math.sqrt,
          "debug": SimpleNamespace(info=lambda *args: None), "OPTS": opts,
          "spice": {"power": "vdd", "ground": "gnd"}}
    Config = load_class("compiler/sram_config.py", "sram_config", ns)
    Simulation = load_class("compiler/characterizer/simulation.py", "simulation", ns)
    Verilog = load_class("compiler/base/verilog.py", "verilog", ns)
    cases = []
    mappings = []
    for mux, spare_rows, spare_cols in [(1, 0, 0), (2, 0, 0), (4, 0, 0), (4, 1, 1)]:
        name = f"mux{mux}" + ("_spares" if spare_rows else "")
        c = Config.__new__(Config)
        c.word_size, c.num_words, c.num_banks = 32, 256, 1
        c.words_per_row, c.num_spare_rows, c.num_spare_cols = mux, spare_rows, spare_cols
        c.write_size_init = 8
        c.recompute_sizes()
        c.setup_multiport_constants()
        sim = Simulation.__new__(Simulation)
        sim.sram, sim.words_per_row = c, mux
        occupied = set()
        for address in range(c.num_words):
            bits = format(address, f"0{c.bank_addr_size}b")
            row = sim.get_address_row_number(bits)
            for bit in range(c.word_size):
                col = sim.get_data_bit_column_number(bits, bit)
                assert row < c.num_rows_temp and col < c.num_cols
                assert (row, col) not in occupied
                occupied.add((row, col))
                if name == "mux4":
                    mappings.append({"address": address, "data_bit": bit,
                                     "core_row": row, "core_column": col})
        assert len(occupied) == 8192
        model = Verilog.__new__(Verilog)
        model.__dict__.update(c.__dict__)
        model.name = "study_256x32_" + name
        model_path = OUT / (model.name + ".v")
        model.verilog_write(str(model_path))
        v = model_path.read_text()
        assert "always @(posedge clk0)" in v
        assert v.count("always @ (negedge clk0)") == 2
        assert f"parameter ADDR_WIDTH = {c.bank_addr_size}" in v
        assert f"parameter DATA_WIDTH = {32 + spare_cols}" in v
        assert "parameter DELAY = 3" in v  # An arbitrary behavior parameter, not measured delay.
        cases.append({"case": name, "words_per_row": mux,
                      "logical_words": c.num_words, "logical_word_bits": c.word_size,
                      "core_rows_without_spares": c.num_rows_temp,
                      "rows_including_spares": c.num_rows,
                      "core_columns_without_spares": c.num_cols,
                      "columns_including_spares": c.num_cols + spare_cols,
                      "row_address_bits": c.row_addr_size, "column_address_bits": c.col_addr_size,
                      "external_address_bits": c.bank_addr_size,
                      "external_data_bits": c.word_size + spare_cols,
                      "mapped_core_bits_checked": len(occupied),
                      "behavior_model": model_path.name})
    with (OUT / "mux4_address_map.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(mappings[0]))
        writer.writeheader()
        writer.writerows(mappings)
    report = {"commit": commit, "version": (SOURCE / "VERSION").read_text().strip(),
              "scope": "Isolated source-method execution; no macro build or circuit/physical verification.",
              "source_hash_normalization": "CRLF converted to LF before SHA-256",
              "cases": cases, "source_index": source_index()}
    (OUT / "source_probe.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                                           encoding="utf-8")
    print(json.dumps({"commit": commit, "cases": cases,
                      "total_address_bit_mappings_checked": sum(x["mapped_core_bits_checked"] for x in cases),
                      "scope": report["scope"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

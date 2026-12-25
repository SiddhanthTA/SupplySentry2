"""Offline regression tests for the Ministry monthly cargo PDF parser.

Run from the repository root:
    py -3.12 .\experiments\source-probes\stage-c\test_ministry_ports_monthly_cargo.py
"""
from __future__ import annotations

import unittest

from probe_ministry_ports_monthly_cargo import (
    AUTHORITY_PORTS,
    CATEGORIES,
    COMMODITY_PATTERNS,
    EXPECTED_PORTS,
    evaluate_quality_gate,
    parse_commodity_table,
    parse_port_table,
    parser_self_test,
    reconciliation_commodity_table,
    reconciliation_port_table,
)


def numeric_row(base: int) -> str:
    """Eight values in the Ministry's Table 1 / Table 2 field order."""
    values = [base, base, 1, 0, base * 10, base * 10, 1, 0]
    return " ".join(str(value) for value in values)


def port_values() -> dict[tuple[str, str], str]:
    values: dict[tuple[str, str], str] = {}
    for category_index, category in enumerate(CATEGORIES):
        bases: dict[str, int] = {
            "KDS": 10 + category_index,
            "HDC": 20 + category_index,
        }
        bases["SMP Kolkata"] = bases["KDS"] + bases["HDC"]
        for index, port in enumerate(AUTHORITY_PORTS):
            if port not in bases:
                bases[port] = 50 + index * 10 + category_index
        for port in EXPECTED_PORTS:
            values[(port, category)] = numeric_row(bases[port])
        aggregate = sum(bases[port] for port in AUTHORITY_PORTS)
        values[("__TOTAL__", category)] = numeric_row(aggregate)
    return values


def build_plain_port_fixture() -> str:
    values = port_values()
    lines = ["TABLE-1 : Major Port-wise Monthly Cargo handled"]
    for port in EXPECTED_PORTS:
        lines.append(port)
        for category in CATEGORIES:
            lines.append(f"{category} {values[(port, category)]}")
    lines.append("Total")
    for category in CATEGORIES:
        lines.append(f"{category} {values[('__TOTAL__', category)]}")
    lines.append("P-Provisional A-Advanced Estimates")
    return "\n".join(lines)


def build_layout_port_fixture() -> str:
    values = port_values()
    lines = ["TABLE-1 : Major Port-wise Monthly Cargo handled"]
    for port in EXPECTED_PORTS:
        for category_index, category in enumerate(CATEGORIES):
            # The PDF vertically merges the port-name cell and places its text
            # on the middle (Coastal) row, not on all three category rows.
            prefix = f"{port} " if category_index == 1 else ""
            lines.append(f"{prefix}{category} {values[(port, category)]}")
    for category_index, category in enumerate(CATEGORIES):
        prefix = "Total " if category_index == 1 else ""
        lines.append(f"{prefix}{category} {values[('__TOTAL__', category)]}")
    lines.append("P-Provisional A-Advanced Estimates")
    return "\n".join(lines)


def build_commodity_fixture(layout: bool = False) -> str:
    entries: list[tuple[str, list[int]]] = []
    base = 10
    for label, _pattern in COMMODITY_PATTERNS:
        if label in ("Total", "Container Tonnes", "Container TEUs"):
            continue
        entries.append((label, [base, base, 1, 0, base * 10, base * 10, 1, 0]))
        base += 10

    # Use the exact visible wording variations seen in the PDFs.
    lines = ["Table-2: Commodity-Wise Cargo handled by Major Ports"]
    for label, values in entries:
        if label == "Food Grains excluding Pulses":
            lines.append("Food Grains excluding " + " ".join(map(str, values)))
            if layout:
                lines.append("Pulses")
        elif label == "Fertilizer":
            lines.append("Ferti-lizer " + " ".join(map(str, values)))
        else:
            lines.append(label + " " + " ".join(map(str, values)))

    tonne_values = [25, 25, 1, 0, 250, 250, 1, 0]
    if layout:
        lines.append("Container Container Tonnes " + " ".join(map(str, tonne_values)))
        lines.append("TEUs 900 950 1 5 9000 9500 1 5")
    else:
        lines.append(
            "Container Container Tonnes "
            + " ".join(map(str, tonne_values))
            + " TEUs 900 950 1 5 9000 9500 1 5"
        )

    tonne_rows = [values for _label, values in entries] + [tonne_values]
    total = [
        sum(row[0] for row in tonne_rows),
        sum(row[1] for row in tonne_rows),
        100,
        0,
        sum(row[4] for row in tonne_rows),
        sum(row[5] for row in tonne_rows),
        100,
        0,
    ]
    lines.append("Total " + " ".join(map(str, total)))
    lines.append("*TEUs in Numbers")
    lines.append("ABBREVATIONS USED")
    return "\n".join(lines)


class MinistryCargoParserTests(unittest.TestCase):
    def test_probe_embedded_self_test_passes(self) -> None:
        self.assertEqual(parser_self_test()["status"], "PASS")

    def test_plain_text_keeps_port_context_across_three_category_lines(self) -> None:
        parsed = parse_port_table(build_plain_port_fixture())
        self.assertEqual(len(parsed["rows"]), 42)
        self.assertEqual(set(parsed["total_rows"]), set(CATEGORIES))
        self.assertEqual(parsed["duplicate_key_count"], 0)
        checks = reconciliation_port_table(parsed)
        self.assertEqual(checks["match_count"], 24)
        self.assertEqual(checks["mismatch_count"], 0)
        self.assertEqual(checks["not_comparable_count"], 0)

    def test_layout_text_handles_vertically_merged_port_name_cells(self) -> None:
        parsed = parse_port_table(build_layout_port_fixture())
        self.assertEqual(len(parsed["rows"]), 42)
        self.assertEqual(set(parsed["total_rows"]), set(CATEGORIES))
        self.assertEqual(parsed["duplicate_key_count"], 0)
        checks = reconciliation_port_table(parsed)
        self.assertEqual(checks["match_count"], 24)
        self.assertEqual(checks["mismatch_count"], 0)
        self.assertEqual(checks["not_comparable_count"], 0)

    def test_commodity_table_keeps_tonnes_and_teus_separate_in_both_layouts(self) -> None:
        for layout in (False, True):
            with self.subTest(layout=layout):
                parsed = parse_commodity_table(build_commodity_fixture(layout=layout))
                lookup = {row["commodity"]: row for row in parsed["rows"]}
                self.assertEqual(len(lookup), len(COMMODITY_PATTERNS))
                self.assertIn("Container Tonnes", lookup)
                self.assertIn("Container TEUs", lookup)
                self.assertEqual(lookup["Container TEUs"]["unit"], "TEUs")
                self.assertEqual(lookup["Container Tonnes"]["unit"], "tonnes")
                self.assertEqual(lookup["Container TEUs"]["same_month_prior_year_teus"], 900)
                self.assertEqual(lookup["Food Grains excluding Pulses"]["same_month_prior_year_tonnes"], 10)
                self.assertEqual(lookup["Pulses"]["same_month_prior_year_tonnes"], 140)
                self.assertEqual(parsed["duplicate_label_count"], 0)
                self.assertEqual(reconciliation_commodity_table(parsed)["status"], "MATCH")

    def test_quality_gate_fails_when_a_port_category_row_is_missing(self) -> None:
        port_result = parse_port_table(build_plain_port_fixture())
        commodity_result = parse_commodity_table(build_commodity_fixture())
        port_result["rows"] = port_result["rows"][:-1]
        gate = evaluate_quality_gate(
            title_period="2026-11",
            expected_period="2026-11",
            port_result=port_result,
            commodity_result=commodity_result,
            port_headers_found=True,
            commodity_headers_found=True,
        )
        self.assertEqual(gate["status"], "FAIL")
        self.assertTrue(any("detail rows incomplete" in failure for failure in gate["failures"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)

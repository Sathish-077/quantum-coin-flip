"""Automated tests for the Quantum Coin Flip – QRNG project.

Run from the project folder with:
    python -m unittest discover -s tests -v

The tests run real Qiskit circuits on the Qiskit Aer simulator. They check
circuit structure, input validation, counts, percentages, decimal
conversion, dice mapping and chart rendering.
"""

from __future__ import annotations

import io
import unittest

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from qrng import analysis, circuits, concepts, simulator, visuals


class CircuitTests(unittest.TestCase):
    """Check that the circuits really use a Hadamard gate and measurement."""

    def test_coin_circuit_structure(self):
        circuit = circuits.build_coin_circuit()
        self.assertEqual(circuit.num_qubits, 1)
        self.assertEqual(circuit.num_clbits, 1)
        operations = circuit.count_ops()
        self.assertEqual(operations.get("h"), 1)
        self.assertEqual(operations.get("measure"), 1)

    def test_coin_circuit_before_measurement_is_equal_superposition(self):
        circuit = circuits.build_coin_circuit()
        circuit.remove_final_measurements(inplace=True)
        probabilities = Statevector.from_instruction(circuit).probabilities_dict()
        self.assertAlmostEqual(probabilities["0"], 0.5, places=9)
        self.assertAlmostEqual(probabilities["1"], 0.5, places=9)

    def test_random_bits_circuit_uses_one_hadamard_per_qubit(self):
        for num_qubits in (1, 4, 8):
            circuit = circuits.build_random_bits_circuit(num_qubits)
            self.assertEqual(circuit.num_qubits, num_qubits)
            self.assertEqual(circuit.num_clbits, num_qubits)
            self.assertEqual(circuit.count_ops().get("h"), num_qubits)
            self.assertEqual(circuit.count_ops().get("measure"), num_qubits)

    def test_random_bits_circuit_is_uniform_for_three_qubits(self):
        circuit = circuits.build_random_bits_circuit(3)
        circuit.remove_final_measurements(inplace=True)
        probabilities = Statevector.from_instruction(circuit).probabilities_dict()
        self.assertEqual(set(probabilities), {"000", "001", "010", "011", "100", "101", "110", "111"})
        for probability in probabilities.values():
            self.assertAlmostEqual(probability, 0.125, places=9)

    def test_dice_circuit_structure(self):
        circuit = circuits.build_dice_circuit()
        self.assertEqual(circuit.num_qubits, 3)
        self.assertEqual(circuit.num_clbits, 3)
        self.assertEqual(circuit.count_ops().get("h"), 3)
        self.assertEqual(circuit.count_ops().get("measure"), 3)

    def test_invalid_qubit_counts_are_rejected(self):
        bad_values = (0, -3, circuits.MAX_QUBITS + 1, 2.5, True, "4", None)
        for bad in bad_values:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    circuits.build_random_bits_circuit(bad)


class CoinFlipTests(unittest.TestCase):
    """Feature 1 and 2: single flips, shot counts and the 50/50 distribution."""

    def test_single_flip_returns_valid_outcome(self):
        for seed in range(10):
            result = simulator.flip_coin(seed=seed)
            self.assertIn(result["bit"], ("0", "1"))
            self.assertEqual(result["outcome"], {"0": "HEADS", "1": "TAILS"}[result["bit"]])

    def test_single_flips_are_not_constant(self):
        outcomes = {simulator.flip_coin(seed=seed)["bit"] for seed in range(40)}
        self.assertEqual(outcomes, {"0", "1"})

    def test_all_shot_options_run_and_counts_add_up(self):
        for shots in circuits.SHOT_OPTIONS:
            with self.subTest(shots=shots):
                counts = simulator.run_circuit(
                    circuits.build_coin_circuit(), shots=shots, seed=1234
                )
                self.assertEqual(sum(counts.values()), shots)
                self.assertTrue(set(counts).issubset({"0", "1"}))

    def test_both_outcomes_appear_with_many_shots(self):
        counts = simulator.run_circuit(circuits.build_coin_circuit(), shots=1000, seed=2026)
        self.assertGreater(counts.get("0", 0), 0)
        self.assertGreater(counts.get("1", 0), 0)

    def test_distribution_approaches_fifty_percent(self):
        counts = simulator.run_circuit(circuits.build_coin_circuit(), shots=4000, seed=7)
        summary = analysis.coin_summary(counts)
        self.assertGreater(summary["percent_heads"], 45.0)
        self.assertLess(summary["percent_heads"], 55.0)
        self.assertAlmostEqual(summary["percent_heads"] + summary["percent_tails"], 100.0, places=9)

    def test_same_seed_gives_repeatable_counts(self):
        first = simulator.run_circuit(circuits.build_coin_circuit(), shots=200, seed=99)
        second = simulator.run_circuit(circuits.build_coin_circuit(), shots=200, seed=99)
        self.assertEqual(first, second)

    def test_invalid_shots_are_rejected(self):
        bad_values = (0, -5, 1.5, "10", True, simulator.MAX_SHOTS + 1)
        for bad in bad_values:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    simulator.run_circuit(circuits.build_coin_circuit(), shots=bad)

    def test_invalid_circuit_type_is_rejected(self):
        with self.assertRaises(TypeError):
            simulator.run_circuit("not a circuit", shots=10)

    def test_invalid_seed_is_rejected(self):
        for bad in (1.5, "7", True, -1):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    simulator.run_circuit(circuits.build_coin_circuit(), shots=10, seed=bad)


class AnalysisTests(unittest.TestCase):
    """Check the percentage and explanation helpers."""

    def test_coin_summary_percentages(self):
        summary = analysis.coin_summary({"0": 504, "1": 496})
        self.assertEqual(summary["total"], 1000)
        self.assertAlmostEqual(summary["percent_heads"], 50.4, places=9)
        self.assertAlmostEqual(summary["percent_tails"], 49.6, places=9)
        self.assertAlmostEqual(summary["percent_heads"] + summary["percent_tails"], 100.0, places=9)

    def test_coin_summary_fills_missing_outcome_with_zero(self):
        summary = analysis.coin_summary({"1": 10})
        self.assertEqual(summary["counts"], {"0": 0, "1": 10})
        self.assertEqual(summary["percent_tails"], 100.0)

    def test_coin_summary_rejects_empty_counts(self):
        with self.assertRaises(ValueError):
            analysis.coin_summary({})

    def test_explanation_uses_the_real_numbers(self):
        text = analysis.coin_explanation(analysis.coin_summary({"0": 60, "1": 40}))
        self.assertIn("100 shots", text)
        self.assertIn("60 times (60.00%)", text)
        self.assertIn("40 times (40.00%)", text)

    def test_outcome_label_mapping(self):
        self.assertEqual(analysis.outcome_label("0"), "HEADS")
        self.assertEqual(analysis.outcome_label("1"), "TAILS")
        with self.assertRaises(ValueError):
            analysis.outcome_label("2")


class RandomNumberTests(unittest.TestCase):
    """Feature 3: multi-qubit random bitstrings and decimal conversion."""

    def test_bitstring_to_int(self):
        self.assertEqual(analysis.bitstring_to_int("00000000"), 0)
        self.assertEqual(analysis.bitstring_to_int("11111111"), 255)
        self.assertEqual(analysis.bitstring_to_int("1011"), 11)
        self.assertEqual(analysis.bitstring_to_int("1"), 1)

    def test_invalid_bitstrings_are_rejected(self):
        for bad in ("", "102", "abc", 101, None, "1 0"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    analysis.bitstring_to_int(bad)

    def test_generate_random_numbers(self):
        result = simulator.generate_random_numbers(8, 12, seed=11)
        self.assertEqual(result["num_qubits"], 8)
        self.assertEqual(result["max_value"], 255)
        self.assertEqual(len(result["numbers"]), 12)
        for item in result["numbers"]:
            self.assertEqual(len(item["bits"]), 8)
            self.assertTrue(set(item["bits"]).issubset({"0", "1"}))
            self.assertEqual(item["decimal"], int(item["bits"], 2))
            self.assertLessEqual(item["decimal"], 255)

    def test_generated_numbers_vary(self):
        result = simulator.generate_random_numbers(6, 30, seed=5)
        values = {item["decimal"] for item in result["numbers"]}
        self.assertGreater(len(values), 1)

    def test_single_qubit_generator(self):
        result = simulator.generate_random_numbers(1, 5, seed=3)
        for item in result["numbers"]:
            self.assertIn(item["bits"], ("0", "1"))
            self.assertEqual(item["decimal"], int(item["bits"]))

    def test_invalid_number_counts_are_rejected(self):
        bad_values = (0, -1, 2.5, True, simulator.MAX_RANDOM_NUMBERS + 1)
        for bad in bad_values:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    simulator.generate_random_numbers(4, bad)

    def test_bit_balance_counts_every_bit(self):
        numbers = [{"bits": "1010", "decimal": 10}, {"bits": "0110", "decimal": 6}]
        self.assertEqual(analysis.bit_balance_from_numbers(numbers), {"0": 4, "1": 4})


class DiceTests(unittest.TestCase):
    """Feature 4: the 3-qubit dice with rejection sampling."""

    def test_mapping_of_all_eight_outcomes(self):
        counts = {format(value, "03b"): 10 for value in range(8)}
        valid, rejected = analysis.split_dice_bitstrings(counts)
        self.assertEqual(sorted(set(valid)), [1, 2, 3, 4, 5, 6])
        self.assertEqual(len(valid), 60)
        self.assertEqual(len(rejected), 20)
        self.assertEqual(
            analysis.count_dice_faces(valid),
            {1: 10, 2: 10, 3: 10, 4: 10, 5: 10, 6: 10},
        )

    def test_mapping_uses_the_decimal_value(self):
        # 0 -> face 1, 5 -> face 6, 6 and 7 are rejected.
        counts = {"000": 4, "101": 3, "110": 1, "111": 2}
        valid, rejected = analysis.split_dice_bitstrings(counts)
        self.assertEqual(sorted(valid), [1, 1, 1, 1, 6, 6, 6])
        self.assertEqual(sorted(rejected), [6, 7, 7])

    def test_rejects_wrong_length_bitstring(self):
        with self.assertRaises(ValueError):
            analysis.split_dice_bitstrings({"10": 1})

    def test_count_dice_faces_rejects_bad_roll(self):
        with self.assertRaises(ValueError):
            analysis.count_dice_faces([1, 7])

    def test_single_roll_completes(self):
        result = simulator.simulate_dice_rolls(1, seed=8)
        self.assertTrue(result["completed"])
        self.assertEqual(len(result["rolls"]), 1)
        self.assertIn(result["rolls"][0], range(1, 7))

    def test_dice_rolls_are_valid_and_accounted_for(self):
        result = simulator.simulate_dice_rolls(60, seed=3)
        self.assertTrue(result["completed"])
        self.assertEqual(result["rolls_completed"], 60)
        self.assertEqual(len(result["rolls"]), 60)
        self.assertTrue(all(1 <= roll <= 6 for roll in result["rolls"]))

        raw = analysis.raw_outcome_summary(result["raw_counts"])
        self.assertEqual(sum(result["raw_counts"].values()), result["shots_used"])
        self.assertEqual(result["shots_used"], 60 + raw["rejected_shots"])
        self.assertEqual(raw["rejected_shots"], raw["counts"]["110"] + raw["counts"]["111"])

    def test_dice_faces_are_roughly_uniform(self):
        result = simulator.simulate_dice_rolls(600, seed=21)
        summary = analysis.dice_summary(result["rolls"])
        self.assertEqual(summary["total"], 600)
        self.assertEqual(set(summary["counts"]), {1, 2, 3, 4, 5, 6})
        for face, percentage in summary["percentages"].items():
            self.assertGreater(percentage, 8.0, f"face {face} share too low")
            self.assertLess(percentage, 26.0, f"face {face} share too high")

    def test_invalid_roll_counts_are_rejected(self):
        bad_values = (0, -2, 1.5, True, simulator.MAX_DICE_ROLLS + 1)
        for bad in bad_values:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    simulator.simulate_dice_rolls(bad)


class VisualAndContentTests(unittest.TestCase):
    """Check that charts, circuit drawings and concept text are present."""

    def test_charts_render_to_png(self):
        counts = {"0": 52, "1": 48}
        figures = [
            visuals.plot_counts(
                counts,
                title="Test counts",
                colors=visuals.OUTCOME_COLORS,
                tick_labels=["HEADS (0)", "TAILS (1)"],
                reference=50,
                reference_label="Ideal: 50%",
            ),
            visuals.plot_distribution(
                counts, title="Test distribution", colors=visuals.OUTCOME_COLORS
            ),
            visuals.plot_counts(
                {"1": 10, "2": 12, "3": 9, "4": 11, "5": 8, "6": 10},
                title="Test dice",
                colors=visuals.DICE_COLORS,
            ),
        ]
        for figure in figures:
            buffer = io.BytesIO()
            figure.savefig(buffer, format="png", bbox_inches="tight")
            self.assertGreater(buffer.tell(), 1000)

    def test_circuit_diagrams_render(self):
        drawn_circuits = [
            visuals.draw_circuit(circuits.build_coin_circuit()),
            visuals.draw_circuit(circuits.build_random_bits_circuit(8), fold=20),
            visuals.draw_circuit(circuits.build_dice_circuit()),
        ]
        for figure in drawn_circuits:
            buffer = io.BytesIO()
            figure.savefig(buffer, format="png", bbox_inches="tight")
            self.assertGreater(buffer.tell(), 1000)

    def test_circuit_text_diagram(self):
        coin_text = visuals.circuit_text(circuits.build_coin_circuit())
        self.assertIn("H", coin_text)
        self.assertIn("M", coin_text)
        self.assertIn("c:", coin_text)
        dice_text = visuals.circuit_text(circuits.build_dice_circuit())
        self.assertIn("q_0", dice_text)
        self.assertIn("q_2", dice_text)

    def test_nine_core_concepts_are_documented(self):
        self.assertEqual(len(concepts.CORE_CONCEPTS), 9)
        for concept in concepts.CORE_CONCEPTS:
            self.assertTrue(concept["term"])
            self.assertTrue(concept["short"])
            self.assertTrue(concept["detail"])

    def test_draw_circuit_rejects_non_circuit(self):
        with self.assertRaises(TypeError):
            visuals.draw_circuit("not a circuit")


if __name__ == "__main__":
    unittest.main()

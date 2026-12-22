"""Run the quantum circuits and save real outputs into ``outputs/``.

Usage (from the project folder):
    python scripts/generate_outputs.py

Every number, table, text diagram and PNG in ``outputs/`` is produced by this
script from actual Qiskit Aer simulator runs.

About seeds
-----------
The recorded runs use fixed Aer seeds so that the saved evidence can be
reproduced exactly (same seed + same circuit -> same counts). A seed only
makes the simulator's sampling repeatable; the outcomes still come from
Aer. The Streamlit dashboard does not use seeds, so each click there is a
fresh, unpredictable run.
"""

from __future__ import annotations

import json
import platform
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import qiskit
import qiskit_aer
import streamlit

from qrng import analysis, circuits, simulator, visuals

OUTPUT_DIR = ROOT / "outputs"
SEED = 2026


def save_figure(figure, filename: str) -> str:
    """Save a Matplotlib figure as PNG with its dark background."""
    path = OUTPUT_DIR / filename
    figure.savefig(path, dpi=150, bbox_inches="tight", facecolor=figure.get_facecolor())
    plt.close(figure)
    return filename


def main() -> int:
    OUTPUT_DIR.mkdir(exist_ok=True)
    generated_at = datetime.now().isoformat(timespec="seconds")

    results = {
        "generated_at": generated_at,
        "simulator": "Qiskit Aer Simulator (AerSimulator, ideal, noise-free)",
        "seed_for_recorded_runs": SEED,
        "seed_note": (
            "Recorded runs use Aer seed_simulator = SEED + offset so the evidence can be "
            "reproduced exactly. The dashboard runs without seeds, so each click is a "
            "fresh run."
        ),
        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "qiskit": qiskit.__version__,
            "qiskit_aer": qiskit_aer.__version__,
            "numpy": np.__version__,
            "matplotlib": matplotlib.__version__,
            "streamlit": streamlit.__version__,
        },
    }
    checks: list[dict] = []

    def check(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "passed": bool(passed), "detail": detail})

    # ------------------------------------------------------------------
    # Circuit diagrams (drawn live by Qiskit)
    # ------------------------------------------------------------------
    coin_circuit = circuits.build_coin_circuit()
    dice_circuit = circuits.build_dice_circuit()
    qrng_circuit = circuits.build_random_bits_circuit(8)

    (OUTPUT_DIR / "coin_circuit.txt").write_text(
        visuals.circuit_text(coin_circuit) + "\n", encoding="utf-8"
    )
    (OUTPUT_DIR / "dice_circuit.txt").write_text(
        visuals.circuit_text(dice_circuit) + "\n", encoding="utf-8"
    )
    (OUTPUT_DIR / "qrng_8qubit_circuit.txt").write_text(
        visuals.circuit_text(qrng_circuit) + "\n", encoding="utf-8"
    )
    save_figure(visuals.draw_circuit(coin_circuit), "coin_circuit.png")
    save_figure(visuals.draw_circuit(qrng_circuit, fold=20), "qrng_8qubit_circuit.png")
    save_figure(visuals.draw_circuit(dice_circuit), "dice_circuit.png")

    # ------------------------------------------------------------------
    # Feature 1: single quantum coin flip
    # ------------------------------------------------------------------
    recorded_flip = simulator.flip_coin(seed=SEED)
    fresh_flips = [simulator.flip_coin() for _ in range(12)]
    results["single_flip"] = {
        "recorded_with_seed": recorded_flip,
        "fresh_unseeded_flips": fresh_flips,
    }
    check(
        "Single flip returns HEADS (0) or TAILS (1)",
        recorded_flip["outcome"] in ("HEADS", "TAILS")
        and recorded_flip["bit"] in ("0", "1"),
        f"recorded flip with seed {SEED}: {recorded_flip['outcome']} (bit {recorded_flip['bit']})",
    )
    check(
        "12 fresh unseeded single flips contain both HEADS and TAILS",
        len({flip["bit"] for flip in fresh_flips}) == 2,
        "outcomes: " + ", ".join(flip["outcome"] for flip in fresh_flips),
    )

    # ------------------------------------------------------------------
    # Feature 2: multiple coin flips for each supported shot count
    # ------------------------------------------------------------------
    runs = []
    for shots in circuits.SHOT_OPTIONS:
        counts = simulator.run_circuit(coin_circuit, shots=shots, seed=SEED + shots)
        summary = analysis.coin_summary(counts)
        runs.append(
            {
                "shots": shots,
                "counts": summary["counts"],
                "heads": summary["heads"],
                "tails": summary["tails"],
                "percent_heads": round(summary["percent_heads"], 2),
                "percent_tails": round(summary["percent_tails"], 2),
                "gap_from_50_percentage_points": round(abs(summary["percent_heads"] - 50.0), 2),
                "explanation": analysis.coin_explanation(summary),
            }
        )
        check(
            f"{shots} shots: counts add up to the shot count",
            sum(summary["counts"].values()) == shots,
            f"HEADS {summary['heads']} + TAILS {summary['tails']} = {sum(summary['counts'].values())}",
        )
        check(
            f"{shots} shots: percentages match the counts",
            abs(summary["percent_heads"] - summary["heads"] / shots * 100.0) < 1e-9
            and abs(summary["percent_tails"] - summary["tails"] / shots * 100.0) < 1e-9,
            f"HEADS {summary['percent_heads']:.2f}% and TAILS {summary['percent_tails']:.2f}%",
        )
        if shots >= 100:
            check(
                f"{shots} shots: both 0 and 1 appear",
                summary["heads"] > 0 and summary["tails"] > 0,
                f"HEADS {summary['heads']}, TAILS {summary['tails']}",
            )

    run_1000 = next(run for run in runs if run["shots"] == 1000)
    check(
        "1000 shots: HEADS share is between 45% and 55%",
        45.0 <= run_1000["percent_heads"] <= 55.0,
        f"HEADS share = {run_1000['percent_heads']:.2f}%, TAILS share = {run_1000['percent_tails']:.2f}%",
    )

    extra_shots = 10_000
    extra_counts = simulator.run_circuit(coin_circuit, shots=extra_shots, seed=SEED + extra_shots)
    extra_summary = analysis.coin_summary(extra_counts)
    check(
        "10,000 shots (extra check): HEADS share is between 48% and 52%",
        48.0 <= extra_summary["percent_heads"] <= 52.0,
        f"HEADS {extra_summary['heads']} ({extra_summary['percent_heads']:.2f}%), "
        f"TAILS {extra_summary['tails']} ({extra_summary['percent_tails']:.2f}%)",
    )
    results["multiple_flips"] = {
        "runs": runs,
        "extra_check_10000_shots": {
            "shots": extra_shots,
            "counts": extra_summary["counts"],
            "percent_heads": round(extra_summary["percent_heads"], 2),
            "percent_tails": round(extra_summary["percent_tails"], 2),
        },
    }

    # Charts for the 1000-shot run and the 10,000-shot check.
    summary_1000 = analysis.coin_summary(run_1000["counts"])
    save_figure(
        visuals.plot_counts(
            summary_1000["counts"],
            title="Quantum coin · 1000 shots (measurement counts)",
            xlabel="Measured bit (outcome)",
            ylabel="Number of shots",
            colors=visuals.OUTCOME_COLORS,
            tick_labels=["HEADS (0)", "TAILS (1)"],
            reference=500,
            reference_label="Ideal: 500 of 1000 (50%)",
        ),
        "coin_1000_counts.png",
    )
    save_figure(
        visuals.plot_distribution(
            summary_1000["counts"],
            title="Quantum coin · 1000 shots (percentage distribution)",
            xlabel="Measured bit (outcome)",
            colors=visuals.OUTCOME_COLORS,
            tick_labels=["HEADS (0)", "TAILS (1)"],
            reference=50.0,
            reference_label="Ideal: 50%",
        ),
        "coin_1000_percentages.png",
    )
    save_figure(
        visuals.plot_counts(
            extra_summary["counts"],
            title="Quantum coin · 10,000 shots (extra check)",
            xlabel="Measured bit (outcome)",
            ylabel="Number of shots",
            colors=visuals.OUTCOME_COLORS,
            tick_labels=["HEADS (0)", "TAILS (1)"],
            reference=extra_shots / 2,
            reference_label="Ideal: 5000 of 10000 (50%)",
        ),
        "coin_10000_counts.png",
    )

    # ------------------------------------------------------------------
    # Feature 3: quantum random number generator (8 qubits, 10 numbers)
    # ------------------------------------------------------------------
    qrng_result = simulator.generate_random_numbers(8, 10, seed=SEED)
    qrng_balance = analysis.bit_balance_from_numbers(qrng_result["numbers"])
    qrng_result["bit_balance"] = qrng_balance
    qrng_result["explanation"] = analysis.qrng_explanation(qrng_result)
    total_bits = qrng_balance["0"] + qrng_balance["1"]
    save_figure(
        visuals.plot_counts(
            qrng_balance,
            title=f"QRNG · bit balance over {total_bits} generated bits (8 qubits × 10 numbers)",
            xlabel="Measured bit value",
            ylabel="Number of bits",
            colors=visuals.OUTCOME_COLORS,
            tick_labels=["Bit 0", "Bit 1"],
            reference=total_bits / 2,
            reference_label="Ideal: 50% of bits",
        ),
        "qrng_bit_balance.png",
    )
    results["qrng"] = qrng_result
    numbers = qrng_result["numbers"]
    check(
        "QRNG: 10 numbers, each 8 bits, decimal equals int(bits, 2)",
        len(numbers) == 10
        and all(
            len(item["bits"]) == 8
            and item["decimal"] == int(item["bits"], 2)
            and 0 <= item["decimal"] <= 255
            for item in numbers
        ),
        f"bitstrings: {', '.join(item['bits'] for item in numbers)}",
    )

    # ------------------------------------------------------------------
    # Feature 4: quantum dice (600 rolls, rejection sampling)
    # ------------------------------------------------------------------
    dice_result = simulator.simulate_dice_rolls(600, seed=SEED)
    dice_counts = analysis.dice_summary(dice_result["rolls"])
    dice_raw = analysis.raw_outcome_summary(dice_result["raw_counts"])
    dice_explanation = analysis.dice_explanation(dice_result, dice_counts, dice_raw)

    save_figure(
        visuals.plot_counts(
            dice_counts["counts"],
            title="Quantum dice · 600 rolls (face counts)",
            xlabel="Dice face",
            ylabel="Number of rolls",
            colors=visuals.DICE_COLORS,
            reference=600 / 6,
            reference_label="Ideal: 1/6 of rolls (100)",
        ),
        "dice_600_counts.png",
    )
    save_figure(
        visuals.plot_distribution(
            dice_counts["counts"],
            title="Quantum dice · 600 rolls (face distribution)",
            xlabel="Dice face",
            ylabel="Share of rolls (%)",
            colors=visuals.DICE_COLORS,
            reference=100.0 / 6,
            reference_label="Ideal: 16.67% (1/6)",
        ),
        "dice_600_percentages.png",
    )
    raw_colors = {
        bits: (visuals.PINK if analysis.bitstring_to_int(bits) >= 6 else visuals.CYAN)
        for bits in dice_raw["counts"]
    }
    raw_ticks = [
        f"{bits}\n({analysis.bitstring_to_int(bits)})" for bits in dice_raw["counts"]
    ]
    save_figure(
        visuals.plot_counts(
            dice_raw["counts"],
            title="Quantum dice · raw 3-qubit outcomes before rejection",
            xlabel="Measured bitstring (decimal value)",
            ylabel="Number of shots",
            colors=raw_colors,
            tick_labels=raw_ticks,
            reference=dice_raw["total"] / 8,
            reference_label="Ideal: 1/8 of shots",
        ),
        "dice_600_raw_outcomes.png",
    )

    face_percentages = sorted(dice_counts["percentages"].values())
    results["dice"] = {
        "rolls_requested": dice_result["rolls_requested"],
        "rolls_completed": dice_result["rolls_completed"],
        "shots_used": dice_result["shots_used"],
        "rounds": dice_result["rounds"],
        "completed": dice_result["completed"],
        "rolls": dice_result["rolls"],
        "face_counts": dice_counts["counts"],
        "face_percentages": {
            str(face): round(pct, 2) for face, pct in dice_counts["percentages"].items()
        },
        "raw_outcome_counts": dice_raw["counts"],
        "raw_outcome_percentages": {
            bits: round(pct, 2) for bits, pct in dice_raw["percentages"].items()
        },
        "rejected_shots": dice_raw["rejected_shots"],
        "rejection_rate_percent": round(
            dice_raw["rejected_shots"] / dice_raw["total"] * 100.0, 2
        ),
        "explanation": dice_explanation,
    }
    check(
        "Dice: all 600 requested rolls completed",
        dice_result["completed"] and dice_result["rolls_completed"] == 600,
        f"{dice_result['rolls_completed']} rolls in {dice_result['shots_used']} shots and "
        f"{dice_result['rounds']} batches",
    )
    check(
        "Dice: every face value is between 1 and 6",
        all(1 <= roll <= 6 for roll in dice_result["rolls"]),
        f"rolls stored: {len(dice_result['rolls'])}",
    )
    check(
        "Dice: rejected shots are exactly outcomes 6 ('110') and 7 ('111')",
        dice_raw["rejected_shots"]
        == dice_raw["counts"]["110"] + dice_raw["counts"]["111"]
        and dice_raw["accepted_shots"] == 600,
        f"{dice_raw['rejected_shots']} rejected shots: "
        f"110 -> {dice_raw['counts']['110']}, 111 -> {dice_raw['counts']['111']}",
    )
    check(
        "Dice: shots used = valid rolls + rejected shots",
        dice_result["shots_used"] == 600 + dice_raw["rejected_shots"],
        f"{dice_result['shots_used']} = 600 + {dice_raw['rejected_shots']}",
    )
    check(
        "Dice: all 6 faces appear and each share is between 8% and 26%",
        all(count > 0 for count in dice_counts["counts"].values())
        and face_percentages[0] > 8.0
        and face_percentages[-1] < 26.0,
        "shares: "
        + ", ".join(
            f"face {face}: {pct:.2f}%" for face, pct in dice_counts["percentages"].items()
        ),
    )

    # ------------------------------------------------------------------
    # Source and validation checks
    # ------------------------------------------------------------------
    source_files = [ROOT / "app.py", *sorted((ROOT / "qrng").glob("*.py"))]
    random_pattern = re.compile(r"^\s*(import random\b|from random import\b)", re.MULTILINE)
    offenders = [
        path.name
        for path in source_files
        if random_pattern.search(path.read_text(encoding="utf-8"))
    ]
    check(
        "No Python random module in app.py or qrng/*.py",
        not offenders,
        "checked app.py and " + ", ".join(p.name for p in sorted((ROOT / "qrng").glob("*.py")))
        if not offenders
        else f"found in: {', '.join(offenders)}",
    )
    coin_ops = dict(coin_circuit.count_ops())
    check(
        "Coin circuit has exactly one H gate and one measurement",
        coin_ops.get("h") == 1 and coin_ops.get("measure") == 1,
        f"operations: {coin_ops}",
    )
    dice_ops = dict(dice_circuit.count_ops())
    check(
        "Dice circuit has 3 qubits, 3 H gates and 3 measurements",
        dice_circuit.num_qubits == 3
        and dice_ops.get("h") == 3
        and dice_ops.get("measure") == 3,
        f"qubits: {dice_circuit.num_qubits}, operations: {dice_ops}",
    )

    passed = sum(1 for item in checks if item["passed"])
    results["validation"] = {
        "total_checks": len(checks),
        "passed_checks": passed,
        "failed_checks": len(checks) - passed,
        "checks": checks,
    }

    # ------------------------------------------------------------------
    # Save results.json
    # ------------------------------------------------------------------
    (OUTPUT_DIR / "results.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # ------------------------------------------------------------------
    # Save validation_report.txt (plain text, easy to paste in a report)
    # ------------------------------------------------------------------
    env = results["environment"]
    lines = [
        "QUANTUM COIN FLIP – QUANTUM RANDOM BIT GENERATOR (QRNG)",
        "VALIDATION REPORT · actual output of scripts/generate_outputs.py",
        "=" * 72,
        f"Generated at : {generated_at}",
        f"Simulator    : {results['simulator']}",
        f"Environment  : Python {env['python']}, Qiskit {env['qiskit']}, "
        f"qiskit-aer {env['qiskit_aer']}, NumPy {env['numpy']}, "
        f"Matplotlib {env['matplotlib']}, Streamlit {env['streamlit']}",
        f"Seeds        : recorded runs use Aer seed_simulator = {SEED} + offset "
        "(for exact reproduction).",
        "",
        "1. SINGLE QUANTUM COIN FLIP",
        "-" * 72,
        f"Recorded flip (seed {SEED}) : {recorded_flip['outcome']} (bit {recorded_flip['bit']})",
        "12 fresh unseeded flips     : "
        + ", ".join(f"{flip['outcome']}({flip['bit']})" for flip in fresh_flips),
        "",
        "2. MULTIPLE COIN FLIPS (one H-gate circuit, repeated shots)",
        "-" * 72,
        f"{'Shots':>6} | {'HEADS (0)':>10} | {'TAILS (1)':>10} | {'HEADS %':>9} | "
        f"{'TAILS %':>9} | {'Gap from 50%':>12}",
    ]
    for run in runs:
        lines.append(
            f"{run['shots']:>6} | {run['heads']:>10} | {run['tails']:>10} | "
            f"{run['percent_heads']:>8.2f}% | {run['percent_tails']:>8.2f}% | "
            f"{run['gap_from_50_percentage_points']:>11.2f} pp"
        )
    extra = results["multiple_flips"]["extra_check_10000_shots"]
    lines.append(
        f"{extra['shots']:>6} | {extra['counts']['0']:>10} | {extra['counts']['1']:>10} | "
        f"{extra['percent_heads']:>8.2f}% | {extra['percent_tails']:>8.2f}% | "
        f"{abs(extra['percent_heads'] - 50.0):>11.2f} pp   (extra convergence check)"
    )
    lines += [
        "",
        "3. QUANTUM RANDOM NUMBER GENERATOR (8 qubits, 10 numbers)",
        "-" * 72,
        f"{'No.':>3} | {'Binary':>8} | {'Decimal':>7}",
    ]
    for index, item in enumerate(numbers, start=1):
        lines.append(f"{index:>3} | {item['bits']:>8} | {item['decimal']:>7}")
    lines += [
        f"Bit balance over {total_bits} bits: 0 -> {qrng_balance['0']} "
        f"({qrng_balance['0'] / total_bits * 100:.1f}%), 1 -> {qrng_balance['1']} "
        f"({qrng_balance['1'] / total_bits * 100:.1f}%)",
        "",
        "4. QUANTUM DICE (3 qubits, 600 requested rolls, rejection sampling)",
        "-" * 72,
        f"Rolls completed : {dice_result['rolls_completed']} of {dice_result['rolls_requested']} "
        f"in {dice_result['shots_used']} shots and {dice_result['rounds']} batches",
        f"Rejected shots  : {dice_raw['rejected_shots']} "
        f"({results['dice']['rejection_rate_percent']:.2f}% of shots; ideal 25%)",
        "Raw 3-qubit outcomes (shots):",
        "  " + ", ".join(
            f"{bits} ({analysis.bitstring_to_int(bits)}): {count}"
            for bits, count in dice_raw["counts"].items()
        ),
        "Final dice faces (accepted rolls):",
        f"{'Face':>4} | {'Count':>5} | {'Share':>7}",
    ]
    for face in sorted(dice_counts["counts"]):
        lines.append(
            f"{face:>4} | {dice_counts['counts'][face]:>5} | "
            f"{dice_counts['percentages'][face]:>6.2f}%"
        )
    lines += [
        "",
        "5. VALIDATION CHECKS",
        "-" * 72,
    ]
    for index, item in enumerate(checks, start=1):
        status = "PASS" if item["passed"] else "FAIL"
        lines.append(f"[{status}] {index:>2}. {item['check']}  ->  {item['detail']}")
    lines += [
        "",
        f"RESULT: {passed} of {len(checks)} checks passed.",
        "",
        "Note: every value above comes from the Qiskit Aer simulator (an ideal,",
        "noise-free simulator). These are not measurements from real quantum hardware.",
        "",
    ]
    (OUTPUT_DIR / "validation_report.txt").write_text("\n".join(lines), encoding="utf-8")

    # Console summary
    print(f"Outputs written to: {OUTPUT_DIR}")
    for item in checks:
        print(("PASS" if item["passed"] else "FAIL"), "-", item["check"], "|", item["detail"])
    print(f"{passed}/{len(checks)} checks passed")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())

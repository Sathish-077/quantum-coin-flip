"""Run the quantum circuits on the Qiskit Aer simulator.

Every number shown by the app comes from ``run_circuit`` in this module.
Qiskit Aer is an ideal simulator: it samples measurement outcomes from the
probabilities of the quantum state. It is not real quantum hardware.
"""

from __future__ import annotations

from .qthread import on_qiskit_thread

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

from . import analysis
from .circuits import (
    build_coin_circuit,
    build_dice_circuit,
    build_random_bits_circuit,
)

SIMULATOR_LABEL = "Qiskit Aer Simulator"
MAX_SHOTS = 50_000          # Guard against very slow or accidental huge runs.
MAX_RANDOM_NUMBERS = 100    # One circuit shot is needed for each number.
MAX_DICE_ROLLS = 5_000      # Rejection sampling needs a few shots per roll.
DICE_MAX_BATCHES = 200      # Stop safely if almost every shot were rejected.


def _validate_seed(seed):
    """Accept None (fresh randomness) or a whole number seed for repeat runs."""
    if seed is None:
        return None
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("The seed must be a whole number or None.")
    if seed < 0 or seed >= 2 ** 31:
        raise ValueError("The seed must be between 0 and 2147483647.")
    return seed


def validate_shots(shots) -> int:
    """Check that the shot count is a whole number in the allowed range."""
    if isinstance(shots, bool) or not isinstance(shots, int):
        raise ValueError("The number of shots must be a whole number.")
    if shots < 1:
        raise ValueError("The number of shots must be at least 1.")
    if shots > MAX_SHOTS:
        raise ValueError(f"The number of shots must be {MAX_SHOTS} or fewer.")
    return shots


@on_qiskit_thread
def run_circuit(circuit: QuantumCircuit, shots: int = 1024, seed=None) -> dict:
    """Run ``circuit`` on the Qiskit Aer simulator and return measurement counts.

    Parameters
    ----------
    circuit:
        A Qiskit ``QuantumCircuit`` that contains measurements.
    shots:
        How many times the circuit is repeated and measured.
    seed:
        Optional integer passed to Aer as ``seed_simulator``. Use it only
        when a run must be repeatable. The dashboard leaves it as None, so
        every click is a fresh simulator run.

    Returns
    -------
    dict
        Measurement counts, for example ``{"0": 504, "1": 496}``. Keys are
        bitstrings. For 3 qubits, the leftmost character is qubit 2 and the
        rightmost character is qubit 0 (Qiskit's little-endian convention).
    """
    shots = validate_shots(shots)
    seed = _validate_seed(seed)
    if not isinstance(circuit, QuantumCircuit):
        raise TypeError("circuit must be a Qiskit QuantumCircuit.")

    simulator = AerSimulator() if seed is None else AerSimulator(seed_simulator=seed)
    compiled_circuit = transpile(circuit, simulator)
    job = simulator.run(compiled_circuit, shots=shots)
    result = job.result()
    counts = result.get_counts()
    return {str(bitstring): int(count) for bitstring, count in counts.items()}


def flip_coin(seed=None) -> dict:
    """Feature 1: run the 1-qubit coin circuit for one shot and return the result."""
    counts = run_circuit(build_coin_circuit(), shots=1, seed=seed)
    bit = next(iter(counts))  # Exactly one outcome exists after one shot.
    return analysis.describe_single_flip(bit)


def generate_random_numbers(num_qubits: int, count: int = 10, seed=None) -> dict:
    """Feature 3: generate ``count`` random numbers, each from one n-qubit shot.

    Each number is a fresh run of the ``num_qubits``-qubit circuit with one
    shot. One shot measures every qubit once and gives one bitstring.
    """
    if isinstance(count, bool) or not isinstance(count, int) or count < 1:
        raise ValueError("The number of random numbers must be a whole number of 1 or more.")
    if count > MAX_RANDOM_NUMBERS:
        raise ValueError(f"The number of random numbers must be {MAX_RANDOM_NUMBERS} or fewer.")
    seed = _validate_seed(seed)
    circuit = build_random_bits_circuit(num_qubits)  # Also validates num_qubits.

    numbers = []
    for index in range(count):
        shot_seed = None if seed is None else seed + index
        counts = run_circuit(circuit, shots=1, seed=shot_seed)
        bitstring = next(iter(counts))
        numbers.append(
            {"bits": bitstring, "decimal": analysis.bitstring_to_int(bitstring)}
        )

    return {
        "num_qubits": num_qubits,
        "numbers": numbers,
        "possible_values": 2 ** num_qubits,
        "max_value": 2 ** num_qubits - 1,
        "shots": count,
    }


def simulate_dice_rolls(num_rolls: int, seed=None, max_batches: int = DICE_MAX_BATCHES) -> dict:
    """Feature 4: roll a quantum die ``num_rolls`` times with rejection sampling.

    Each batch is one run of the 3-qubit dice circuit. In a batch of ``N``
    shots, every shot that measures 0 to 5 becomes a valid roll (face = value
    + 1). Shots that measure 6 or 7 are rejected. If some rolls are still
    missing, the simulator rolls again for the remaining amount.
    """
    if isinstance(num_rolls, bool) or not isinstance(num_rolls, int) or num_rolls < 1:
        raise ValueError("The number of dice rolls must be a whole number of 1 or more.")
    if num_rolls > MAX_DICE_ROLLS:
        raise ValueError(f"The number of dice rolls must be {MAX_DICE_ROLLS} or fewer.")
    seed = _validate_seed(seed)

    circuit = build_dice_circuit()
    accepted_rolls: list[int] = []
    raw_counts: dict[str, int] = {}
    rounds = 0

    while len(accepted_rolls) < num_rolls and rounds < max_batches:
        remaining = num_rolls - len(accepted_rolls)
        batch_seed = None if seed is None else seed + rounds
        counts = run_circuit(circuit, shots=remaining, seed=batch_seed)
        for bitstring, count in counts.items():
            raw_counts[bitstring] = raw_counts.get(bitstring, 0) + int(count)
        valid_rolls, _rejected = analysis.split_dice_bitstrings(counts)
        accepted_rolls.extend(valid_rolls)
        rounds += 1

    return {
        "rolls": accepted_rolls,
        "rolls_requested": num_rolls,
        "rolls_completed": len(accepted_rolls),
        "raw_counts": raw_counts,
        "shots_used": sum(raw_counts.values()),
        "rounds": rounds,
        "completed": len(accepted_rolls) == num_rolls,
    }

"""Quantum circuit builders for the Quantum Coin Flip project.

Every function in this module returns a real Qiskit ``QuantumCircuit``.
No classical random number generator is used anywhere in this project.

Qiskit convention used below
----------------------------
* Qubits start in the state |0>.
* A Hadamard gate ``H`` maps |0> to (|0> + |1>) / sqrt(2), an equal
  superposition of 0 and 1.
* A measurement reads the qubit and stores the result (0 or 1) in a
  classical bit.
"""

from __future__ import annotations

from .qthread import on_qiskit_thread

from qiskit import QuantumCircuit

# ---------------------------------------------------------------------------
# Project-wide constants (shared by the simulator, the dashboard and tests)
# ---------------------------------------------------------------------------
COIN_QUBITS = 1          # A coin flip needs one qubit.
DICE_QUBITS = 3          # 3 qubits give 2**3 = 8 equally likely bitstrings.
DICE_FACES = 6           # A standard die has faces 1 to 6.
MIN_QUBITS = 1           # Smallest number of qubits for the QRNG feature.
MAX_QUBITS = 16          # Kept small so the simulator stays fast and clear.
SHOT_OPTIONS = (10, 100, 500, 1000)  # Shot counts offered for multiple flips.


def validate_qubit_count(num_qubits: int) -> int:
    """Check that ``num_qubits`` is a whole number in the allowed range."""
    if isinstance(num_qubits, bool) or not isinstance(num_qubits, int):
        raise ValueError("The number of qubits must be a whole number.")
    if num_qubits < MIN_QUBITS or num_qubits > MAX_QUBITS:
        raise ValueError(
            f"The number of qubits must be between {MIN_QUBITS} and {MAX_QUBITS}."
        )
    return num_qubits


@on_qiskit_thread
def build_coin_circuit() -> QuantumCircuit:
    """Build the 1-qubit quantum coin: H gate, then measurement.

    Returns
    -------
    QuantumCircuit
        One qubit (q_0) and one classical bit (c_0). The Hadamard gate puts
        the qubit into an equal superposition. The measurement then gives
        0 ("HEADS") or 1 ("TAILS"), each with probability 50% on an ideal
        simulator.
    """
    circuit = QuantumCircuit(COIN_QUBITS, 1, name="quantum_coin_flip")
    circuit.h(0)              # Equal superposition: (|0> + |1>) / sqrt(2)
    circuit.barrier()         # Visual separator only; it does not change the state
    circuit.measure(0, 0)     # Collapse the qubit into classical bit 0
    return circuit


@on_qiskit_thread
def build_random_bits_circuit(num_qubits: int) -> QuantumCircuit:
    """Build an ``num_qubits``-qubit random bit generator.

    Each qubit gets its own Hadamard gate, so every measured bitstring of
    length ``num_qubits`` is equally likely (probability 1 / 2**num_qubits).
    """
    num_qubits = validate_qubit_count(num_qubits)
    circuit = QuantumCircuit(num_qubits, num_qubits, name=f"qrng_{num_qubits}qubits")
    for qubit in range(num_qubits):
        circuit.h(qubit)
    circuit.barrier()
    for qubit in range(num_qubits):
        circuit.measure(qubit, qubit)
    return circuit


@on_qiskit_thread
def build_dice_circuit() -> QuantumCircuit:
    """Build the 3-qubit quantum dice circuit.

    Three qubits in equal superposition give 8 equally likely bitstrings
    (000 to 111). The conversion to dice faces 1 to 6 is done in
    ``qrng.analysis`` with rejection sampling (values 6 and 7 are re-rolled).
    """
    circuit = QuantumCircuit(DICE_QUBITS, DICE_QUBITS, name="quantum_dice")
    for qubit in range(DICE_QUBITS):
        circuit.h(qubit)
    circuit.barrier()
    for qubit in range(DICE_QUBITS):
        circuit.measure(qubit, qubit)
    return circuit

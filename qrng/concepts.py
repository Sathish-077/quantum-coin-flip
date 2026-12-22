"""Beginner-friendly explanations of the quantum computing concepts used."""

from __future__ import annotations

# The nine core concepts required by the project brief.
CORE_CONCEPTS = [
    {
        "icon": "⚛️",
        "term": "1 · Qubit",
        "short": "A quantum bit: the basic unit of quantum information.",
        "detail": (
            "A classical bit is always 0 or 1. A qubit can be in state |0>, state |1>, "
            "or a blend of both at the same time. In this project, every circuit starts "
            "with its qubits in the state |0>. The qubits are drawn as horizontal wires "
            "in the circuit diagram (q_0, q_1, ...)."
        ),
        "formula": "|ψ⟩ = α|0⟩ + β|1⟩",
    },
    {
        "icon": "🔢",
        "term": "2 · Classical Bit",
        "short": "An ordinary bit that stores a measured 0 or 1.",
        "detail": (
            "A qubit's state is delicate and hard to read. When we measure a qubit, the "
            "result is copied into a classical bit, which is just 0 or 1. In Qiskit, "
            "classical bits are created with the circuit (for example QuantumCircuit(1, 1) "
            "has one qubit and one classical bit) and drawn as a double line labelled c."
        ),
        "formula": "c = 0 or 1",
    },
    {
        "icon": "🌊",
        "term": "3 · Superposition",
        "short": "A qubit state that holds a share of both 0 and 1.",
        "detail": (
            "Superposition means the qubit is in a combined state of |0> and |1> before "
            "it is measured. The numbers α and β are amplitudes. The chance of measuring "
            "0 is |α|² and the chance of measuring 1 is |β|². For a fair coin both "
            "chances are 1/2, so α = β = 1/√2. Superposition is what makes the outcome "
            "unpredictable."
        ),
        "formula": "P(0) = |α|² = 0.5   ·   P(1) = |β|² = 0.5",
    },
    {
        "icon": "🪙",
        "term": "4 · Hadamard Gate (H)",
        "short": "The gate that turns |0> into an equal 50/50 superposition.",
        "detail": (
            "The Hadamard gate is the 'coin-flipping' gate of this project. It maps "
            "|0> to (|0> + |1>)/√2 and |1> to (|0> − |1>)/√2. Applying H once to a qubit "
            "in |0> gives a 50% chance of 0 and a 50% chance of 1 when measured. Applying "
            "H twice in a row brings the qubit back to where it started."
        ),
        "formula": "H|0⟩ = (|0⟩ + |1⟩) / √2",
    },
    {
        "icon": "📏",
        "term": "5 · Quantum Measurement",
        "short": "Reading a qubit gives one classical result: 0 or 1.",
        "detail": (
            "In Qiskit, measure(qubit, classical_bit) adds a measurement to the circuit "
            "and is drawn as a small meter symbol. The qubit does not give a fraction "
            "such as 0.5 — it gives exactly 0 or exactly 1. The probabilities only "
            "describe how often each result appears over many repeated runs (shots). "
            "In Qiskit, the rightmost character of a bitstring belongs to qubit 0."
        ),
        "formula": "outcome = 0 with P(0)   ·   1 with P(1)",
    },
    {
        "icon": "💥",
        "term": "6 · Measurement Collapse",
        "short": "Measuring ends the superposition and leaves one definite value.",
        "detail": (
            "Before measurement the qubit is in a superposition. At the moment of "
            "measurement, the state collapses to |0> or |1>, matching the result that "
            "was read. The 'blend' is gone. If you measured the same qubit again "
            "without applying a new H gate, you would get the same bit again. That is "
            "why the coin circuit applies a fresh H gate for every new flip."
        ),
        "formula": "α|0⟩ + β|1⟩  →  |0⟩ or |1⟩",
    },
    {
        "icon": "💻",
        "term": "7 · Quantum Simulator",
        "short": "Software that imitates an ideal quantum computer on a normal computer.",
        "detail": (
            "Real quantum computers are scarce and noisy. A simulator keeps the full "
            "quantum state in ordinary memory and calculates exact measurement "
            "probabilities. This project uses the Qiskit Aer simulator (AerSimulator). "
            "It behaves like a perfect, noise-free quantum computer. All results in this "
            "app come from Aer, not from real quantum hardware."
        ),
        "formula": "Qiskit circuit → transpile → AerSimulator → counts",
    },
    {
        "icon": "🔁",
        "term": "8 · Shots",
        "short": "The number of times the circuit is repeated and measured.",
        "detail": (
            "One shot gives one measurement result for each qubit. Because a single "
            "shot of a fair coin is random, we repeat the circuit many times and count "
            "the results. With 10 shots the split can look uneven. With 1000 shots the "
            "counts usually sit close to 50% / 50%. In Qiskit, the shot count is passed "
            "to simulator.run(circuit, shots=...)."
        ),
        "formula": "counts = {outcome: number of shots that gave it}",
    },
    {
        "icon": "📊",
        "term": "9 · Probability Distribution",
        "short": "How the total shots are shared across all possible outcomes.",
        "detail": (
            "A probability distribution lists each possible outcome and its chance. "
            "For the quantum coin the ideal distribution is 0 → 50% and 1 → 50%. For "
            "the 3-qubit dice it is 12.5% for each of the 8 bitstrings (before "
            "rejection). Real runs are samples, so they are close to the ideal "
            "distribution, not exactly equal to it. More shots usually mean a closer match."
        ),
        "formula": "P(0) + P(1) = 1",
    },
]

# Extra terms that help when reading the code and the results.
EXTRA_CONCEPTS = [
    {
        "term": "Bitstring and decimal conversion",
        "detail": (
            "A bitstring is a row of measured bits such as '1010'. To get its decimal "
            "value, read it as a base-2 number: 1×8 + 0×4 + 1×2 + 0×1 = 10. In Python "
            "this is int('1010', 2). With n qubits there are 2^n bitstrings, so the "
            "decimal values run from 0 to 2^n − 1. Qiskit prints the bitstring with "
            "qubit 0 on the right (little-endian order)."
        ),
    },
    {
        "term": "Uniform distribution",
        "detail": (
            "A uniform distribution gives every possible outcome the same chance. The "
            "quantum coin is uniform over {0, 1}. An n-qubit QRNG circuit is uniform "
            "over all 2^n bitstrings. The quantum dice circuit is uniform over 0 to 7; "
            "after rejection sampling the faces 1 to 6 are uniform as well."
        ),
    },
    {
        "term": "Rejection sampling (used by the quantum dice)",
        "detail": (
            "Three qubits give 8 outcomes (0 to 7), but a die has only 6 faces. A simple "
            "remainder trick (value % 6) would make faces 1 and 2 twice as likely as the "
            "others. Instead, outcomes 0 to 5 become faces 1 to 6, and outcomes 6 and 7 "
            "are thrown away and rolled again. Each face then has the same 1/6 chance. "
            "About 25% of shots are rejected, so extra shots are needed."
        ),
    },
    {
        "term": "Barrier",
        "detail": (
            "circuit.barrier() draws a vertical divider in the circuit diagram. It "
            "keeps gates grouped for readability and tells the transpiler not to move "
            "gates across that line. It does not change the quantum state."
        ),
    },
    {
        "term": "Transpile",
        "detail": (
            "transpile(circuit, simulator) translates the circuit into the exact set of "
            "operations the chosen backend understands. For the Aer simulator this is a "
            "light step, but it is good practice because real backends need it too."
        ),
    },
    {
        "term": "Simulator output is not hardware output",
        "detail": (
            "Qiskit Aer samples from the ideal probabilities of the circuit. A real "
            "quantum computer adds gate errors, readout errors and slight biases. Real "
            "hardware results would not be exactly 50/50. This project reports only "
            "simulator results and never presents them as real quantum hardware data."
        ),
    },
]

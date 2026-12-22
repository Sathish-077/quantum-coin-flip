# Quantum Coin Flip – Quantum Random Bit Generator (QRNG)

**Project Documentation**

| Item | Detail |
|---|---|
| Project title | Quantum Coin Flip – Quantum Random Bit Generator (QRNG) |
| Project level | Beginner |
| Domain | Quantum Computing |
| Programming language | Python 3.10+ (tested on Python 3.12.3) |
| Quantum framework | Qiskit 2.6.3 |
| Simulator | Qiskit Aer 0.18.4 (`AerSimulator`, ideal and noise-free) |
| User interface | Streamlit 1.69.0 |
| Visualization | Matplotlib 3.11.2 |
| Evidence | `outputs/` (recorded simulator runs) and `docs/screenshots/` (live app) |
| Date of recorded results | 22 December 2026 |

> **Scope and honesty statement.** Every measurement count, chart, decimal
> number and dice face in this project is produced by real Qiskit circuits run
> on the Qiskit Aer simulator. Qiskit Aer is an ideal simulator; it is **not**
> real quantum hardware. This project does not use Python's `random` module to
> create outcomes, and it never presents simulator results as hardware data.

---

## 1. Abstract

Classical computers generate "random" numbers with deterministic formulas.
Given the same starting state (seed), they produce the same sequence again.
This project shows a different source of randomness: a qubit in **superposition**.
A single **Hadamard (H) gate** maps the qubit state |0⟩ to
(|0⟩ + |1⟩)/√2, so a measurement returns 0 or 1 with equal probability.
Measuring the qubit collapses the superposition into one definite classical bit.

The project turns this idea into an interactive Streamlit dashboard with five
features: a single quantum coin flip, multiple flips (10, 100, 500 and 1000
shots), a multi-qubit random number generator, a 3-qubit quantum dice
simulator, and a results page with bar charts, percentage distribution, counts
tables, circuit diagrams and plain-language explanations. All circuits are
built with Qiskit and executed on the Qiskit Aer simulator.

---

## 2. Problem statement and objective

**Problem.** A traditional coin flip or random number generator built with
classical code is deterministic. It only looks random. The goal is to show,
with working code, how a quantum circuit produces random bits from quantum
mechanics: superposition, the Hadamard gate and measurement collapse.

**Objectives.**

1. Build a 1-qubit, 1-classical-bit circuit with an H gate and a measurement.
2. Execute it on a simulator and show HEADS (0) or TAILS (1).
3. Repeat the circuit for 10, 100, 500 and 1000 shots and show counts and
   percentages.
4. Generate multi-bit random strings with several qubits and convert them to
   decimal numbers.
5. Build a fair 3-qubit quantum dice (faces 1–6) with a correct mapping.
6. Visualize results: counts bar chart, percentage chart, counts table, circuit
   diagram and an explanation.
7. Explain the quantum concepts in beginner-friendly words.
8. Validate the implementation with tests and real recorded outputs.

---

## 3. Quantum computing concepts used

The dashboard has a **Quantum Concepts** page (`qrng/concepts.py`) that explains
these ideas; the table below shows where each idea appears in the code.

| # | Concept | Simple meaning | Formula / rule | Where it is used |
|---|---|---|---|---|
| 1 | Qubit | The basic unit of quantum information; starts in \|0⟩ | \|ψ⟩ = α\|0⟩ + β\|1⟩ | `QuantumCircuit(1, 1)` in `circuits.py` |
| 2 | Classical bit | An ordinary 0 or 1 that stores a measured result | c = 0 or 1 | `measure(0, 0)` writes into c |
| 3 | Superposition | A blended state with a share of \|0⟩ and \|1⟩ | P(0) = \|α\|², P(1) = \|β\|² | `h(0)` on every coin; `h(q)` on all qubits for QRNG and dice |
| 4 | Hadamard gate (H) | The "coin-flipping" gate that creates an equal 50/50 superposition | H\|0⟩ = (\|0⟩ + \|1⟩)/√2 | First operation in every circuit |
| 5 | Quantum measurement | Reading a qubit gives exactly 0 or exactly 1 | outcome 0 with P(0), 1 with P(1) | `measure(q, c)` and the meter symbol |
| 6 | Measurement collapse | Measuring ends the superposition; the qubit becomes one value | α\|0⟩ + β\|1⟩ → \|0⟩ or \|1⟩ | A fresh circuit and a fresh H gate are used for every new flip |
| 7 | Quantum simulator | Software that imitates an ideal quantum computer | Qiskit circuit → transpile → `AerSimulator` → counts | `qrng/simulator.py` (`run_circuit`) |
| 8 | Shots | How many times the circuit is repeated and measured | counts = {outcome: number of shots} | `shots=10/100/500/1000` in Multiple Flips; 1 shot per random number; extra shots for dice rejection |
| 9 | Probability distribution | How the shots are shared across outcomes | P(0) + P(1) = 1 | Percentage chart and `analysis.counts_to_percentages` |

Extra terms explained on the same page: bitstring and decimal conversion
(`int(bits, 2)`), uniform distribution, rejection sampling, barrier, transpile,
and the difference between simulator output and hardware output.

Qiskit convention: in a printed bitstring the **rightmost character belongs to
qubit 0** (little-endian). For example, `"1011"` means qubit 3 = 1, qubit 2 = 0,
qubit 1 = 1, qubit 0 = 1, and its decimal value is 11.

---

## 4. Tools and technologies

| Tool | Version tested | Role in the project |
|---|---|---|
| Python | 3.12.3 | Language runtime (project requires 3.10+) |
| Qiskit | 2.6.3 | `QuantumCircuit`, `transpile`, Matplotlib/Text circuit drawing |
| Qiskit Aer | 0.18.4 | `AerSimulator` executes the circuits and returns measurement counts |
| NumPy | 2.5.5 | Mean of generated random numbers in the QRNG explanation |
| Matplotlib | 3.11.2 | Custom dark-theme bar charts; circuit diagram figures |
| Streamlit | 1.69.0 | Interactive dashboard, sidebar navigation, widgets, session state |
| pylatexenc | 2.11 | Required by Qiskit's Matplotlib circuit drawer |

`requirements.txt` pins these exact versions. They were installed into a fresh
virtual environment with `pip install -r requirements.txt` and used for all
recorded outputs, tests and screenshots.

---

## 5. Architecture and module design

The project separates quantum logic from UI code so each part is easy to read
and easy to explain.

```
                    ┌──────────────────────────────┐
                    │        app.py (Streamlit)    │
                    │  7 pages · sidebar · session │
                    └───────┬──────────────┬───────┘
                            │              │
              user action   │              │  HTML/CSS cards, coin animation
                            ▼              ▼
                 ┌──────────────────┐   ┌──────────────────┐
                 │ simulator.py     │   │ components.py    │
                 │ flip_coin        │   └──────────────────┘
                 │ run_circuit      │
                 │ generate_numbers │
                 │ simulate_dice    │
                 └───┬─────────┬────┘
                     │         │
          builds     ▼         ▼   returns counts
        ┌────────────────┐   ┌──────────────────┐
        │ circuits.py    │   │ Qiskit Aer       │
        │ build_*_circuit│──▶│ AerSimulator     │
        └────────────────┘   └────────┬─────────┘
                                      │ counts {"0": 522, "1": 478}
                     ┌────────────────┴──────────────┐
                     ▼                               ▼
          ┌────────────────────┐          ┌────────────────────┐
          │ analysis.py        │          │ visuals.py         │
          │ percentages,       │          │ bar charts,        │
          │ decimals, faces,   │          │ percentage charts, │
          │ explanation text   │          │ circuit drawings   │
          └────────────────────┘          └────────────────────┘
```

| File | Responsibility |
|---|---|
| `qrng/circuits.py` | Builds real Qiskit circuits and validates the qubit count. Constants: shot options, dice size, qubit limits. |
| `qrng/simulator.py` | Runs circuits on `AerSimulator`. Validates shots, seeds and limits. Implements single flip, random numbers (one shot per number) and dice batches with rejection sampling. |
| `qrng/analysis.py` | Pure arithmetic and text: zero-filled counts, percentages, `int(bits, 2)`, dice mapping (0–5 → faces 1–6, reject 6 and 7), summaries and explanations. It never generates random numbers. |
| `qrng/visuals.py` | Matplotlib figures: `plot_counts`, `plot_distribution`, `draw_circuit`, `circuit_text`. Dark palette shared with the dashboard. |
| `qrng/concepts.py` | Text for the 9 core concepts and 6 extra terms. |
| `qrng/components.py` | HTML/CSS strings: stylesheet, hero, metric cards, callouts, 3D coin animation, dice cards, number spotlight. |
| `app.py` | Streamlit entry point. Sidebar navigation, seven pages, session state, controls, error handling and wiring of all modules. |
| `scripts/generate_outputs.py` | Runs every feature, saves charts, text circuit diagrams, `results.json` and `validation_report.txt`; checks 24 conditions. |
| `tests/test_qrng.py` | 40 automated tests with `unittest`. |

---

## 6. Circuit design

### 6.1 Quantum coin circuit (Features 1 and 2)

```python
circuit = QuantumCircuit(COIN_QUBITS, 1, name="quantum_coin_flip")
circuit.h(0)              # Equal superposition: (|0> + |1>) / sqrt(2)
circuit.barrier()         # Visual separator only; it does not change the state
circuit.measure(0, 0)     # Collapse the qubit into classical bit 0
```

![Quantum coin circuit drawn by Qiskit](../outputs/coin_circuit.png)

Text diagram (`outputs/coin_circuit.txt`):

```text
     ┌───┐ ░ ┌─┐
  q: ┤ H ├─░─┤M├
     └───┘ ░ └╥┘
c: 1/═════════╩═
              0
```

Step by step:

1. The qubit `q` starts in |0⟩.
2. The H gate changes it to (|0⟩ + |1⟩)/√2. The amplitudes are α = β = 1/√2,
   so P(0) = |α|² = 0.5 and P(1) = |β|² = 0.5.
3. The barrier is only a visual separator in the diagram.
4. The measurement collapses the state and stores the result in classical bit
   `c`. The measurement and the classical bit are not part of a "closed"
   quantum evolution; the outcome is a classical 0 or 1.

Testing with the statevector (before measurement) confirms the ideal
probabilities: `test_coin_circuit_before_measurement_is_equal_superposition`
checks P(0) = P(1) = 0.5 to 9 decimal places.

### 6.2 Random number generator circuit (Feature 3)

For `n` qubits the circuit applies one H gate to every qubit and measures every
qubit into its own classical bit (`build_random_bits_circuit(n)`):

```python
for qubit in range(num_qubits):
    circuit.h(qubit)
circuit.barrier()
for qubit in range(num_qubits):
    circuit.measure(qubit, qubit)
```

State: (|00…0⟩ + … + |11…1⟩)/√(2^n), so all 2^n bitstrings are equally likely
(probability 1/2^n each). The 8-qubit circuit used in the recorded run is
below; the 1-qubit limit is 16 qubits in the UI.

![8-qubit QRNG circuit](../outputs/qrng_8qubit_circuit.png)

The test `test_random_bits_circuit_is_uniform_for_three_qubits` verifies that
the 3-qubit version gives probability 0.125 for each of the eight bitstrings.

### 6.3 Quantum dice circuit (Feature 4)

```python
circuit = QuantumCircuit(DICE_QUBITS, DICE_QUBITS, name="quantum_dice")  # 3 qubits, 3 classical bits
for qubit in range(DICE_QUBITS):
    circuit.h(qubit)
circuit.barrier()
for qubit in range(DICE_QUBITS):
    circuit.measure(qubit, qubit)
```

![Quantum dice circuit](../outputs/dice_circuit.png)

Text diagram (`outputs/dice_circuit.txt`):

```text
     ┌───┐ ░ ┌─┐
q_0: ┤ H ├─░─┤M├──────
     ├───┤ ░ └╥┘┌─┐
q_1: ┤ H ├─░──╫─┤M├───
     ├───┤ ░  ║ └╥┘┌─┐
q_2: ┤ H ├─░──╫──╫─┤M├
     └───┘ ░  ║  ║ └╥┘
c: 3/═════════╩══╩══╩═
              0  1  2
```

**Why rejection sampling?** The three qubits produce 8 equally likely
bitstrings, which read as decimal values 0 to 7. A die has only 6 faces.

| Measured bits | Decimal | Action |
|---|---|---|
| `000` | 0 | face 1 |
| `001` | 1 | face 2 |
| `010` | 2 | face 3 |
| `011` | 3 | face 4 |
| `100` | 4 | face 5 |
| `101` | 5 | face 6 |
| `110` | 6 | rejected → roll again |
| `111` | 7 | rejected → roll again |

The simpler formula `value % 6 + 1` would map both 0 and 6 to face 1, and both
1 and 7 to face 2. Faces 1 and 2 would then appear 2/8 of the time and the
other faces 1/8 of the time. That die is unfair. Rejecting 6 and 7 instead
leaves each face with probability (1/8) / (6/8) = 1/6. On an ideal simulator
2 of 8 outcomes are rejected, so the expected rejection rate is 25%.

`simulate_dice_rolls` runs the circuit in batches. If `k` valid rolls are still
missing, it runs `k` shots; every valid shot is kept and rejected shots are
simply not used. It repeats until all requested rolls are collected, with a
safety limit (`DICE_MAX_BATCHES = 200`) so it can never loop forever.

---

## 7. Implementation walkthrough

### 7.1 Running a circuit on Qiskit Aer (`qrng/simulator.py`)

```python
def run_circuit(circuit: QuantumCircuit, shots: int = 1024, seed=None) -> dict:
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
```

- `AerSimulator()` creates the simulator. With `seed=None` every call samples
  fresh outcomes, which is what the dashboard uses.
- `transpile(circuit, simulator)` translates the circuit for the backend.
- `simulator.run(..., shots=shots)` repeats the circuit `shots` times and
  returns a job; `job.result().get_counts()` returns a dictionary such as
  `{"0": 522, "1": 478}`.
- `validate_shots` rejects 0, negative, fractional, boolean, text or too large
  values with a `ValueError` that the dashboard shows as a red error box.

### 7.2 Feature 1 – Quantum Coin Flip

`simulator.flip_coin()` runs `build_coin_circuit()` for **one shot** and returns
`{"bit": "0", "outcome": "HEADS", "shots": 1, "counts": {"0": 1}}`. The page
shows:

- a 3D coin that flips with a CSS animation and lands on **HEADS** (gold) or
  **TAILS** (violet), with the measured bit;
- the circuit diagram that ran (drawn live by Qiskit);
- a "Why is this random?" explanation and, after the flip, three metric cards
  (outcome, measured bit, shots) plus a "What happened" explanation.

Each click builds the circuit and runs a new shot. A unique animation key
re-creates the keyframes, so the flip animation plays again for every result.

### 7.3 Feature 2 – Multiple Coin Flips

The user picks one of 10, 100, 500 or 1000 shots. The page runs the same
1-qubit circuit with `shots=N` and shows:

- total shots, HEADS count with percentage and TAILS count with percentage;
- a **counts bar chart** with the ideal 50% line (N/2 shots);
- a **percentage distribution chart** with the ideal 50% line;
- a **counts table** (outcome, measured bit, count, percentage) built from the
  same `summary["counts"]` dictionary as the charts, so table and charts always
  agree;
- the circuit diagram;
- an automatic explanation written from the actual counts, for example:
  "In 1000 shots, HEADS (0) came up 522 times (52.20%) and TAILS (1) came up
  478 times (47.80%). This is close to the ideal 50% / 50% split. The bigger
  share is 2.20 percentage points away from 50%…"

`analysis.coin_summary` zero-fills missing outcomes, so with 10 shots a missing
side is shown as 0 (0.00%) and the explanation adds a hint to try 500 or 1000
shots.

### 7.4 Feature 3 – Quantum Random Number Generator

The user chooses the number of qubits (1–16, default 8) and how many numbers
(1, 5, 10, 20 or 50). `generate_random_numbers` builds the n-qubit circuit once
and runs **one shot per number**:

```python
for index in range(count):
    shot_seed = None if seed is None else seed + index
    counts = run_circuit(circuit, shots=1, seed=shot_seed)
    bitstring = next(iter(counts))
    numbers.append({"bits": bitstring, "decimal": analysis.bitstring_to_int(bitstring)})
```

The page shows the first number in a "binary → decimal" spotlight card, a
table of all numbers, four metric cards (qubits, bits per number, possible
values 2^n, largest value 2^n − 1), a bar chart of 0/1 balance over all
generated bits, the explanation (range, average, ideal average) and a
collapsible circuit diagram.

### 7.5 Feature 4 – Quantum Dice

The user chooses 1, 6, 12, 60, 120 or 600 rolls. The page shows the latest
roll in a large die card, a strip of the last (up to 24) rolls, and four metric
cards: valid rolls, simulator shots, rejected shots, rejection rate. Four tabs
show:

1. **Face counts** bar chart with the ideal 1/6 line;
2. **Face distribution (%)** bar chart with the ideal 16.67% line;
3. **Raw 3-qubit outcomes** chart of all eight bitstrings and their decimal
   values; rejected outcomes `110` (6) and `111` (7) are pink;
4. **Circuit diagram**.

A face table (face, count, percentage), the explanation with the real batch and
rejection numbers, and the mapping rules complete the page.

### 7.6 Feature 5 – Results & Visualization

The **Results & Visualization** page collects the latest result of every
feature run in the current browser session: the full multiple-flip section
(metrics, bar chart, percentage chart, counts table, circuit, explanation), the
single coin flip, the random number generator and the quantum dice, followed by
a **session run history** table (time, feature, short run summary). If nothing
has been run yet, it shows a clear empty-state card.

`scripts/generate_outputs.py` saves the same kinds of charts as PNG files into
`outputs/`, so they can be used directly in the report and slides.

### 7.7 Error handling

- `circuits.validate_qubit_count`: whole number between 1 and 16, rejects
  booleans and text.
- `simulator.validate_shots`: whole number between 1 and 50,000.
- `simulator._validate_seed`: `None` or whole number in the 32-bit range.
- `simulator.generate_random_numbers`: count between 1 and 100.
- `simulator.simulate_dice_rolls`: rolls between 1 and 5,000.
- `analysis.bitstring_to_int`, `split_dice_bitstrings`, `count_dice_faces`,
  `outcome_label`: reject malformed data.
- `app.py` wraps every simulation call in `try/except` and shows
  `st.error("The quantum simulation could not run: …")` instead of crashing.

### 7.8 User interface

- Dark "midnight" theme defined in `.streamlit/config.toml` and
  `qrng/components.py` (deep navy background, cyan/violet/gold accents,
  rounded cards, soft shadows).
- Sidebar with brand mark, seven navigation pills and an honesty note that all
  results come from the ideal simulator.
- Gradient hero header, feature cards, numbered step cards, metric cards with
  coloured accent bars, callout boxes and section labels.
- Coin flip animation and coloured HEADS/TAILS badge.
- Responsive layout: Streamlit columns stack on mobile; the sidebar becomes a
  drawer; typography uses `clamp()` sizes.

---

## 8. Results and analysis

Two sets of actual results are presented:

1. **Recorded run** (`outputs/`, produced by `python scripts/generate_outputs.py`
   on 22 December 2026 at 11:45:55). Fixed Aer seeds (`2026 + offset`) make this
   evidence reproducible. Charts in this section come from this run.
2. **Live app session** (`docs/screenshots/`, captured from the running
   dashboard on 22 December 2026 at about 11:46). The app uses no seed, so these
   are fresh random shots with different numbers.

### 8.1 Single quantum coin flip

| Item | Result |
|---|---|
| Recorded flip (seed 2026) | **HEADS (bit 0)** |
| 12 fresh unseeded flips | TAILS, HEADS, HEADS, HEADS, TAILS, HEADS, HEADS, TAILS, TAILS, HEADS, HEADS, TAILS (8 HEADS, 4 TAILS) |

Both outcomes occur, and the unseeded flips differ from each other. This is the
expected behaviour of a circuit in equal superposition.

### 8.2 Multiple coin flips (recorded seeds)

| Shots | HEADS (0) | TAILS (1) | HEADS % | TAILS % | Gap from 50% | Both outcomes? |
|---:|---:|---:|---:|---:|---:|:---:|
| 10 | 4 | 6 | 40.00% | 60.00% | 10.00 pp | yes |
| 100 | 55 | 45 | 55.00% | 45.00% | 5.00 pp | yes |
| 500 | 246 | 254 | 49.20% | 50.80% | 0.80 pp | yes |
| 1000 | 522 | 478 | 52.20% | 47.80% | 2.20 pp | yes |
| 10000 (extra check) | 5012 | 4988 | 50.12% | 49.88% | 0.12 pp | yes |

For every run, HEADS + TAILS equals the shot count and the percentages add up
to 100%. Both 0 and 1 appear in every run; at 100 shots and above this is
checked automatically.

![Coin counts for 1000 shots](../outputs/coin_1000_counts.png)

![Coin percentage distribution for 1000 shots](../outputs/coin_1000_percentages.png)

![Coin counts for 10,000 shots](../outputs/coin_10000_counts.png)

**Analysis.**

- With only 10 shots the split is 40% / 60%. This is 10 percentage points away
  from 50%, which is normal for a small sample. Ten fair coin tosses often give
  4–6 of one side.
- At 500 shots the split is 49.20% / 50.80% (gap 0.80 pp), and at 1000 shots it
  is 52.20% / 47.80% (gap 2.20 pp). Both are within a few percentage points of
  the ideal 50% / 50%.
- The 10,000-shot extra check gives 5012 / 4988 (50.12% / 49.88%), a gap of only
  0.12 pp. This supports the expected convergence: the *count* imbalance tends
  to grow slowly (like √N), but the *percentage* gap tends to shrink as shots
  increase.
- For a fair 50/50 coin with N shots, one standard deviation of the HEADS count
  is √N / 2. For N = 1000 that is about 15.8 shots, so a deviation of 22 shots
  (522 vs 500) is about 1.4 standard deviations, a very ordinary outcome.

### 8.3 Quantum random number generator (recorded seed, 8 qubits, 10 numbers)

| No. | Binary (8 bits) | Decimal |
|---:|:---:|---:|
| 1 | 10101010 | 170 |
| 2 | 00001001 | 9 |
| 3 | 10000101 | 133 |
| 4 | 11111011 | 251 |
| 5 | 10100000 | 160 |
| 6 | 00110001 | 49 |
| 7 | 11010100 | 212 |
| 8 | 00111010 | 58 |
| 9 | 01101111 | 111 |
| 10 | 01010111 | 87 |

- Values range from 9 to 251 inside the possible range 0 to 255 (2^8 − 1).
- Every decimal value equals `int(bits, 2)` (checked automatically).
- Bit balance over the 80 generated bits: **40 zeros (50.0%) and 40 ones
  (50.0%)**.
- Mean of the 10 values: **124.00**, compared with the ideal uniform average
  of 255 / 2 = 127.5. With only 10 samples the mean can be well away from 127.5
  (standard error about 25), so 124.0 is a normal small-sample result. More
  numbers move the mean closer to 127.5.

![QRNG bit balance over 80 bits](../outputs/qrng_bit_balance.png)

### 8.4 Quantum dice (recorded seed, 600 requested rolls)

| Item | Result |
|---|---|
| Rolls completed | 600 of 600 |
| Simulator shots used | 771 |
| Batches | 5 |
| Rejected shots | 171 (22.18%; ideal 25%) |
| Rejected detail | `110` (6) → 73 shots; `111` (7) → 98 shots |

Raw 3-qubit outcomes over the 771 shots: `000`: 93, `001`: 109, `010`: 100,
`011`: 91, `100`: 116, `101`: 91, `110`: 73, `111`: 98. The counts are spread
around the ideal 12.5% per outcome (771 / 8 ≈ 96.4 shots each).

![Quantum dice raw 3-qubit outcomes](../outputs/dice_600_raw_outcomes.png)

Final dice faces (after rejection sampling):

| Face | Count | Share | Ideal share |
|---:|---:|---:|---:|
| 1 | 93 | 15.50% | 16.67% |
| 2 | 109 | 18.17% | 16.67% |
| 3 | 100 | 16.67% | 16.67% |
| 4 | 91 | 15.17% | 16.67% |
| 5 | 116 | 19.33% | 16.67% |
| 6 | 91 | 15.17% | 16.67% |

![Quantum dice face counts](../outputs/dice_600_counts.png)

![Quantum dice face distribution](../outputs/dice_600_percentages.png)

**Analysis.**

- 771 shots − 171 rejected = 600 valid rolls, which matches the requested
  count. The rejected shots are exactly the outcomes `110` (73) and `111` (98).
- The rejection rate 171 / 771 = 22.18% is close to the ideal 25% (2 of 8
  outcomes). The number of rejected shots varies from run to run.
- Every face appears between 15.17% and 19.33%. For 600 fair rolls the standard
  deviation of a face count is √(600 × 1/6 × 5/6) ≈ 9.1 rolls, so face 5 (116,
  +16 from 100) is about 1.8 standard deviations above the ideal 100, and face
  4 / face 6 (91, −9) is about one standard deviation below. All six values are
  ordinary random fluctuations around 16.67%.
- Because rejection sampling discards 6 and 7 instead of folding them onto
  other faces, the die stays fair. A small 60-roll live run looks less even
  (see the screenshot below), which is expected with few samples.

### 8.5 Evidence from the running app (`docs/screenshots/`)

These screenshots come from a live, unseeded session of the dashboard
(1440 px desktop and 390 px mobile). Because no seed is used, the numbers differ
from the recorded run above.

#### Overview page

![Overview page](screenshots/01_overview.png)

#### Quantum Coin Flip (live result: TAILS, bit 1)

![Coin flip page](screenshots/02_quantum_coin_flip.png)

#### Multiple Flips (live result: 1000 shots → HEADS 501, TAILS 499)

![Multiple flips page](screenshots/03_multiple_flips_1000_shots.png)

Live check: 501 + 499 = 1000; 50.10% + 49.90% = 100%; the bar labels, the
percentage chart, the metric cards and the table all show the same counts
because they are built from the same `counts` dictionary. The gap from 50% is
0.10 percentage points.

#### Random Number Generator (live result: first number `11100101` = 229)

![Random number generator page](screenshots/04_random_number_generator.png)

#### Quantum Dice (live result: 60 rolls, 72 shots, 12 rejected)

![Quantum dice page](screenshots/05_quantum_dice.png)

![Quantum dice raw outcomes tab](screenshots/06_dice_raw_outcomes.png)

Live check for 60 rolls: 72 shots − 12 rejected = 60 valid rolls; the rejected
shots are `110` and `111`; rejection rate 12 / 72 = 16.7%. The recorded run
above added a raw outcome from the "Raw 3-qubit outcomes" tab so that the
rejected outcomes are clearly visible.

#### Results & Visualization page

![Results and visualization page](screenshots/07_results_and_visualization.png)

#### Quantum Concepts page

![Quantum concepts page](screenshots/08_quantum_concepts.png)

#### Mobile layout

![Mobile overview](screenshots/09_mobile_overview.png)

![Mobile sidebar](screenshots/10_mobile_sidebar.png)

![Mobile coin flip](screenshots/11_mobile_coin_flip.png)

---

## 9. Testing and validation

### 9.1 Automated unit tests

Command: `python -m unittest discover -s tests -v`

Actual result on 22 December 2026: **Ran 40 tests in 12.8 s — OK**.

| Test group | Tests | What is verified |
|---|---:|---|
| `CircuitTests` | 6 | Coin circuit has 1 qubit, 1 classical bit, one H gate and one measurement; statevector before measurement gives P(0) = P(1) = 0.5; n-qubit circuit has n H gates and n measurements; 3-qubit state is uniform with probability 0.125 for each of 8 bitstrings; dice circuit has 3 qubits, 3 H gates; invalid qubit counts raise `ValueError` |
| `CoinFlipTests` | 8 | Single flips return valid HEADS/TAILS; 40 seeded flips contain both outcomes; all shot options 10/100/500/1000 run and counts add up; 1000 shots contain both outcomes; 4000-shot distribution is within 45–55%; same seed gives same counts; invalid shots, invalid circuit type and invalid seeds are rejected |
| `AnalysisTests` | 5 | Percentages from counts; missing outcome filled with 0; empty counts rejected; explanation contains the real numbers; label mapping |
| `RandomNumberTests` | 7 | `int(bits, 2)` cases; invalid bitstrings rejected; 8-qubit numbers have 8 bits and decimal = binary value; numbers vary; 1-qubit generator; invalid counts rejected; bit balance totals |
| `DiceTests` | 8 | All 8 outcomes map to faces 1–6 or rejection; mapping uses decimal values; wrong-length bitstring rejected; bad roll rejected; single roll completes; 60 rolls are valid and `shots = rolls + rejected`; 600 rolls give every face and share within 8–26%; invalid roll counts rejected |
| `VisualAndContentTests` | 6 | Charts render to PNG; circuit diagrams render; text diagram contains H/M/c; 9 core concepts documented; non-circuit rejected |

### 9.2 Validation script

Command: `python scripts/generate_outputs.py`

Actual result: **24 of 24 checks passed** (full text in
`outputs/validation_report.txt`). Summary of the checks against the project's
testing requirements:

| Requirement | Check(s) in the script | Result |
|---|---|---|
| Both 0 and 1 are generated | 100 / 500 / 1000 shots contain both outcomes; 12 fresh flips contain both | Pass |
| Distribution approaches about 50% for many shots | 1000 shots within 45–55% (52.20%); 10,000 shots within 48–52% (50.12%) | Pass |
| Measurement counts match the displayed chart and table | Counts add up to shots; percentages recomputed from counts match; charts and table use the same counts dictionary | Pass |
| Circuit executes successfully | All runs completed on `AerSimulator`; coin circuit has H + measure; dice circuit has 3 H + 3 measurements | Pass |
| No classical fake randomness | Source scan confirms no `import random` or `from random import` in `app.py` or `qrng/*.py` | Pass |
| QRNG conversion correct | 10 numbers × 8 bits; decimal equals `int(bits, 2)`; values in 0–255 | Pass |
| Dice is fair and accounted for | 600 rolls completed; faces 1–6 only; rejected shots are exactly `110` + `111`; shots = rolls + rejected; all faces within 8–26% | Pass |
| Application works without errors | 40 unit tests pass; all seven pages opened and exercised in a real browser (desktop and mobile) with no app exceptions and no console errors | Pass |

### 9.3 How the results were checked

- Counts from Aer are dictionaries; for coins the script verifies
  `counts["0"] + counts["1"] == shots` and recomputes each percentage from the
  integer counts.
- The charts are created from the same `counts` dictionary that the table and
  metrics use (`summary["counts"]`), so a mismatch between chart and table is
  not possible by construction.
- The dice accounting identity `shots_used = valid_rolls + rejected_shots` is
  checked for the recorded run (771 = 600 + 171) and in the unit tests.
- The circuit structure itself is inspected with `circuit.count_ops()`
  (`{'h': 1, 'barrier': 1, 'measure': 1}` for the coin).
- The statevector of the circuit before measurement is checked
  independently of sampling, which confirms the 50/50 probabilities come from
  the circuit, not from the simulator's random number generator.

### 9.4 Reproducing the recorded results

```bash
python scripts/generate_outputs.py
```

With the same library versions and the same Aer seeds (`2026 + offset`) the
counts, tables and `validation_report.txt` are reproduced exactly. The
"12 fresh unseeded flips" line and the dashboard runs are intentionally
unseeded and will differ on each run.

---

## 10. Observations and learnings

1. **One shot is unpredictable; many shots show a pattern.** A single flip
   gives no information about probabilities. Only by repeating the circuit and
   counting outcomes does the 50/50 distribution appear.
2. **The 50/50 split comes from the circuit.** Removing the measurement and
   inspecting the statevector gives amplitudes 1/√2 for |0⟩ and |1⟩; their
   squared magnitudes are 0.5. Measurement only turns those probabilities into
   classical bits.
3. **Small samples look uneven.** 10 shots gave 40% / 60% in the recorded run.
   A learner might think the coin is unfair; increasing shots to 500, 1000 and
   10,000 reduced the gap to 0.80 pp, 2.20 pp and 0.12 pp respectively. Random
   noise shrinks as a *share* of the total when shots grow.
4. **Different runs differ.** Unseeded single flips gave 8 HEADS and 4 TAILS in
   12 flips, while a later 1000-shot run gave 501 / 499. The same seed and
   circuit, however, repeat exactly.
5. **Multi-qubit superposition is a direct extension.** One H gate per qubit
   distributes probability over all 2^n bitstrings; the 8-qubit generator
   produced numbers across the full 0–255 range and its 80 bits balanced
   exactly 40 / 40.
6. **Mapping matters for fairness.** Converting 3-bit values to a die with
   `% 6` would bias faces 1 and 2. Rejection sampling is a simple and correct
   solution; the cost is extra shots (about 25% rejected). The recorded run used
   771 shots for 600 rolls.
7. **Probability is not the same as amplitude.** Beginners often confuse α with
   P(0). The project explains P(0) = |α|² and shows it with the statevector
   test.
8. **Simulators are a learning tool, not hardware.** Aer gives ideal statistics.
   Real devices would show readout errors and slight bias, which this project
   does not simulate.

---

## 11. Challenges and solutions

| Challenge | How it was handled |
|---|---|
| Making the dice fair with 8 quantum outcomes and 6 faces | Used rejection sampling: 0–5 → faces 1–6, outcomes 6 and 7 are discarded and re-rolled. The loop runs in batches and has a safety cap. |
| Showing a clear, unbiased account of simulator results | Every run on the simulator is described as simulator output; the sidebar, README and report repeat that no hardware was used. |
| Qiskit 2.x API details | In Qiskit 2.6 the Matplotlib style dictionary no longer accepts every legacy key, and a single-qubit circuit prints the register as `q` / `c` rather than `q_0`. Captions and tests were written to match the real output of the installed version. |
| Keeping the chart, table and explanation consistent | All three are generated from one `counts` dictionary. The explanation text is built from the same summary numbers. |
| Readable charts on dark background and in half-width columns | A shared dark palette (`visuals.py`) and larger fonts were used; the charts were viewed in the running app and adjusted for legibility. |
| Reliable validation evidence without fake data | `scripts/generate_outputs.py` runs the actual circuits. Seeds are used only to make the recorded evidence reproducible, and this is documented. |
| Handling invalid input gracefully | Validation functions raise clear errors for bad shot, qubit, count, seed and roll values; the UI catches simulation errors and shows an error box. |
| Streamlit session behaviour | Latest results are stored in `st.session_state`; the coin animation uses a per-result key so it replays; the results page reads the stored summaries instead of re-running circuits. |
| Circuit readability for 16 qubits | The circuit drawing uses folding (`fold=20`) and the 1-qubit/dice diagrams use `fold=0`; the QRNG circuit is inside an expander. |

---

## 12. Limitations

- **Ideal simulator only.** No noise model is applied. Results are not
  measurements from real quantum hardware.
- **Small samples are noisy.** With 10 shots one outcome may be missing. The
  dice with 1–12 rolls can also look uneven.
- **Finite qubit limit.** The QRNG slider is capped at 16 qubits (65,536
  bitstrings) to keep the simulator and diagrams responsive.
- **No randomness extraction / post-processing.** The project shows raw
  simulator bits. Practical quantum random number generators add bias checks
  and randomness extractors for real devices.
- **Seeded evidence.** `outputs/` is reproducible by design (fixed seeds),
  whereas the app is unseeded; therefore the two sets of numbers differ.
- **Session-only storage.** Results and history live in browser session memory
  and are cleared on reload; there is no database or export button (charts are
  saved by the script instead).
- **No entanglement or multi-gate algorithms.** The project deliberately stays
  at the beginner level: only H gates, measurements and classical mapping.

---

## 13. Conclusion and future scope

**Conclusion.** The project meets its objective: a working, beginner-friendly
Quantum Coin Flip application built with real Qiskit circuits and the Qiskit
Aer simulator. The 1-qubit H-gate circuit produces HEADS or TAILS; over 1000
shots the recorded run gave 52.20% / 47.80% and an extra 10,000-shot check gave
50.12% / 49.88%. The same circuit pattern scales to an n-qubit random number
generator and to a fair 3-qubit dice that uses rejection sampling. All five
required features, nine quantum concepts, visualizations, tests (40 passing),
validation checks (24/24 passing), documentation, screenshots and PPT content
are included.

**Future scope.**

1. **Run on real hardware:** submit the same circuits to an IBM Quantum backend
   through Qiskit and compare ideal and noisy counts.
2. **Noise study:** add a noise model in Aer to show how readout and gate errors
   shift the 50/50 split.
3. **Randomness tests:** add statistical test batteries (for example
   frequency and runs tests) on long bit sequences.
4. **More dice or weighted coins:** use rotation gates (for example RY) to make
   biased coins and verify the probabilities.
5. **Random picker applications:** use n random bits to pick names, lottery
   numbers, passwords or one-time pads.
6. **Export and history:** download results as CSV/PNG and keep a longer run
   history in a database.
7. **Entanglement extension:** compare independent qubits with an entangled
   Bell-state pair to show correlated outcomes.

---

## 14. How to run and reproduce (summary)

Full instructions are in `README.md`. Short version:

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate      macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py                      # open http://localhost:8501
python -m unittest discover -s tests -v   # 40 tests
python scripts/generate_outputs.py        # rebuild outputs/
```

- Local run: section 4 of `README.md`.
- Colab: section 9 of `README.md` and `notebooks/Quantum_Coin_Flip_Colab.ipynb`.
- Screenshots: section 8 of `README.md`; existing real screenshots are in
  `docs/screenshots/`.
- PPT content: `docs/Presentation_Content.md` (12 sections + demo script + Q&A).

---

## 15. References and disclosure

**References**

1. Qiskit documentation – circuits, gates, visualization: <https://docs.quantum.ibm.com/>
2. Qiskit Aer documentation – `AerSimulator`: <https://qiskit.github.io/qiskit-aer/>
3. Streamlit documentation: <https://docs.streamlit.io/>
4. Matplotlib documentation: <https://matplotlib.org/stable/>
5. Quantum Computing Virtual Internship – Project Submission Guidelines.
6. Quantum Computing Internship Handbook – Project 2: Quantum Coin Flip /
   Random Bit Generator; Qiskit Tutorials – Circuit Basics and Random Number
   Generation (reference notebooks named in the handbook).

**Acknowledgment and AI-assistance disclosure (complete before submission)**

> This project was built with the help of an AI coding assistant (Freebuff)
> for code generation and documentation drafting, and with the Qiskit
> documentation and the internship handbook as references. I ran the app and
> the tests myself, reviewed all files, and I can explain each module, circuit
> and result during evaluation.

**Submission reminder (from the guidelines):** one project per intern; submit
through the Google Form by 25 December 2026; share code and materials with
viewing permission for the evaluation team; add your own name and details.

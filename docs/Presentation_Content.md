# Quantum Coin Flip – QRNG · Presentation Content

Slide-by-slide content for the 12 sections required by the internship
guidelines. Each slide has **on-slide text**, a **visual to insert**, and
**speaker notes**. All numbers come from actual runs on 22 December 2026
(see `outputs/validation_report.txt` and `docs/screenshots/`).

Suggested deck: 14–16 slides, 8–10 minutes. Replace `[Your Name]` and
`[Roll Number]` before submission.

---

## Slide 1 – Project Title

**On the slide**

- **Quantum Coin Flip – Quantum Random Bit Generator (QRNG)**
- Flipping a coin with a single qubit
- [Your Name] · [Roll Number] · [Date]

**Visual:** `docs/screenshots/01_overview.png` (hero section) or a large coin
image with HEADS/TALES and the circuit `q ─[H]─┤M├`.

**Speaker notes:** "My project is the Quantum Coin Flip, a quantum random bit
generator. Instead of using a classical random function, it uses a real Qiskit
quantum circuit with a Hadamard gate and a measurement to produce a random 0 or
1."

---

## Slide 2 – Project Level

**On the slide**

- Level: **Beginner** (Foundations)
- Domain: Quantum Computing
- Language: Python 3.10+
- Framework: Qiskit · Simulator: Qiskit Aer · UI: Streamlit

**Visual:** simple icon row (Python, Qiskit, Aer, Streamlit) or the feature
badges from the Overview screenshot.

**Speaker notes:** "The project is at beginner level. It uses one quantum
concept at a time: superposition, measurement and reading counts. It matches
Project 2 of the handbook and adds a full dashboard, tests and documentation."

---

## Slide 3 – Problem Statement

**On the slide**

- Classical random functions are deterministic: same seed → same sequence.
- They only imitate randomness with formulas.
- Goal: generate random bits from a real quantum effect.
- Question: can a qubit in superposition produce unbiased random 0 and 1?

**Visual:** two columns – "Classical PRNG: formula + seed → fixed sequence" vs
"Quantum circuit: H gate + measurement → random 0 or 1".

**Speaker notes:** "Normal computers are deterministic. Their random numbers
come from formulas, and if someone knows the seed they can repeat the sequence.
I want to show that a quantum circuit can produce randomness directly from
measurement, and that the statistics follow the quantum predictions."

---

## Slide 4 – Project Overview

**On the slide**

- One H gate on |0⟩ → (|0⟩ + |1⟩)/√2 → 50% chance of 0, 50% chance of 1.
- **Feature 1:** Quantum coin flip → HEADS (0) or TAILS (1).
- **Feature 2:** Multiple flips → 10, 100, 500, 1000 shots, counts and %.
- **Feature 3:** Random number generator → 1–16 qubits, bitstring → decimal.
- **Feature 4:** Quantum dice → 3 qubits, 8 outcomes → faces 1–6.
- **Feature 5:** Results & visualization → bar charts, %, counts table, circuit,
  explanation.
- Beginner explanations for 9 quantum concepts.

**Visual:** six feature cards from `docs/screenshots/01_overview.png` (top half
of the Overview page).

**Speaker notes:** "The dashboard has five features plus a concepts page. A
single flip gives one random bit. Multiple flips show the 50/50 pattern. The
random number generator measures several qubits in one shot. The dice uses
three qubits and a fair mapping to faces 1 to 6. The results page collects
everything with charts and explanations."

---

## Slide 5 – Quantum Computing Concepts Used

**On the slide**

| Concept | Key idea |
|---|---|
| Qubit | Quantum bit; starts in \|0⟩ |
| Classical bit | Stores the measured 0 or 1 |
| Superposition | α\|0⟩ + β\|1⟩; P(0) = \|α\|², P(1) = \|β\|² |
| Hadamard gate (H) | H\|0⟩ = (\|0⟩ + \|1⟩)/√2 → 50/50 |
| Measurement | Gives exactly 0 or 1 |
| Collapse | Superposition ends at measurement |
| Simulator | Qiskit Aer imitates an ideal quantum computer |
| Shots | Number of times the circuit is repeated |
| Probability distribution | Share of shots per outcome |

**Visual:** the "What you can do" / 4-step strip from the Overview screenshot, or
a screenshot crop of the Quantum Concepts page
(`docs/screenshots/08_quantum_concepts.png`).

**Speaker notes:** "The whole project rests on these nine ideas. The H gate on
|0⟩ gives equal amplitudes. Their squares give probability one half for each
outcome. Measurement gives one bit and ends the superposition. A simulator
repeats the circuit many times, and counts show the probability distribution."

---

## Slide 6 – Tools and Technologies

**On the slide**

- **Python 3.12** (tested) – works on Python 3.10+
- **Qiskit 2.6.3** – `QuantumCircuit`, `transpile`, circuit drawing
- **Qiskit Aer 0.18.4** – `AerSimulator` for real circuit execution
- **NumPy 2.5.5** – statistics on generated numbers
- **Matplotlib 3.11.2** – bar charts and circuit diagrams
- **Streamlit 1.69.0** – interactive dashboard
- **pylatexenc 2.11** – Matplotlib circuit drawing support

**Visual:** logos or a simple architecture diagram: Streamlit → `simulator.py`
→ `circuits.py` → `AerSimulator` → `analysis.py` → `visuals.py`.

**Speaker notes:** "All libraries are pinned in requirements.txt. Qiskit builds
the circuits, Aer runs them, and Streamlit shows the dashboard. I did not use
Python's random module anywhere in the app or the package."

---

## Slide 7 – Methodology / Implementation

**On the slide**

1. Build the circuit: `QuantumCircuit(1, 1)` → `h(0)` → `measure(0, 0)`.
2. Transpile and run on `AerSimulator` with `shots=N`.
3. Read counts: `{"0": 522, "1": 478}`.
4. Convert counts → totals, percentages, decimals, dice faces.
5. Explain the result in simple words automatically.
6. Draw bar charts, percentage chart and circuit diagram.
7. Validate with 40 unit tests and 24 automatic checks.

**Module layout**

```
app.py            Streamlit dashboard (7 pages)
qrng/circuits.py  Qiskit circuits
qrng/simulator.py AerSimulator runs, dice batches
qrng/analysis.py  counts → percentages, decimals, faces
qrng/visuals.py   charts and circuit drawings
tests/            40 unittest tests
scripts/          generate_outputs.py (evidence)
```

**Visual:** the architecture diagram in `docs/Project_Documentation.md`
(section 5) or the project folder tree.

**Speaker notes:** "The code is split into small modules. circuits.py only
builds circuits. simulator.py only runs them on Aer. analysis.py does the maths
and text. visuals.py draws the charts. app.py connects everything to
Streamlit."

---

## Slide 8 – Source Code with Explanations

**On the slide (coin circuit)**

```python
def build_coin_circuit() -> QuantumCircuit:
    circuit = QuantumCircuit(1, 1, name="quantum_coin_flip")
    circuit.h(0)           # |0> -> (|0> + |1>) / sqrt(2)
    circuit.barrier()      # visual separator only
    circuit.measure(0, 0)  # collapse into classical bit 0
    return circuit
```

**On the slide (execution)**

```python
simulator = AerSimulator()
compiled = transpile(circuit, simulator)
counts = simulator.run(compiled, shots=shots).result().get_counts()
```

**On the slide (dice mapping)**

```python
value = int(bitstring, 2)      # 3-bit string -> 0..7
if value < 6:
    rolls.append(value + 1)    # 0..5 -> faces 1..6
# values 6 and 7 are rejected and rolled again
```

**Visual:** `outputs/coin_circuit.png` and `outputs/dice_circuit.png`, or the
circuit shown inside `docs/screenshots/02_quantum_coin_flip.png`.

**Speaker notes:** "This is the complete quantum coin: create one qubit and one
classical bit, apply H, measure. Aer returns counts. For the dice, three H gates
give 0 to 7. Zero to five become faces 1 to 6, and 6 and 7 are discarded so all
faces stay equally likely. If I had used value % 6, faces 1 and 2 would be twice
as likely."

---

## Slide 9 – Results and Outputs

**On the slide (recorded run, seeds 2026 + offset)**

| Shots | HEADS (0) | TAILS (1) | HEADS % | TAILS % | Gap from 50% |
|---:|---:|---:|---:|---:|---:|
| 10 | 4 | 6 | 40.00% | 60.00% | 10.00 pp |
| 100 | 55 | 45 | 55.00% | 45.00% | 5.00 pp |
| 500 | 246 | 254 | 49.20% | 50.80% | 0.80 pp |
| 1000 | 522 | 478 | 52.20% | 47.80% | 2.20 pp |
| 10,000 (extra) | 5012 | 4988 | 50.12% | 49.88% | 0.12 pp |

- Single recorded flip: **HEADS (0)**; 12 fresh flips: 8 HEADS, 4 TAILS.
- QRNG (8 qubits, 10 numbers): e.g. `10101010` = 170, `11111011` = 251,
  `01010111` = 87; range 9–251; bits 40 zeros / 40 ones.
- Dice (600 rolls): 600 valid rolls in **771 shots**, **171 rejected (22.18%)**;
  faces: 1→93, 2→109, 3→100, 4→91, 5→116, 6→91 (15.17%–19.33%).
- Checks: **40/40 unit tests pass**, **24/24 validation checks pass**.

**Visuals (use 2–3 per slide or split into two slides):**

- `outputs/coin_1000_counts.png` and `outputs/coin_1000_percentages.png`
- `outputs/dice_600_raw_outcomes.png` and `outputs/dice_600_counts.png`
- `docs/screenshots/03_multiple_flips_1000_shots.png` (live app: HEADS 501,
  TAILS 499 at 1000 shots)
- `docs/screenshots/07_results_and_visualization.png`

**Speaker notes:** "At 10 shots the split is 40/60, which is normal for a small
sample. At 500 and 1000 shots the shares are within about two percentage
points of 50 percent, and an extra 10,000-shot check gives 50.12 to 49.88. The
QRNG gave a bit balance of exactly 40 zeros and 40 ones in this run. The dice
used 771 shots for 600 rolls and rejected 22 percent, close to the ideal 25
percent. Every face is between 15 and 19 percent. All results come from the
ideal Aer simulator, not from real quantum hardware."

---

## Slide 10 – Observations and Learnings

**On the slide**

- One shot is unpredictable; many shots reveal the distribution.
- The 50/50 chance comes from the circuit: statevector gives amplitudes
  1/√2, probabilities 0.5.
- The percentage gap shrinks with more shots: 10 pp → 0.8 pp → 0.12 pp
  (10 → 500 → 10,000 shots in the recorded runs).
- Unseeded runs differ every time; the same seed repeats exactly.
- The quantum coin is a direct step to multi-qubit superposition:
  one H gate per qubit gives 2^n equal outcomes.
- Fair mapping from 8 outcomes to 6 faces needs rejection sampling; about 25%
  of shots are rejected.
- A simulator proves the logic; real hardware would add noise.

**Visual:** the three coin charts (1000 counts, 1000 percentages, 10,000 counts)
side by side, or the "What the numbers mean" callout from
`docs/screenshots/03_multiple_flips_1000_shots.png`.

**Speaker notes:** "The biggest learning is that quantum randomness is a
statement about probabilities. A single shot gives nothing predictable. The
pattern appears only after many repetitions. I also learned that designing the
mapping is part of fairness: the dice needed rejection sampling, not a
remainder."

---

## Slide 11 – Challenges and Limitations

**On the slide**

**Challenges and fixes**

- Fair 6-face die from 8 outcomes → rejection sampling; discard 6 and 7.
- Keeping chart, table and explanation consistent → one shared counts
  dictionary.
- Qiskit 2.x drawing details → captions and tests match the real output.
- Invalid input → validation functions and friendly error messages.
- Honest evidence → recorded seeds documented; live app unseeded; no fake data.

**Limitations**

- Ideal simulator only: no gate errors, readout errors or hardware bias.
- Small samples look uneven (10 shots can miss one outcome).
- QRNG limited to 16 qubits; results live only in browser session memory.
- No randomness extraction or post-processing.

**Visual:** the "Raw 3-qubit outcomes" chart (`outputs/dice_600_raw_outcomes.png`)
showing rejected outcomes in pink; the sidebar honesty note
("Ideal simulator").

**Speaker notes:** "The main technical challenge was the dice. Three qubits give
eight outcomes, so I used rejection sampling to keep the die fair. The main
limitation is that Aer is ideal. Real hardware would not give exactly 50/50.
My project reports simulator results only and says so in the app."

---

## Slide 12 – Conclusion and Future Scope

**On the slide**

**Conclusion**

- Built a working Quantum Coin Flip / QRNG with real Qiskit circuits on Aer.
- All five required features work: coin flip, multiple flips, random numbers,
  quantum dice, results and visualization.
- 1000 shots: 52.20% / 47.80%; 10,000 shots: 50.12% / 49.88%.
- 40 unit tests pass; 24/24 validation checks pass.
- 9 quantum concepts explained for beginners; 11 real screenshots captured.

**Future scope**

- Run on real IBM Quantum hardware and compare noisy counts.
- Add noise models and statistical randomness tests.
- Weighted coins with rotation gates; random picker applications.
- Export results (CSV/PNG) and longer history; Bell-state extension.

**Visual:** `docs/screenshots/01_overview.png` small, or a closing slide with the
circuit diagram and "Thank you / Questions".

**Speaker notes:** "In conclusion, the project shows that a simple quantum
circuit can generate random bits and that the measured statistics match
quantum theory. For future work I would run the same circuit on real hardware
and study how noise changes the distribution. Thank you. I am happy to answer
questions."

---

## Appendix A – 3-minute live demo script

1. Start: `streamlit run app.py` (show Overview briefly).
2. **Quantum Coin Flip:** press the button once, show the coin animation and
   point to the circuit. Press again to show a new outcome.
3. **Multiple Flips:** choose 1000 shots, run, point to the 50% line, metrics,
   table and explanation.
4. **Random Number Generator:** keep 8 qubits and 10 numbers, generate, show the
   first number `binary → decimal` and the bit balance chart.
5. **Quantum Dice:** choose 60 or 600 rolls, roll, show the die cards, face
   counts and the "Raw 3-qubit outcomes" tab with pink rejected bars.
6. **Results & Visualization:** open it, show everything collected and the run
   history.
7. **Quantum Concepts:** open briefly, mention the nine cards.
8. Optional: run `python -m unittest discover -s tests` in a terminal to show
   40 tests passing.

## Appendix B – Likely questions and short answers

- **Why is 0 HEADS and 1 TAILS?** It is a simple agreed mapping in
  `analysis.COIN_LABELS`. The physics does not care which label we use.
- **Is the result truly random?** In the simulator, Aer samples from the quantum
  probabilities using its internal random number generator. The circuit defines
  a 50/50 distribution; the unpredictability in the model comes from quantum
  measurement. This is not hardware randomness.
- **Why does 10 shots sometimes give 4/6?** Random sampling noise. For a fair
  coin the standard deviation is about 1.6 shots out of 10. More shots reduce
  the percentage gap.
- **Why not use `random.randint`?** That would be classical pseudorandomness
  and would not demonstrate quantum concepts. The project uses real Qiskit
  circuits on Aer and even checks that the `random` module is not imported.
- **Why 3 qubits for the dice?** Two qubits give 4 outcomes (too few for 6
  faces); three qubits give 8 outcomes (enough), and 2 of them are rejected to
  make the die fair.
- **How do you know the die is fair?** By design: each face comes from exactly
  one of 8 equally likely outcomes, and the two extra outcomes are rejected.
  The recorded 600 rolls give 15.17%–19.33% per face, around the ideal 16.67%.
- **Why is the circuit drawing red for the H gate?** That is the gate colour of
  Qiskit's default "iqp" Matplotlib style; the style controls only how the
  diagram looks, not what the circuit does.
- **What would change on real hardware?** Counts would not be exactly 50/50.
  Gate errors, readout errors and drift would add bias; error mitigation or
  randomness extraction would be needed.
- **What happens with a different seed?** With `seed=None` (the app) each run
  gives new outcomes. With `seed=2026` the recorded numbers in `outputs/`
  repeat exactly.

## Appendix C – Checklist before presenting

- [ ] Add your name, roll number and date to slide 1 and the report.
- [ ] Copy the chosen images from `outputs/` and `docs/screenshots/` into the
      PPT (do not edit numbers inside images).
- [ ] Run the app once before the session and keep the terminal ready.
- [ ] Run `python -m unittest discover -s tests -v` once to confirm "OK".
- [ ] Rehearse the live demo with the exact click order in Appendix A.
- [ ] Keep `outputs/validation_report.txt` open in case the panel asks for
      evidence.

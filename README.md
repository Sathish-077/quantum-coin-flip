# Quantum Coin Flip – Quantum Random Bit Generator (QRNG)

**Project level:** Beginner · **Domain:** Quantum Computing · **Language:** Python · **Framework:** Qiskit · **Simulator:** Qiskit Aer · **UI:** Streamlit

A complete, beginner-friendly Quantum Computing project. It flips a coin with a
real qubit: a **Hadamard (H) gate** puts one qubit into equal superposition, and
**measurement** collapses it into **HEADS (0)** or **TAILS (1)**. The same idea
is extended into multiple coin flips, a multi-qubit random number generator, a
3-qubit quantum dice, charts, circuit diagrams and a modern Streamlit dashboard.

> **Honest note:** every result in this project comes from the **Qiskit Aer
> simulator** (an ideal, noise-free simulator running on a normal computer).
> No result is taken from real quantum hardware. No Python `random` module is
> used to create outcomes.

---

## 1. What the project includes

| Requirement | Where it is | Status |
|---|---|---|
| Feature 1 – Quantum Coin Flip (1 qubit, H gate, measurement, HEADS/TAILS) | `qrng/circuits.py`, `qrng/simulator.py`, `app.py` → **Quantum Coin Flip** page | Done |
| Feature 2 – Multiple Coin Flips (10, 100, 500, 1000 shots; counts; percentages) | `app.py` → **Multiple Flips** page | Done |
| Feature 3 – Quantum Random Number Generator (choose qubits, bitstrings → decimals) | `qrng/simulator.py` → `generate_random_numbers`, **Random Number Generator** page | Done |
| Feature 4 – Quantum Dice Simulator (3 qubits, 8 outcomes → faces 1–6) | `qrng/circuits.py`, `qrng/analysis.py`, `qrng/simulator.py`, **Quantum Dice** page | Done |
| Feature 5 – Results & Visualization (bar chart, percentage chart, counts table, circuit, explanation) | `qrng/visuals.py`, **Results & Visualization** page | Done |
| 9 quantum concepts explained simply | `qrng/concepts.py`, **Quantum Concepts** page | Done |
| Tests, requirements, README, documentation, PPT content | `tests/`, `requirements.txt`, `docs/`, `outputs/` | Done |
| Actual outputs (charts, circuit diagrams, validation report) | `outputs/` (made by `scripts/generate_outputs.py`) | Done |
| Actual app screenshots | `docs/screenshots/` | Done |
| Google Colab instructions + notebook | `notebooks/Quantum_Coin_Flip_Colab.ipynb`, section 9 below | Done |

The dashboard has **seven sidebar pages**: Overview, Quantum Coin Flip, Multiple
Flips, Random Number Generator, Quantum Dice, Results & Visualization and
Quantum Concepts. It uses a dark, modern theme and works on desktop and mobile
widths.

---

## 2. Project structure

```
quantum-coin-flip/
├── app.py                              # Streamlit dashboard (all 7 pages)
├── requirements.txt                    # Pinned, tested library versions
├── README.md                           # This file
├── .streamlit/
│   └── config.toml                     # Dashboard colours and theme
├── qrng/
│   ├── __init__.py
│   ├── circuits.py                     # Real Qiskit circuits (H gates + measurements)
│   ├── simulator.py                    # Qiskit Aer execution (shots, seeds, dice batches)
│   ├── analysis.py                     # Counts → percentages, decimals, dice faces, explanation text
│   ├── visuals.py                      # Matplotlib bar charts and circuit drawings
│   ├── concepts.py                     # Beginner text for the 9 quantum concepts
│   └── components.py                   # HTML/CSS building blocks (hero, cards, coin animation)
├── scripts/
│   └── generate_outputs.py             # Runs the simulator and saves real outputs/ evidence
├── tests/
│   ├── __init__.py
│   └── test_qrng.py                    # 40 automated tests (unittest)
├── outputs/                            # Actual results: charts, circuit diagrams, JSON, validation report
├── docs/
│   ├── Project_Documentation.md        # Full project report with results and analysis
│   ├── Presentation_Content.md         # PPT content for the 12 required sections
│   └── screenshots/                    # 11 real screenshots of the running dashboard
└── notebooks/
    └── Quantum_Coin_Flip_Colab.ipynb   # Google Colab notebook (demo, validation, tests)
```

---

## 3. Requirements

- Python **3.10 or newer** (tested here with Python **3.12.3**)
- The libraries in `requirements.txt` (versions tested on 22 December 2026):

| Library | Tested version | Used for |
|---|---|---|
| `qiskit` | 2.6.3 | Building quantum circuits and drawing them |
| `qiskit-aer` | 0.18.4 | Running circuits on the Aer simulator (`AerSimulator`) |
| `numpy` | 2.5.5 | Number statistics in the QRNG explanation |
| `matplotlib` | 3.11.2 | Bar charts and circuit diagrams |
| `streamlit` | 1.69.0 | Web dashboard |
| `pylatexenc` | 2.11 | Lets Qiskit draw circuits with Matplotlib |

---

## 4. Install and run locally

Open a terminal in the project folder.

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Streamlit opens `http://localhost:8501` in your browser. If it does not open,
copy the **Local URL** from the terminal into your browser.

- To use another port: `streamlit run app.py --server.port 8502`
- On a server with no browser: `streamlit run app.py --server.headless true`
- To stop the app: press `Ctrl + C` in the terminal.

> The first dashboard load may take a few seconds because Qiskit is imported.
> Each run after that is fast.

---

## 5. Run the tests and regenerate the evidence

```bash
# 40 automated tests (circuits, validation, counts, percentages, QRNG, dice, charts)
python -m unittest discover -s tests -v

# Re-run every quantum circuit and rebuild outputs/ (charts, JSON, validation report)
python scripts/generate_outputs.py
```

Actual results from this implementation (22 December 2026):

- Unit tests: **Ran 40 tests in 12.8 s — OK**
- Validation script: **24 of 24 checks passed** (see `outputs/validation_report.txt`)
- Recorded simulator runs use fixed Aer seeds (`seed = 2026 + offset`) so you
  can reproduce them exactly. The dashboard does **not** use seeds, so every
  click there is a fresh run and the numbers will differ from the saved ones.

---

## 6. Test each feature by hand (checklist)

Run `streamlit run app.py` and use the sidebar.

| Step | Page | Action | Expected result |
|---|---|---|---|
| 1 | Overview | Read the page | Title, badges, 6 feature cards, 4 steps, live circuit diagram |
| 2 | Quantum Coin Flip | Press **Flip the quantum coin** | Coin spins and lands on HEADS (bit 0) or TAILS (bit 1); metrics and explanation appear. Press again for a new run. |
| 3 | Multiple Flips | Choose 10, 100, 500, 1000; press **Run multiple flips** | Counts add up to the chosen shots; HEADS + TAILS = 100%; chart, percentage chart, table and circuit all use the same counts; for 1000 shots the split is normally within about 45–55% |
| 4 | Random Number Generator | Choose qubits (1–16) and how many numbers; press **Generate random numbers** | Table has one row per number; every bitstring has exactly `n` bits; decimal = `int(bits, 2)`; largest possible value = 2^n − 1 |
| 5 | Quantum Dice | Choose rolls (1–600); press **Roll the quantum dice** | Valid rolls = requested rolls; every roll is 1–6; rejected shots = shots with outcome 6 (`110`) or 7 (`111`); four tabs show face counts, face %, raw 8 outcomes and the circuit |
| 6 | Results & Visualization | Open after running the pages above | Shows the latest results of every feature you ran, plus the session run history |
| 7 | Quantum Concepts | Read / open the expanders | 9 concept cards and 6 extra terms |
| 8 | Mobile | Narrow the browser to about 390 px | Sidebar collapses into a drawer; cards and charts stack in one column |

Notes:

- With only **10 shots**, one of the two outcomes may not appear at all. That is
  normal random behaviour. Compare with 500 and 1000 shots.
- Invalid inputs (for example 0 shots or more than 16 qubits) are rejected with
  a clear error message; these checks are covered by the tests.
- Reloading the browser page clears the session results (they are kept in
  browser session memory only).

---

## 7. Recorded results (actual simulator output)

From `outputs/validation_report.txt` (seeds `2026 + offset`, ideal Aer simulator):

**Single flip:** recorded flip = **HEADS (bit 0)**. 12 fresh unseeded flips gave
8 HEADS and 4 TAILS (TAILS, HEADS, HEADS, HEADS, TAILS, HEADS, HEADS, TAILS,
TAILS, HEADS, HEADS, TAILS).

**Multiple flips:**

| Shots | HEADS (0) | TAILS (1) | HEADS % | TAILS % | Gap from 50% |
|---:|---:|---:|---:|---:|---:|
| 10 | 4 | 6 | 40.00% | 60.00% | 10.00 pp |
| 100 | 55 | 45 | 55.00% | 45.00% | 5.00 pp |
| 500 | 246 | 254 | 49.20% | 50.80% | 0.80 pp |
| 1000 | 522 | 478 | 52.20% | 47.80% | 2.20 pp |
| 10000 (extra check) | 5012 | 4988 | 50.12% | 49.88% | 0.12 pp |

**Quantum random numbers (8 qubits, 10 numbers):**

`10101010`=170, `00001001`=9, `10000101`=133, `11111011`=251, `10100000`=160,
`00110001`=49, `11010100`=212, `00111010`=58, `01101111`=111, `01010111`=87.
Bit balance across the 80 bits: 40 zeros (50.0%) and 40 ones (50.0%).

**Quantum dice (600 rolls):** 600 valid rolls in 771 shots (5 batches). 171 shots
(22.18%) were rejected (`110` → 73, `111` → 98). Face counts: 1 → 93 (15.50%),
2 → 109 (18.17%), 3 → 100 (16.67%), 4 → 91 (15.17%), 5 → 116 (19.33%),
6 → 91 (15.17%). Face 5 appeared most often.

The live dashboard uses new random shots every time, so your numbers will be
different but should follow the same pattern. `outputs/` contains the charts
and circuit diagrams for the recorded run; `docs/screenshots/` contains real
screenshots of a separate live session (for example 1000 shots → HEADS 501,
TAILS 499; 60 dice rolls → 72 shots, 12 rejected; first QRNG number
`11100101` = 229).

---

## 8. Collecting screenshots for your presentation

`docs/screenshots/` already contains 11 real screenshots taken from the running
app on 22 December 2026 (desktop 1440 px wide, mobile 390 px wide):

| File | Shows |
|---|---|
| `01_overview.png` | Overview page: hero, feature cards, 4 steps, circuit diagram |
| `02_quantum_coin_flip.png` | Single coin flip result (TAILS, bit 1), coin animation end state, circuit |
| `03_multiple_flips_1000_shots.png` | 1000 shots: HEADS 501 (50.10%), TAILS 499 (49.90%), both charts, table, circuit |
| `04_random_number_generator.png` | 8 qubits, 10 numbers, spotlight, table, bit balance chart |
| `05_quantum_dice.png` | 60 rolls, latest roll, die strip, metrics, face count chart, table, explanation |
| `06_dice_raw_outcomes.png` | Dice page with the "Raw 3-qubit outcomes" tab open (pink = rejected) |
| `07_results_and_visualization.png` | Results & Visualization page with all latest results and run history |
| `08_quantum_concepts.png` | Quantum Concepts page: 9 cards + expanders |
| `09_mobile_overview.png` | Overview on a 390 px mobile viewport |
| `10_mobile_sidebar.png` | Navigation drawer open on mobile |
| `11_mobile_coin_flip.png` | Coin flip page on mobile (TAILS, bit 1) |

To take your own screenshots (recommended so they show **your** run):

1. Start the app (`streamlit run app.py`) and open it in your browser.
2. Press `F11` for full screen (or widen the window) and set the zoom to 100%.
3. On Windows press `Win + Shift + S`, on macOS press `Cmd + Shift + 4`, or use
   a browser extension for scrolling screenshots.
4. Suggested order for the PPT: Overview → Coin Flip (result) → Multiple Flips
   (1000 shots) → Random Number Generator → Quantum Dice (face chart + raw
   outcomes tab) → Results & Visualization → Quantum Concepts. Add 1–2 mobile
   screenshots if space allows.
5. Press the buttons a few times (for example 500 or 1000 shots, 600 dice rolls)
   to get results you like. Do not edit the numbers in an image.

To refresh the evidence files after any code change, run
`python scripts/generate_outputs.py` and compare `outputs/validation_report.txt`.

---

## 9. Run in Google Colab

A Colab notebook is included: `notebooks/Quantum_Coin_Flip_Colab.ipynb`.

**Option A – run the code and generate outputs (recommended, simple):**

1. Upload the whole `quantum-coin-flip` folder to your Google Drive, for example
   to `My Drive/quantum-coin-flip`.
2. Go to <https://colab.research.google.com> → **File → Open notebook → Upload**
   (or Google Drive) and open `notebooks/Quantum_Coin_Flip_Colab.ipynb`.
3. In the first code cell, change `PROJECT_DIR` if you uploaded the folder
   somewhere else.
4. Choose **Runtime → Run all**. The notebook mounts Drive, installs
   `requirements.txt`, runs a small self-contained coin demo, runs
   `scripts/generate_outputs.py`, shows the generated charts, and runs the 40
   tests.

**Option B – start the Streamlit dashboard from Colab (optional):**

Colab cannot open a normal local web page, so the notebook has an optional last
cell that uses `localtunnel` to create a public temporary link. Run that cell,
copy the printed `https://…loca.lt` link into a new browser tab, and enter the
printed tunnel password (your Colab public IP) when asked. Keep the cell
running while you use the app. Colab sessions can disconnect, so for the real
project demo run Streamlit on your own computer.

Note: the notebook was written for this project, but Colab itself could not be
run from this development environment. Option A uses the same commands that
passed here; if Colab shows a version problem, run
`!pip install -q -r requirements.txt` again and restart the runtime.

---

## 10. How it works (short version)

1. **Circuit:** `QuantumCircuit(1, 1)` → `h(0)` → `barrier()` → `measure(0, 0)`.
2. **Simulate:** `AerSimulator()` runs the transpiled circuit with `shots=N`.
3. **Counts:** Aer returns a dictionary such as `{"0": 504, "1": 496}`.
4. **Analysis:** counts become totals, percentages, decimals, dice faces and
   plain-language explanations.
5. **Charts:** Matplotlib bar charts and Qiskit circuit drawings are shown in
   Streamlit and saved to `outputs/`.

| Feature | Qubits | Circuit | Mapping |
|---|---|---|---|
| Coin flip | 1 | H on q0, measure | 0 → HEADS, 1 → TAILS |
| Multiple flips | 1 | Same circuit, N shots | counts and % of 0 and 1 |
| Random numbers | 1–16 | H on every qubit, measure all | bitstring → `int(bits, 2)` |
| Quantum dice | 3 | H on every qubit, measure all | 0–5 → faces 1–6; 6 and 7 rejected and re-rolled |

Why rejection sampling for the dice? Three qubits give 8 outcomes (0–7). Taking
`value % 6 + 1` would make faces 1 and 2 twice as likely. Rejecting 6 and 7 and
rolling again keeps all six faces equally likely (1/6 each). On an ideal
simulator the raw 8 outcomes each have probability 1/8 (12.5%), so about 25% of
shots are rejected.

---

## 11. Limitations and honest notes

- **Simulator only:** Qiskit Aer is ideal and noise-free. Real quantum hardware
  has gate errors, readout errors and slight bias, so a real device would not
  show exactly 50/50.
- **Random draws can look uneven:** with 10 shots, one outcome can be missing.
  This is expected sampling noise, not a bug.
- **Reproducible seeds in `outputs/`:** fixed Aer seeds make the saved evidence
  repeatable; the app itself runs without seeds.
- **Session results are temporary:** the dashboard keeps the latest results in
  browser session memory; a page reload clears them.
- **Qubit limit:** the QRNG slider allows 1–16 qubits to keep simulation fast
  and the circuit diagram readable.

---

## 12. Documentation and presentation files

- [`docs/Project_Documentation.md`](docs/Project_Documentation.md) – full project
  report: objective, concepts, design, code walkthrough, results, testing,
  observations, challenges, limitations, future scope and references.
- [`docs/Presentation_Content.md`](docs/Presentation_Content.md) – complete
  content for the 12 required PPT sections, with suggested images and speaker
  notes, plus a demo script and Q&A practice.
- [`outputs/validation_report.txt`](outputs/validation_report.txt) – actual
  validation output (24/24 checks passed).
- [`outputs/results.json`](outputs/results.json) – all recorded numbers in
  machine-readable form.

---

## 13. Submission checklist and AI-assistance disclosure

Before you submit (guidelines: one project per intern, submit through the Google
Form by **25 December 2026**):

- [ ] Add your **name, roll number and submission date** to the PPT and report.
- [ ] Run `python -m unittest discover -s tests -v` and
      `python scripts/generate_outputs.py` yourself and keep the fresh outputs.
- [ ] Replace or add screenshots from **your own** run (section 8).
- [ ] Share the code through Google Colab or GitHub with viewing permission for
      the evaluation team.
- [ ] Complete the disclosure below honestly. The internship guidelines ask
      interns to acknowledge external code, tutorials and AI tools, and to be
      able to explain the implementation.

**Acknowledgment / AI-assistance disclosure (edit before submission):**

> I built and verified this project with the help of an AI coding assistant
> (Freebuff) for code generation and documentation drafting, and I used the
> Qiskit documentation and the internship handbook as references. I ran the
> application and tests myself, reviewed the code, and I can explain every
> module, circuit and result during evaluation.

**References:** Qiskit documentation (<https://docs.quantum.ibm.com/>), Qiskit
Aer documentation (<https://qiskit.github.io/qiskit-aer/>), Streamlit
documentation (<https://docs.streamlit.io/>), and the internship handbook
(Project 2: Quantum Coin Flip / Random Bit Generator).

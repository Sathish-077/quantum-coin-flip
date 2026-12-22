"""Quantum Coin Flip – Quantum Random Bit Generator (QRNG).

Streamlit dashboard for the beginner Qiskit project.

Run locally with:
    streamlit run app.py

All results come from real Qiskit circuits executed on the Qiskit Aer
simulator. No classical random module is used to fake quantum outcomes.
"""

from __future__ import annotations

from datetime import datetime

import matplotlib.pyplot as plt
import streamlit as st

from qrng import analysis, components, concepts, simulator, visuals
from qrng.circuits import (
    DICE_QUBITS,
    MAX_QUBITS,
    MIN_QUBITS,
    SHOT_OPTIONS,
    build_coin_circuit,
    build_dice_circuit,
    build_random_bits_circuit,
)

# ---------------------------------------------------------------------------
# Page configuration (must be the first Streamlit call)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Quantum Coin Flip · QRNG",
    page_icon="🪙",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Navigation
# ---------------------------------------------------------------------------
PAGE_OVERVIEW = "Overview"
PAGE_COIN = "Quantum Coin Flip"
PAGE_MULTI = "Multiple Flips"
PAGE_QRNG = "Random Number Generator"
PAGE_DICE = "Quantum Dice"
PAGE_RESULTS = "Results & Visualization"
PAGE_CONCEPTS = "Quantum Concepts"

NAV_ICONS = {
    PAGE_OVERVIEW: "🏠",
    PAGE_COIN: "🪙",
    PAGE_MULTI: "🎯",
    PAGE_QRNG: "🔢",
    PAGE_DICE: "🎲",
    PAGE_RESULTS: "📊",
    PAGE_CONCEPTS: "📚",
}
NAV_PAGES = list(NAV_ICONS)

# Inject the custom dashboard stylesheet once.
st.markdown(components.APP_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Session state and small helpers
# ---------------------------------------------------------------------------
def init_state() -> None:
    """Create the session-state keys the dashboard needs on first load."""
    defaults = {
        "coin": None,          # Latest single coin flip result
        "multi": None,         # Latest multiple-flip result
        "qrng": None,          # Latest random number generator result
        "dice": None,          # Latest quantum dice result
        "history": [],         # Short log of runs in this browser session
        "coin_animation": 0,   # Makes the coin animation replay on each flip
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def log_run(feature: str, run_summary: str) -> None:
    """Add one line to the session run history (keep the newest 12)."""
    history = st.session_state.history
    history.insert(
        0,
        {
            "Time": datetime.now().strftime("%H:%M:%S"),
            "Feature": feature,
            "Run": run_summary,
        },
    )
    del history[12:]


def show_figure(figure) -> None:
    """Show a Matplotlib figure in Streamlit and free its memory."""
    st.pyplot(figure, width="stretch")
    plt.close(figure)


def show_error(error: Exception) -> None:
    st.error(f"The quantum simulation could not run: {error}")


# ---------------------------------------------------------------------------
# Shared result renderers (used by feature pages and the results page)
# ---------------------------------------------------------------------------
def render_coin_result(result: dict) -> None:
    """Show the three key facts and the explanation for one coin flip."""
    accent = "gold" if result["outcome"] == "HEADS" else "violet"
    col_outcome, col_bit, col_shots = st.columns(3)
    with col_outcome:
        st.markdown(
            components.metric_html("Outcome", result["outcome"], "0 = HEADS · 1 = TAILS", accent),
            unsafe_allow_html=True,
        )
    with col_bit:
        st.markdown(
            components.metric_html("Measured bit", result["bit"], "Stored in the classical bit c", "cyan"),
            unsafe_allow_html=True,
        )
    with col_shots:
        st.markdown(
            components.metric_html("Shots", "1", "One collapse of the qubit state", "green"),
            unsafe_allow_html=True,
        )
    body = (
        f"The qubit collapsed to {result['outcome']} (bit {result['bit']}). "
        "Before measurement, the H gate had put it in the state (|0⟩ + |1⟩)/√2, "
        "so 0 and 1 each had a 50% chance. A single shot cannot show the 50/50 "
        "pattern. Run Multiple Flips with 1000 shots to see it."
    )
    st.markdown(components.callout_html("What happened", body), unsafe_allow_html=True)


def render_multi_result(result: dict) -> None:
    """Show metrics, two charts, a table, the circuit and the explanation."""
    summary = result["summary"]

    # 1. Headline numbers -----------------------------------------------------
    col_total, col_heads, col_tails = st.columns(3)
    with col_total:
        st.markdown(
            components.metric_html("Total shots", f"{summary['total']:,}", "Shots sent to the simulator", "cyan"),
            unsafe_allow_html=True,
        )
    with col_heads:
        st.markdown(
            components.metric_html("HEADS · 0", f"{summary['heads']:,}", f"{summary['percent_heads']:.2f}% of shots", "gold"),
            unsafe_allow_html=True,
        )
    with col_tails:
        st.markdown(
            components.metric_html("TAILS · 1", f"{summary['tails']:,}", f"{summary['percent_tails']:.2f}% of shots", "violet"),
            unsafe_allow_html=True,
        )

    # 2. Bar chart of counts and bar chart of percentages ---------------------
    chart_counts = visuals.plot_counts(
        summary["counts"],
        title=f"Measurement counts · {summary['total']:,} shots",
        xlabel="Measured bit (outcome)",
        ylabel="Number of shots",
        colors=visuals.OUTCOME_COLORS,
        tick_labels=["HEADS (0)", "TAILS (1)"],
        reference=summary["total"] / 2,
        reference_label="Ideal: 50% of shots",
    )
    chart_percent = visuals.plot_distribution(
        summary["counts"],
        title="Percentage distribution",
        xlabel="Measured bit (outcome)",
        colors=visuals.OUTCOME_COLORS,
        tick_labels=["HEADS (0)", "TAILS (1)"],
    )
    col_chart_1, col_chart_2 = st.columns(2, gap="large")
    with col_chart_1:
        show_figure(chart_counts)
    with col_chart_2:
        show_figure(chart_percent)

    # 3. Counts table, circuit diagram and explanation ------------------------
    col_left, col_right = st.columns([1.0, 1.0], gap="large")
    with col_left:
        st.markdown(components.section_title_html("Measurement counts table"), unsafe_allow_html=True)
        rows = [
            {
                "Outcome": analysis.outcome_label(key),
                "Measured bit": key,
                "Count": summary["counts"][key],
                "Percentage": f"{summary['percentages'][key]:.2f}%",
            }
            for key in ("0", "1")
        ]
        st.dataframe(rows, hide_index=True, width="stretch")
        st.markdown(
            components.callout_html("What the numbers mean", result["explanation"]),
            unsafe_allow_html=True,
        )
    with col_right:
        st.markdown(components.section_title_html("Circuit that ran"), unsafe_allow_html=True)
        show_figure(visuals.draw_circuit(build_coin_circuit()))
        st.caption(
            "H on the coin qubit, then a measurement into the classical bit. "
            "The simulator repeats this same circuit once per shot."
        )


def render_qrng_result(result: dict) -> None:
    """Show generated random numbers, their bit balance and the circuit."""
    num_qubits = result["num_qubits"]
    numbers = result["numbers"]

    # 1. Headline numbers -----------------------------------------------------
    col_1, col_2, col_3, col_4 = st.columns(4)
    with col_1:
        st.markdown(
            components.metric_html("Qubits used", str(num_qubits), "One H gate on each qubit", "cyan"),
            unsafe_allow_html=True,
        )
    with col_2:
        st.markdown(
            components.metric_html("Bits per number", str(num_qubits), "One measured bit from each qubit", "violet"),
            unsafe_allow_html=True,
        )
    with col_3:
        st.markdown(
            components.metric_html("Possible values", f"{result['possible_values']:,}", "2^n equally likely bitstrings", "green"),
            unsafe_allow_html=True,
        )
    with col_4:
        st.markdown(
            components.metric_html("Largest value", f"{result['max_value']:,}", f"Range 0 to {result['max_value']:,}", "gold"),
            unsafe_allow_html=True,
        )

    # 2. Spotlight for the first number and the full table --------------------
    col_spot, col_table = st.columns([1.0, 1.45], gap="large")
    with col_spot:
        first = numbers[0]
        st.markdown(
            components.number_spotlight_html(first["bits"], first["decimal"], num_qubits),
            unsafe_allow_html=True,
        )
    with col_table:
        rows = [
            {
                "No.": index,
                "Random binary string": item["bits"],
                "Decimal value": item["decimal"],
            }
            for index, item in enumerate(numbers, start=1)
        ]
        st.dataframe(
            rows,
            hide_index=True,
            width="stretch",
            height=min(74 + 35 * len(rows), 380),
        )
        st.caption(
            f"Each row is one shot of the {num_qubits}-qubit circuit. "
            "Qiskit prints qubit 0 at the right end of the bitstring (little-endian)."
        )

    # 3. Bit balance chart, explanation and circuit ---------------------------
    balance = result["bit_balance"]
    total_bits = balance["0"] + balance["1"]
    chart_balance = visuals.plot_counts(
        balance,
        title=f"Bit balance over all {total_bits:,} generated bits",
        xlabel="Measured bit value",
        ylabel="Number of bits",
        colors=visuals.OUTCOME_COLORS,
        tick_labels=["Bit 0", "Bit 1"],
        reference=total_bits / 2,
        reference_label="Ideal: 50% of bits",
    )
    col_chart, col_text = st.columns([1.2, 1.0], gap="large")
    with col_chart:
        show_figure(chart_balance)
    with col_text:
        st.markdown(
            components.callout_html("What this means", result["explanation"]),
            unsafe_allow_html=True,
        )
        st.markdown(
            components.callout_html(
                "Bit balance",
                f"All {total_bits:,} generated bits contain {balance['0']:,} zeros "
                f"({balance['0'] / total_bits * 100.0:.1f}%) and {balance['1']:,} ones "
                f"({balance['1'] / total_bits * 100.0:.1f}%). An ideal set of random bits "
                "is close to half zeros and half ones.",
                accent="violet",
            ),
            unsafe_allow_html=True,
        )
    with st.expander("Show the circuit diagram"):
        show_figure(visuals.draw_circuit(build_random_bits_circuit(num_qubits), fold=20))
        st.caption(
            f"Every one of the {num_qubits} qubits gets its own Hadamard gate. "
            "Each qubit is then measured into its own classical bit, which gives one "
            f"{num_qubits}-bit random string per shot."
        )


def render_dice_result(result: dict) -> None:
    """Show the latest roll, metrics, charts, table, circuit and explanation."""
    summary = result["summary"]
    raw = result["raw"]
    rolls = result["rolls"]

    # 1. Latest roll and the last rolls as a strip ----------------------------
    if rolls:
        st.markdown(components.dice_hero_html(rolls[-1]), unsafe_allow_html=True)
        shown = rolls[-24:]
        label = f"Last {len(shown)} roll{'s' if len(shown) != 1 else ''}"
        if len(rolls) > 1:
            label += " (newest on the right)"
        st.markdown(
            f'<div class="spot-label" style="margin-top:.9rem">{label}</div>'
            + components.dice_strip_html(shown),
            unsafe_allow_html=True,
        )

    # 2. Headline numbers -----------------------------------------------------
    rounds = result["rounds"]
    batch_word = "batch" if rounds == 1 else "batches"
    rejection_rate = (raw["rejected_shots"] / raw["total"] * 100.0) if raw["total"] else 0.0
    col_1, col_2, col_3, col_4 = st.columns(4)
    with col_1:
        st.markdown(
            components.metric_html(
                "Valid rolls",
                f"{result['rolls_completed']} / {result['rolls_requested']}",
                "Requested rolls completed",
                "cyan",
            ),
            unsafe_allow_html=True,
        )
    with col_2:
        st.markdown(
            components.metric_html(
                "Simulator shots",
                f"{result['shots_used']:,}",
                f"Run in {rounds} {batch_word}",
                "violet",
            ),
            unsafe_allow_html=True,
        )
    with col_3:
        st.markdown(
            components.metric_html(
                "Rejected shots",
                f"{raw['rejected_shots']:,}",
                "Outcomes 6 (110) and 7 (111)",
                "pink",
            ),
            unsafe_allow_html=True,
        )
    with col_4:
        st.markdown(
            components.metric_html(
                "Rejection rate",
                f"{rejection_rate:.1f}%",
                "Ideal rate is 2/8 = 25%",
                "gold",
            ),
            unsafe_allow_html=True,
        )

    # 3. Charts in tabs -------------------------------------------------------
    tab_counts, tab_percent, tab_raw, tab_circuit = st.tabs(
        ["Face counts", "Face distribution (%)", "Raw 3-qubit outcomes", "Circuit diagram"]
    )
    with tab_counts:
        show_figure(
            visuals.plot_counts(
                summary["counts"],
                title=f"Dice face counts · {summary['total']} roll{'s' if summary['total'] != 1 else ''}",
                xlabel="Dice face",
                ylabel="Number of rolls",
                colors=visuals.DICE_COLORS,
                reference=summary["total"] / 6,
                reference_label="Ideal: 1/6 of rolls",
            )
        )
    with tab_percent:
        show_figure(
            visuals.plot_distribution(
                summary["counts"],
                title="Dice face distribution",
                xlabel="Dice face",
                ylabel="Share of rolls (%)",
                colors=visuals.DICE_COLORS,
                reference=100.0 / 6,
                reference_label="Ideal: 16.67% (1/6)",
            )
        )
    with tab_raw:
        raw_colors = {
            bits: (visuals.PINK if analysis.bitstring_to_int(bits) >= 6 else visuals.CYAN)
            for bits in raw["counts"]
        }
        raw_ticks = [
            f"{bits}\n({analysis.bitstring_to_int(bits)})" for bits in raw["counts"]
        ]
        show_figure(
            visuals.plot_counts(
                raw["counts"],
                title="Raw 3-qubit outcomes · pink bars are rejected",
                xlabel="Measured bitstring (decimal value)",
                ylabel="Number of shots",
                colors=raw_colors,
                tick_labels=raw_ticks,
                reference=raw["total"] / 8,
                reference_label="Ideal: 1/8 of shots",
            )
        )
        st.caption(
            "Values 0 to 5 become faces 1 to 6. Values 6 ('110') and 7 ('111') are "
            "rejected and rolled again. The dashed line marks the ideal 12.5% per outcome."
        )
    with tab_circuit:
        show_figure(visuals.draw_circuit(build_dice_circuit()))
        st.caption(
            "Three qubits, three H gates and three measurements. One shot measures one "
            "3-bit string, which is converted to a decimal value from 0 to 7."
        )

    # 4. Face table and explanation -------------------------------------------
    col_table, col_text = st.columns([1.0, 1.3], gap="large")
    with col_table:
        st.markdown(components.section_title_html("Face counts table"), unsafe_allow_html=True)
        rows = [
            {
                "Dice face": f"{components.DIE_FACES[face]}  {face}",
                "Count": summary["counts"][face],
                "Percentage": f"{summary['percentages'][face]:.2f}%",
            }
            for face in sorted(summary["counts"])
        ]
        st.dataframe(rows, hide_index=True, width="stretch")
    with col_text:
        st.markdown(
            components.callout_html("How the quantum dice works", result["explanation"], accent="violet"),
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
def go_to_page(name: str) -> None:
    st.session_state["navigation"] = name


def render_overview_page() -> None:
    st.markdown(
        components.hero_html(
            title="Quantum Coin Flip",
            subtitle="Quantum Random Bit Generator (QRNG)",
            lead=(
                "Flip a coin with a qubit. A Hadamard gate puts one qubit into "
                "superposition, and measurement turns that quantum state into a random "
                "0 (HEADS) or 1 (TAILS). The app uses real Qiskit circuits and runs them "
                "on the Qiskit Aer simulator."
            ),
            badges=("Beginner", "Python 3.10+", "Qiskit", "Qiskit Aer Simulator", "Streamlit"),
        ),
        unsafe_allow_html=True,
    )

    st.markdown(components.section_title_html("What you can do"), unsafe_allow_html=True)
    features = [
        (
            "🪙",
            "Quantum Coin Flip",
            "Build a 1-qubit circuit with a Hadamard gate and a measurement. One press "
            "gives HEADS (0) or TAILS (1) from a real quantum circuit.",
        ),
        (
            "🎯",
            "Multiple Flips",
            "Run 10, 100, 500 or 1000 shots. See the counts of 0s and 1s, the percentage "
            "distribution and how close the result sits to 50% / 50%.",
        ),
        (
            "🔢",
            "Random Number Generator",
            "Choose 1 to 16 qubits. Each shot gives a random binary string, which is "
            "converted into a decimal number.",
        ),
        (
            "🎲",
            "Quantum Dice",
            "Use 3 qubits and 8 equally likely outcomes to roll a fair 6-sided die. "
            "Values 6 and 7 are rejected and rolled again.",
        ),
        (
            "📊",
            "Results & Visualization",
            "Compare the bar charts, the percentage distribution, the counts table and "
            "the circuit diagram of your latest runs in one place.",
        ),
        (
            "📚",
            "Quantum Concepts",
            "Nine beginner ideas, from qubits and superposition to measurement collapse "
            "and probability distributions, in simple words.",
        ),
    ]
    columns = st.columns(3, gap="medium")
    for index, (icon, title, body) in enumerate(features):
        with columns[index % 3]:
            st.markdown(components.feature_card_html(icon, title, body, hint=""), unsafe_allow_html=True)
            st.button(
                f"Open {title} →",
                key=f"open_{index}",
                on_click=go_to_page,
                args=(title,),
                width="stretch",
            )

    st.markdown(components.section_title_html("How one quantum coin flip works"), unsafe_allow_html=True)
    steps = [
        ("Start in |0⟩", "Every Qiskit qubit begins in the state |0⟩. Nothing is random yet."),
        (
            "Apply the H gate",
            "The Hadamard gate turns |0⟩ into (|0⟩ + |1⟩)/√2. A measurement now has a 50% chance of 0 and a 50% chance of 1.",
        ),
        (
            "Measure the qubit",
            "The measurement collapses the superposition. The classical bit c records 0 (HEADS) or 1 (TAILS).",
        ),
        (
            "Repeat with shots",
            "One shot cannot show a pattern. Repeating the circuit many times gives counts close to 50% / 50%.",
        ),
    ]
    step_columns = st.columns(4, gap="medium")
    for index, (title, text) in enumerate(steps, start=1):
        with step_columns[index - 1]:
            st.markdown(components.step_card_html(index, title, text), unsafe_allow_html=True)

    col_circuit, col_notes = st.columns([1.1, 1.0], gap="large")
    with col_circuit:
        st.markdown(components.section_title_html("The quantum coin circuit"), unsafe_allow_html=True)
        show_figure(visuals.draw_circuit(build_coin_circuit()))
        st.caption(
            "Made live with Qiskit. q is the qubit and c is the classical bit that "
            "stores the measured result."
        )
    with col_notes:
        st.markdown(components.section_title_html("Good to know"), unsafe_allow_html=True)
        st.markdown(
            components.callout_html(
                "Ideal simulator, not real hardware",
                "Every result in this app comes from the Qiskit Aer simulator running on "
                "this computer. Aer copies the statistics of a perfect, noise-free "
                "quantum computer. Real quantum hardware has noise and readout bias, and "
                "this app never claims to show hardware measurements.",
                accent="violet",
            ),
            unsafe_allow_html=True,
        )
        st.markdown(
            components.callout_html(
                "Ready to try?",
                "Pick a feature in the sidebar. Start with Quantum Coin Flip, then compare "
                "a single flip with Multiple Flips at 1000 shots. The Results & "
                "Visualization page collects your latest runs, and Quantum Concepts "
                "explains the ideas in simple words.",
                accent="green",
            ),
            unsafe_allow_html=True,
        )


def render_coin_page() -> None:
    st.markdown(
        components.page_header_html(
            "🪙 Quantum Coin Flip",
            "One qubit, one Hadamard gate, one measurement. Press the button and let a "
            "qubit decide between HEADS (0) and TAILS (1).",
        ),
        unsafe_allow_html=True,
    )

    col_left, col_right = st.columns([1.05, 1.0], gap="large")
    with col_left:
        if st.button("🪙 Flip the quantum coin", type="primary", key="coin_flip_button", width="stretch"):
            try:
                result = simulator.flip_coin()
            except Exception as error:  # Show a clear message instead of crashing.
                show_error(error)
            else:
                st.session_state.coin = result
                st.session_state.coin_animation += 1
                log_run(
                    "Quantum Coin Flip",
                    f"1 shot → {result['outcome']} (bit {result['bit']})",
                )
                st.markdown(
                    components.section_title_html("Latest result"),
                    unsafe_allow_html=True,
                )

        coin = st.session_state.coin
        if coin is None:
            st.markdown(components.coin_idle_html(), unsafe_allow_html=True)
        else:
            st.markdown(
                components.coin_html(coin["outcome"], st.session_state.coin_animation),
                unsafe_allow_html=True,
            )
        st.caption(
            "Each click builds the circuit again and runs one new shot on the Qiskit Aer "
            "Simulator. The outcome is not pre-computed or stored."
        )

    with col_right:
        st.markdown(components.section_title_html("Circuit that runs"), unsafe_allow_html=True)
        show_figure(visuals.draw_circuit(build_coin_circuit()))
        st.caption(
            "The qubit q starts in |0⟩. The H gate makes an equal superposition. The meter "
            "writes the measured bit into the classical bit c."
        )
        st.markdown(
            components.callout_html(
                "Why is this random?",
                "The H gate maps |0⟩ to (|0⟩ + |1⟩)/√2. When the qubit is measured, the "
                "probability of 0 is |1/√2|² = 0.5 and the probability of 1 is also 0.5. "
                "Measurement collapses the superposition, so the qubit ends in exactly "
                "one state: HEADS (0) or TAILS (1).",
            ),
            unsafe_allow_html=True,
        )

    coin = st.session_state.coin
    if coin is not None:
        render_coin_result(coin)


def render_multi_page() -> None:
    st.markdown(
        components.page_header_html(
            "🎯 Multiple Coin Flips",
            "Run the same quantum coin circuit many times (shots) and watch the 50/50 "
            "pattern appear.",
        ),
        unsafe_allow_html=True,
    )

    col_controls, col_help = st.columns([1.1, 1.0], gap="large")
    with col_controls:
        shots = st.radio(
            "Number of flips (shots)",
            options=list(SHOT_OPTIONS),
            index=1,
            horizontal=True,
            key="multi_shots",
            help="Choose how many times the simulator repeats the circuit.",
        )
        st.caption("Allowed shot counts: 10, 100, 500 and 1000.")
        run_clicked = st.button(
            "🎯 Run multiple flips", type="primary", key="multi_run_button", width="stretch"
        )
    with col_help:
        st.markdown(
            components.callout_html(
                "What happens in one run?",
                f"The simulator repeats the circuit {int(shots)} time"
                f"{'s' if int(shots) != 1 else ''}. Each shot ends in one measurement: "
                "0 (HEADS) or 1 (TAILS). The counts below are the totals over all shots. "
                "A fresh random sample is drawn each time you press the button.",
                accent="violet",
            ),
            unsafe_allow_html=True,
        )

    if run_clicked:
        try:
            counts = simulator.run_circuit(build_coin_circuit(), shots=int(shots))
        except Exception as error:
            show_error(error)
        else:
            summary = analysis.coin_summary(counts)
            st.session_state.multi = {
                "shots": int(shots),
                "counts": summary["counts"],
                "summary": summary,
                "explanation": analysis.coin_explanation(summary),
                "time": datetime.now().strftime("%H:%M:%S"),
            }
            log_run(
                "Multiple Flips",
                f"{int(shots)} shots → HEADS {summary['heads']} / TAILS {summary['tails']}",
            )

    result = st.session_state.multi
    if result is None:
        st.markdown(
            components.empty_state_html(
                "No multiple-flip run yet",
                "Choose a shot count above and press “Run multiple flips”.",
            ),
            unsafe_allow_html=True,
        )
        return

    st.markdown(
        components.section_title_html(
            f"Latest result · run at {result['time']}"
        ),
        unsafe_allow_html=True,
    )
    render_multi_result(result)


def render_qrng_page() -> None:
    st.markdown(
        components.page_header_html(
            "🔢 Quantum Random Number Generator",
            "Choose how many qubits to use. Each qubit adds one random bit from its own "
            "Hadamard gate. Every shot gives one random binary string, converted into a "
            "decimal number.",
        ),
        unsafe_allow_html=True,
    )

    col_controls, col_help = st.columns([1.1, 1.0], gap="large")
    with col_controls:
        num_qubits = st.slider(
            "Number of qubits",
            min_value=MIN_QUBITS,
            max_value=MAX_QUBITS,
            value=8,
            step=1,
            key="qrng_qubits",
            help="Each qubit adds one bit to every random number.",
        )
        count = st.selectbox(
            "How many random numbers?",
            options=[1, 5, 10, 20, 50],
            index=2,
            key="qrng_count",
            help="Each number needs one fresh shot of the circuit.",
        )
        run_clicked = st.button(
            "🔢 Generate random numbers", type="primary", key="qrng_run_button", width="stretch"
        )
    with col_help:
        bit_word = "bit" if int(num_qubits) == 1 else "bits"
        st.markdown(
            components.callout_html(
                "How it works",
                f"With {int(num_qubits)} qubit{'s' if int(num_qubits) != 1 else ''}, every "
                f"qubit gets its own H gate. One shot measures {int(num_qubits)} random "
                f"{bit_word}, so every {int(num_qubits)}-bit string has a 1 in "
                f"{2 ** int(num_qubits):,} chance. As a binary number it gives a decimal "
                f"value from 0 to {2 ** int(num_qubits) - 1:,}. Each row in the table "
                "comes from one new shot.",
                accent="violet",
            ),
            unsafe_allow_html=True,
        )

    if run_clicked:
        try:
            result = simulator.generate_random_numbers(int(num_qubits), int(count))
        except Exception as error:
            show_error(error)
        else:
            numbers = result["numbers"]
            result["bit_balance"] = analysis.bit_balance_from_numbers(numbers)
            result["explanation"] = analysis.qrng_explanation(result)
            result["time"] = datetime.now().strftime("%H:%M:%S")
            st.session_state.qrng = result
            first = numbers[0]
            log_run(
                "Random Number Generator",
                f"{len(numbers)} numbers · {result['num_qubits']} qubits · first "
                f"{first['bits']} = {first['decimal']}",
            )

    result = st.session_state.qrng
    if result is None:
        st.markdown(
            components.empty_state_html(
                "No random numbers yet",
                "Pick the number of qubits and how many numbers you want, then press "
                "“Generate random numbers”.",
            ),
            unsafe_allow_html=True,
        )
        return

    st.markdown(
        components.section_title_html(f"Latest numbers · {result.get('time', '')}"),
        unsafe_allow_html=True,
    )
    render_qrng_result(result)


def render_dice_page() -> None:
    st.markdown(
        components.page_header_html(
            "🎲 Quantum Dice Simulator",
            "Three qubits in superposition give 8 equally likely bitstrings. Map them to "
            "dice faces 1 to 6 with rejection sampling and roll a fair quantum die.",
        ),
        unsafe_allow_html=True,
    )

    col_controls, col_help = st.columns([1.1, 1.0], gap="large")
    with col_controls:
        rolls = st.selectbox(
            "Number of dice rolls",
            options=[1, 6, 12, 60, 120, 600],
            index=3,
            key="dice_rolls",
            help="How many valid dice faces you want.",
        )
        run_clicked = st.button(
            "🎲 Roll the quantum dice", type="primary", key="dice_run_button", width="stretch"
        )
        st.caption(
            "Rolling 60 or more times makes the roughly equal share of each face easier to see."
        )
    with col_help:
        st.markdown(
            components.callout_html(
                "How the quantum dice works",
                "Three qubits pass through three H gates, so one shot gives one of 8 "
                "bitstrings (000 to 111), each with ideal chance 1/8. The decimal values "
                "0 to 5 become faces 1 to 6. Values 6 (110) and 7 (111) are rejected and "
                "rolled again, as many times as needed. Rejection sampling keeps the die "
                "fair: every face has ideal chance 1/6, and about 25% of shots are rejected.",
                accent="violet",
            ),
            unsafe_allow_html=True,
        )

    if run_clicked:
        try:
            result = simulator.simulate_dice_rolls(int(rolls))
        except Exception as error:
            show_error(error)
        else:
            summary = analysis.dice_summary(result["rolls"])
            raw = analysis.raw_outcome_summary(result["raw_counts"])
            result["summary"] = summary
            result["raw"] = raw
            result["explanation"] = analysis.dice_explanation(result, summary, raw)
            result["time"] = datetime.now().strftime("%H:%M:%S")
            st.session_state.dice = result
            last_roll = result["rolls"][-1] if result["rolls"] else "none"
            log_run(
                "Quantum Dice",
                f"{result['rolls_completed']} rolls in {result['shots_used']} shots · last roll {last_roll}",
            )

    result = st.session_state.dice
    if result is None:
        st.markdown(
            components.empty_state_html(
                "No dice rolls yet",
                "Pick how many rolls you want and press “Roll the quantum dice”.",
            ),
            unsafe_allow_html=True,
        )
        return

    st.markdown(
        components.section_title_html(f"Latest dice run · {result.get('time', '')}"),
        unsafe_allow_html=True,
    )
    render_dice_result(result)


def render_results_page() -> None:
    st.markdown(
        components.page_header_html(
            "📊 Results & Visualization",
            "Every chart and table on this page is built from the latest simulator run of "
            "each feature. Run a feature first, then come back to compare the results.",
        ),
        unsafe_allow_html=True,
    )

    has_any = any(
        st.session_state[key] is not None for key in ("coin", "multi", "qrng", "dice")
    )
    if not has_any:
        st.markdown(
            components.empty_state_html(
                "No results yet",
                "Open a feature from the sidebar and run it. Its counts, charts, circuit "
                "diagram and explanation will appear here.",
            ),
            unsafe_allow_html=True,
        )
        return

    if st.session_state.multi is not None:
        st.markdown(
            components.section_title_html("Multiple flips · chart, distribution, counts and circuit"),
            unsafe_allow_html=True,
        )
        render_multi_result(st.session_state.multi)
        st.markdown(components.soft_divider_html(), unsafe_allow_html=True)

    if st.session_state.coin is not None:
        st.markdown(
            components.section_title_html("Latest single coin flip"),
            unsafe_allow_html=True,
        )
        render_coin_result(st.session_state.coin)
        st.markdown(components.soft_divider_html(), unsafe_allow_html=True)

    if st.session_state.qrng is not None:
        st.markdown(
            components.section_title_html("Random number generator · latest run"),
            unsafe_allow_html=True,
        )
        render_qrng_result(st.session_state.qrng)
        st.markdown(components.soft_divider_html(), unsafe_allow_html=True)

    if st.session_state.dice is not None:
        st.markdown(
            components.section_title_html("Quantum dice · latest run"),
            unsafe_allow_html=True,
        )
        render_dice_result(st.session_state.dice)
        st.markdown(components.soft_divider_html(), unsafe_allow_html=True)

    if st.session_state.history:
        st.markdown(components.section_title_html("Session run history"), unsafe_allow_html=True)
        st.dataframe(st.session_state.history, hide_index=True, width="stretch")


def render_concepts_page() -> None:
    st.markdown(
        components.page_header_html(
            "📚 Quantum Concepts",
            "Nine ideas explain how the Quantum Coin Flip works. Each card uses simple "
            "words and one short formula. You can explain every feature from these ideas.",
        ),
        unsafe_allow_html=True,
    )

    columns = st.columns(3, gap="medium")
    for index, concept in enumerate(concepts.CORE_CONCEPTS):
        with columns[index % 3]:
            st.markdown(components.concept_card_html(concept), unsafe_allow_html=True)

    st.markdown(components.section_title_html("More terms used in this project"), unsafe_allow_html=True)
    for item in concepts.EXTRA_CONCEPTS:
        with st.expander(item["term"]):
            st.write(item["detail"])


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------
PAGE_RENDERERS = {
    PAGE_OVERVIEW: render_overview_page,
    PAGE_COIN: render_coin_page,
    PAGE_MULTI: render_multi_page,
    PAGE_QRNG: render_qrng_page,
    PAGE_DICE: render_dice_page,
    PAGE_RESULTS: render_results_page,
    PAGE_CONCEPTS: render_concepts_page,
}


def main() -> None:
    init_state()
    with st.sidebar:
        st.markdown(components.sidebar_brand_html(), unsafe_allow_html=True)
        page = st.radio(
            "Navigation",
            NAV_PAGES,
            format_func=lambda name: f"{NAV_ICONS[name]}  {name}",
            label_visibility="collapsed",
            key="navigation",
            width="stretch",
        )
        st.markdown(components.sidebar_footer_html(), unsafe_allow_html=True)
    PAGE_RENDERERS[page]()


if __name__ == "__main__":
    main()

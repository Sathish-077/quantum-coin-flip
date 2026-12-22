"""Matplotlib bar charts and Qiskit circuit drawings.

The charts use a dark style so that they match the Streamlit dashboard.
Every chart is built from real measurement counts passed in by the caller.
"""

from __future__ import annotations

from .qthread import on_qiskit_thread

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from qiskit import QuantumCircuit

# ---------------------------------------------------------------------------
# Colour palette (shared with the dashboard CSS)
# ---------------------------------------------------------------------------
BACKGROUND = "#0B1020"
PANEL = "#121A33"
TEXT = "#E6EDF7"
MUTED = "#A3B1C6"
GRID = "#26314F"
CYAN = "#22D3EE"
VIOLET = "#A78BFA"
PINK = "#F472B6"
GOLD = "#FBBF24"

OUTCOME_COLORS = {"0": GOLD, "1": VIOLET}
DICE_COLORS = ["#F87171", "#FBBF24", "#34D399", "#22D3EE", "#818CF8", "#E879F9"]

# Style dictionary for the Qiskit Matplotlib circuit drawer.
CIRCUIT_STYLE = {
    "name": "iqp",
    "backgroundcolor": BACKGROUND,
    "linecolor": "#CBD5E1",
    "gatefacecolor": "#312E81",
    "gateedgecolor": "#A5B4FC",
    "textcolor": TEXT,
    "creglinecolor": "#94A3B8",
    "fontsize": 12,
    "subfontsize": 9,
    "dpi": 120,
}


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------
def _resolve_colors(keys, colors):
    """Return one colour per bar. ``colors`` may be None, a list or a dict."""
    if colors is None:
        return [CYAN] * len(keys)
    if isinstance(colors, dict):
        return [colors.get(key, colors.get(str(key), CYAN)) for key in keys]
    return [colors[index % len(colors)] for index in range(len(keys))]


def _style_axes(ax, xlabel: str, ylabel: str) -> None:
    ax.set_facecolor(PANEL)
    for spine in ("top", "right", "left"):
        ax.spines[spine].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=11, length=0)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8, alpha=0.75)
    ax.set_axisbelow(True)
    if ylabel:
        ax.set_ylabel(ylabel, color=MUTED, fontsize=11.5, labelpad=8)
    if xlabel:
        ax.set_xlabel(xlabel, color=MUTED, fontsize=11.5, labelpad=8)


def _add_reference(fig, ax, reference: float, reference_label: str) -> None:
    """Draw a dashed horizontal reference line with a legend above the plot."""
    ax.axhline(reference, color=CYAN, linestyle=(0, (5, 4)), linewidth=1.3, alpha=0.85, zorder=2)
    if reference_label:
        handle = Line2D(
            [0], [0], color=CYAN, linestyle=(0, (5, 4)), linewidth=1.4, label=reference_label
        )
        fig.legend(
            handles=[handle],
            loc="upper right",
            bbox_to_anchor=(0.995, 0.995),
            frameon=False,
            fontsize=10.5,
            labelcolor=MUTED,
            handlelength=2.2,
        )


def _set_title(ax, title: str, has_reference: bool) -> None:
    if title:
        ax.set_title(
            title,
            color=TEXT,
            fontsize=13.5,
            fontweight="bold",
            loc="left",
            pad=28 if has_reference else 14,
        )


def _set_tick_labels(ax, keys, tick_labels) -> None:
    if tick_labels is not None:
        ax.set_xticks(range(len(keys)))
        ax.set_xticklabels(tick_labels, color=MUTED, fontsize=11)


# ---------------------------------------------------------------------------
# Public chart functions
# ---------------------------------------------------------------------------
def plot_counts(
    counts: dict,
    *,
    title: str = "",
    xlabel: str = "Outcome",
    ylabel: str = "Count",
    colors=None,
    tick_labels=None,
    show_percent: bool = True,
    reference: float | None = None,
    reference_label: str = "",
    figsize=(7.0, 3.9),
) -> Figure:
    """Bar chart of raw measurement counts with count and share labels."""
    items = [(str(key), int(value)) for key, value in counts.items()]
    keys = [key for key, _ in items]
    values = [value for _, value in items]
    total = sum(values)

    fig, ax = plt.subplots(figsize=figsize, dpi=120)
    fig.patch.set_facecolor(BACKGROUND)
    bars = ax.bar(keys, values, color=_resolve_colors(keys, colors), width=0.62, zorder=3)
    _style_axes(ax, xlabel, ylabel)
    _set_tick_labels(ax, keys, tick_labels)

    top = max(values) if values else 1
    ax.set_ylim(0, top * 1.3 + 0.5)
    for bar, value in zip(bars, values):
        percent = (value / total * 100.0) if total else 0.0
        label = f"{value}\n({percent:.1f}%)" if show_percent else f"{value}"
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + top * 0.035,
            label,
            ha="center",
            va="bottom",
            color=TEXT,
            fontsize=11,
            fontweight="bold",
            linespacing=1.25,
        )

    if reference is not None:
        _add_reference(fig, ax, reference, reference_label)
    _set_title(ax, title, reference is not None)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    return fig


def plot_distribution(
    counts: dict,
    *,
    title: str = "",
    xlabel: str = "Outcome",
    ylabel: str = "Share of shots (%)",
    colors=None,
    tick_labels=None,
    reference: float | None = 50.0,
    reference_label: str = "Ideal: 50%",
    figsize=(7.0, 3.9),
) -> Figure:
    """Bar chart of the percentage distribution of measurement outcomes."""
    items = [(str(key), int(value)) for key, value in counts.items()]
    keys = [key for key, _ in items]
    values = [value for _, value in items]
    total = sum(values)
    percents = [(value / total * 100.0) if total else 0.0 for value in values]

    fig, ax = plt.subplots(figsize=figsize, dpi=120)
    fig.patch.set_facecolor(BACKGROUND)
    bars = ax.bar(keys, percents, color=_resolve_colors(keys, colors), width=0.62, zorder=3)
    _style_axes(ax, xlabel, ylabel)
    _set_tick_labels(ax, keys, tick_labels)

    top = max(percents) if percents else 1.0
    ax.set_ylim(0, max(top * 1.3, 10.0) + 1.0)
    for bar, percent in zip(bars, percents):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max(top, 8.0) * 0.035,
            f"{percent:.2f}%",
            ha="center",
            va="bottom",
            color=TEXT,
            fontsize=11.5,
            fontweight="bold",
        )

    if reference is not None:
        _add_reference(fig, ax, reference, reference_label)
    _set_title(ax, title, reference is not None)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    return fig


@on_qiskit_thread
def draw_circuit(circuit: QuantumCircuit, *, fold: int = 0) -> Figure:
    """Return a Matplotlib figure of the Qiskit circuit diagram."""
    if not isinstance(circuit, QuantumCircuit):
        raise TypeError("circuit must be a Qiskit QuantumCircuit.")
    return circuit.draw("mpl", style=CIRCUIT_STYLE, fold=fold, idle_wires=False)


@on_qiskit_thread
def circuit_text(circuit: QuantumCircuit) -> str:
    """Return the plain-text circuit diagram (handy for reports and terminals)."""
    if not isinstance(circuit, QuantumCircuit):
        raise TypeError("circuit must be a Qiskit QuantumCircuit.")
    return str(circuit.draw("text"))

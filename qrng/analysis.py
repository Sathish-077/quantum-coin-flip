"""Arithmetic and text helpers that turn measurement counts into results.

This module does not run quantum circuits and does not generate random
numbers. It only converts real simulator counts into counts, percentages,
decimal numbers, dice faces and plain-language explanations.
"""

from __future__ import annotations

import numpy as np

from .circuits import DICE_FACES, DICE_QUBITS

# A coin flip maps bit 0 to HEADS and bit 1 to TAILS.
HEADS_BIT = "0"
TAILS_BIT = "1"
COIN_LABELS = {HEADS_BIT: "HEADS", TAILS_BIT: "TAILS"}


# ---------------------------------------------------------------------------
# Basic conversions
# ---------------------------------------------------------------------------
def outcome_label(bit: str) -> str:
    """Return ``HEADS`` for bit '0' and ``TAILS`` for bit '1'."""
    bit = str(bit)
    if bit not in COIN_LABELS:
        raise ValueError("A coin flip bit must be '0' or '1'.")
    return COIN_LABELS[bit]


def bitstring_to_int(bitstring: str) -> int:
    """Convert a binary string such as '1011' into its decimal value (11)."""
    if (
        not isinstance(bitstring, str)
        or not bitstring
        or any(char not in "01" for char in bitstring)
    ):
        raise ValueError(f"'{bitstring}' is not a binary bitstring.")
    return int(bitstring, 2)


def zero_filled_counts(counts: dict, keys) -> dict:
    """Return counts for every requested key, using 0 for outcomes not seen."""
    return {str(key): int(counts.get(str(key), 0)) for key in keys}


def counts_to_percentages(counts: dict) -> dict:
    """Convert raw counts into percentages of the total number of shots."""
    total = sum(int(value) for value in counts.values())
    if total <= 0:
        return {str(key): 0.0 for key in counts}
    return {str(key): int(value) / total * 100.0 for key, value in counts.items()}


# ---------------------------------------------------------------------------
# Feature 1 and 2: single coin flip and multiple coin flips
# ---------------------------------------------------------------------------
def describe_single_flip(bit: str) -> dict:
    """Describe the result of one quantum coin flip (one shot)."""
    bit = str(bit).strip()
    if bit not in COIN_LABELS:
        raise ValueError("A coin flip result must be '0' or '1'.")
    return {"bit": bit, "outcome": COIN_LABELS[bit], "shots": 1, "counts": {bit: 1}}


def coin_summary(counts: dict) -> dict:
    """Summarise coin-flip counts: totals, HEADS/TAILS counts and percentages."""
    coin_counts = zero_filled_counts(counts, [HEADS_BIT, TAILS_BIT])
    total = coin_counts[HEADS_BIT] + coin_counts[TAILS_BIT]
    if total <= 0:
        raise ValueError("No measurement results were found.")
    percentages = counts_to_percentages(coin_counts)
    return {
        "counts": coin_counts,
        "total": total,
        "heads": coin_counts[HEADS_BIT],
        "tails": coin_counts[TAILS_BIT],
        "percentages": percentages,
        "percent_heads": percentages[HEADS_BIT],
        "percent_tails": percentages[TAILS_BIT],
    }


def coin_explanation(summary: dict) -> str:
    """Write a short, honest explanation of a coin-flip result."""
    total = summary["total"]
    heads = summary["heads"]
    tails = summary["tails"]
    p_heads = summary["percent_heads"]
    p_tails = summary["percent_tails"]

    if total == 1:
        side = "HEADS (0)" if heads == 1 else "TAILS (1)"
        return (
            f"The qubit was measured once and collapsed to {side}. "
            "Run more shots to see the 50% / 50% pattern."
        )

    gap = abs(p_heads - 50.0)
    if gap <= 2.0:
        balance = "This is very close to the ideal 50% / 50% split."
    elif gap <= 5.0:
        balance = "This is close to the ideal 50% / 50% split."
    else:
        balance = "This is still some way from the ideal 50% / 50% split."

    text = (
        f"In {total} shots, HEADS (0) came up {heads} times ({p_heads:.2f}%) and "
        f"TAILS (1) came up {tails} times ({p_tails:.2f}%). {balance} "
        f"The bigger share is {gap:.2f} percentage points away from 50%."
    )
    if heads == 0 or tails == 0:
        text += (
            " One outcome did not appear at all. This can happen with a small "
            "number of shots. Try 500 or 1000 shots and compare."
        )
    else:
        text += (
            " Each shot is an independent 50/50 event, so small gaps from 50% are "
            "normal random noise. As a share of the total, the gaps usually get "
            "smaller when you take more shots."
        )
    return text


# ---------------------------------------------------------------------------
# Feature 3: quantum random number generator
# ---------------------------------------------------------------------------
def bit_balance_from_numbers(numbers: list) -> dict:
    """Count all 0 bits and 1 bits across a list of generated numbers."""
    zeros = sum(item["bits"].count("0") for item in numbers)
    ones = sum(item["bits"].count("1") for item in numbers)
    return {"0": zeros, "1": ones}


def qrng_explanation(result: dict) -> str:
    """Explain a quantum random number generator run in simple words."""
    num_qubits = result["num_qubits"]
    numbers = result["numbers"]
    if not numbers:
        return "No random numbers were generated."
    count = len(numbers)
    values = np.array([item["decimal"] for item in numbers], dtype=float)
    possible = 2 ** num_qubits
    largest = possible - 1
    ideal_average = largest / 2.0
    plural = "" if count == 1 else "s"
    text = (
        f"{count} random number{plural} came from {count} independent "
        f"shot{plural} of a {num_qubits}-qubit circuit. Each qubit passes through "
        f"an H gate, so every {num_qubits}-bit string has the same chance: "
        f"1 in {possible:,}. The decimal values range from 0 to {largest:,}. "
        f"This run gave values from {int(values.min()):,} to {int(values.max()):,}, "
        f"with an average of {float(values.mean()):.2f}."
    )
    if count >= 10 and num_qubits >= 2:
        text += (
            f" For a uniform spread over 0 to {largest:,}, the ideal average is "
            f"{ideal_average:,.1f}. The average of a small sample can be far from it, "
            "and it usually moves closer as more numbers are generated."
        )
    return text


# ---------------------------------------------------------------------------
# Feature 4: quantum dice simulator
# ---------------------------------------------------------------------------
def split_dice_bitstrings(counts: dict):
    """Map 3-bit outcomes to dice faces with rejection sampling.

    Decimal values 0 to 5 become dice faces 1 to 6.
    Decimal values 6 ('110') and 7 ('111') are rejected and rolled again.

    Returns ``(valid_rolls, rejected_values)`` where ``valid_rolls`` is a list
    of face values (1 to 6) and ``rejected_values`` lists the rejected numbers.
    """
    valid_rolls: list[int] = []
    rejected_values: list[int] = []
    for bitstring, count in counts.items():
        if len(bitstring) != DICE_QUBITS:
            raise ValueError(f"'{bitstring}' is not a {DICE_QUBITS}-bit dice outcome.")
        value = bitstring_to_int(bitstring)
        if value < DICE_FACES:
            valid_rolls.extend([value + 1] * int(count))
        else:
            rejected_values.extend([value] * int(count))
    return valid_rolls, rejected_values


def count_dice_faces(rolls) -> dict:
    """Count how often each face (1 to 6) appears in a list of dice rolls."""
    counts = {face: 0 for face in range(1, DICE_FACES + 1)}
    for roll in rolls:
        if roll not in counts:
            raise ValueError("A dice roll must be a whole number from 1 to 6.")
        counts[roll] += 1
    return counts


def dice_summary(rolls) -> dict:
    """Summarise final dice rolls: counts, percentages and ideal share."""
    counts = count_dice_faces(rolls)
    total = sum(counts.values())
    percentages = {
        face: (counts[face] / total * 100.0 if total else 0.0) for face in counts
    }
    return {
        "counts": counts,
        "percentages": percentages,
        "total": total,
        "expected_percent": 100.0 / DICE_FACES,
    }


def raw_outcome_summary(counts: dict) -> dict:
    """Summarise the raw 3-qubit outcomes before rejection sampling."""
    keys = [format(value, f"0{DICE_QUBITS}b") for value in range(2 ** DICE_QUBITS)]
    raw = zero_filled_counts(counts, keys)
    total = sum(raw.values())
    percentages = counts_to_percentages(raw)
    rejected_shots = sum(
        raw[bits] for bits in keys if bitstring_to_int(bits) >= DICE_FACES
    )
    return {
        "counts": raw,
        "percentages": percentages,
        "total": total,
        "rejected_shots": rejected_shots,
        "accepted_shots": total - rejected_shots,
    }


def dice_explanation(result: dict, summary: dict, raw: dict) -> str:
    """Explain how the quantum dice run produced its results."""
    total = summary["total"]
    if total == 0:
        return "No dice rolls were completed."
    requested = result["rolls_requested"]
    shots = raw["total"]
    rounds = result["rounds"]
    faces = summary["counts"]
    top_face = max(faces, key=faces.get)
    roll_word = "roll" if requested == 1 else "rolls"
    shot_word = "shot" if shots == 1 else "shots"
    batch_word = "batch" if rounds == 1 else "batches"
    rejected = raw["rejected_shots"]
    text = (
        "Three H gates put the three qubits into an equal superposition, so the "
        "8 bitstrings (000 to 111) each have an ideal chance of 1/8 (12.5%). "
        "Values 0 to 5 become dice faces 1 to 6. Values 6 (110) and 7 (111) are "
        f"rejected and rolled again. To get {requested} valid {roll_word}, the "
        f"simulator ran {shots} {shot_word} in {rounds} {batch_word}; "
        f"{rejected} {shot_word} ({rejected / shots * 100.0:.1f}%) were rejected "
        "and rolled again. "
        f"After rejection, each face has an ideal chance of 1/6 (about 16.67%). "
        f"Face {top_face} came up most often ({faces[top_face]} times, "
        f"{summary['percentages'][top_face]:.1f}%)."
    )
    if total < 30:
        text += (
            " With a small number of rolls, the counts can look uneven. "
            "Roll 60 or more times to see the pattern."
        )
    if not result["completed"]:
        text += (
            " The simulator did not finish all requested rolls within the batch "
            "limit. Press the button again."
        )
    return text

"""Turn stored evidence into transparent rankings and stability comparisons."""

from typing import Any, Iterable


def ranked_rows(rows: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Rank model-condition rows by long-run acceptability under a two-state CTMC."""
    calculated = []
    for source in rows:
        row = dict(source)
        # The observed fraction describes raw history; it is evidence, not the ranking score.
        total = row["acceptable_duration_ms"] + row["unacceptable_duration_ms"]
        row["acceptable_fraction"] = None if total == 0 else row["acceptable_duration_ms"] / total
        # Both states need observed time before their outgoing transition rates are meaningful.
        if row["acceptable_duration_ms"] <= 0 or row["unacceptable_duration_ms"] <= 0:
            row["stationary_acceptable_probability"] = None
        else:
            to_unacceptable_rate = row["acceptable_to_unacceptable_transition_count"] / row["acceptable_duration_ms"]
            to_acceptable_rate = row["unacceptable_to_acceptable_transition_count"] / row["unacceptable_duration_ms"]
            total_rate = to_unacceptable_rate + to_acceptable_rate
            row["stationary_acceptable_probability"] = None if total_rate == 0 else to_acceptable_rate / total_rate
        calculated.append(row)
    # Unknown scores sort last; identifiers make equal scores deterministic across reports.
    calculated.sort(key=lambda row: (row["stationary_acceptable_probability"] is None, -(row["stationary_acceptable_probability"] or 0), row["model_id"], row["condition_id"]))
    previous, rank = object(), 0
    for index, row in enumerate(calculated, 1):
        if row["stationary_acceptable_probability"] != previous:
            rank, previous = index, row["stationary_acceptable_probability"]
        row["rank"] = None if row["stationary_acceptable_probability"] is None else rank
    return calculated


def compare_rankings(left: Iterable[dict[str, Any]], right: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Show rank movement for combinations with usable evidence in both variants."""
    left_by_key = {(row["model_id"], row["condition_id"]): row for row in ranked_rows(left)}
    right_by_key = {(row["model_id"], row["condition_id"]): row for row in ranked_rows(right)}
    # The current reporting policy calls movement of two or more places material.
    return [{"model_id": key[0], "condition_id": key[1], "left_rank": left_by_key[key]["rank"], "right_rank": right_by_key[key]["rank"], "rank_change": right_by_key[key]["rank"] - left_by_key[key]["rank"], "material_change": abs(right_by_key[key]["rank"] - left_by_key[key]["rank"]) >= 2} for key in sorted(set(left_by_key) & set(right_by_key)) if left_by_key[key]["rank"] is not None and right_by_key[key]["rank"] is not None]

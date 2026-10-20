"""Derived report calculations."""

from typing import Any, Iterable


def ranked_rows(rows: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Rank rows by the acceptable state's two-state CTMC stationary probability."""
    calculated = []
    for source in rows:
        row = dict(source)
        total = row["acceptable_duration_ms"] + row["unacceptable_duration_ms"]
        row["acceptable_fraction"] = None if total == 0 else row["acceptable_duration_ms"] / total
        if row["acceptable_duration_ms"] <= 0 or row["unacceptable_duration_ms"] <= 0:
            row["stationary_acceptable_probability"] = None
        else:
            to_unacceptable_rate = row["acceptable_to_unacceptable_transition_count"] / row["acceptable_duration_ms"]
            to_acceptable_rate = row["unacceptable_to_acceptable_transition_count"] / row["unacceptable_duration_ms"]
            total_rate = to_unacceptable_rate + to_acceptable_rate
            row["stationary_acceptable_probability"] = None if total_rate == 0 else to_acceptable_rate / total_rate
        calculated.append(row)
    calculated.sort(key=lambda row: (row["stationary_acceptable_probability"] is None, -(row["stationary_acceptable_probability"] or 0), row["model_id"], row["condition_id"]))
    previous, rank = object(), 0
    for index, row in enumerate(calculated, 1):
        if row["stationary_acceptable_probability"] != previous:
            rank, previous = index, row["stationary_acceptable_probability"]
        row["rank"] = None if row["stationary_acceptable_probability"] is None else rank
    return calculated


def compare_rankings(left: Iterable[dict[str, Any]], right: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    left_by_key = {(row["model_id"], row["condition_id"]): row for row in ranked_rows(left)}
    right_by_key = {(row["model_id"], row["condition_id"]): row for row in ranked_rows(right)}
    return [{"model_id": key[0], "condition_id": key[1], "left_rank": left_by_key[key]["rank"], "right_rank": right_by_key[key]["rank"], "rank_change": right_by_key[key]["rank"] - left_by_key[key]["rank"], "material_change": abs(right_by_key[key]["rank"] - left_by_key[key]["rank"]) >= 2} for key in sorted(set(left_by_key) & set(right_by_key)) if left_by_key[key]["rank"] is not None and right_by_key[key]["rank"] is not None]

"""Derived report calculations."""

from typing import Any, Iterable


def ranked_rows(rows: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    calculated = []
    for source in rows:
        row = dict(source)
        total = row["acceptable_duration_ms"] + row["unacceptable_duration_ms"]
        row["acceptable_fraction"] = None if total == 0 else row["acceptable_duration_ms"] / total
        calculated.append(row)
    calculated.sort(key=lambda row: (row["acceptable_fraction"] is None, -(row["acceptable_fraction"] or 0), row["model_id"], row["condition_id"]))
    previous, rank = object(), 0
    for index, row in enumerate(calculated, 1):
        if row["acceptable_fraction"] != previous:
            rank, previous = index, row["acceptable_fraction"]
        row["rank"] = None if row["acceptable_fraction"] is None else rank
    return calculated


def compare_rankings(left: Iterable[dict[str, Any]], right: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    left_by_key = {(row["model_id"], row["condition_id"]): row for row in ranked_rows(left)}
    right_by_key = {(row["model_id"], row["condition_id"]): row for row in ranked_rows(right)}
    return [{"model_id": key[0], "condition_id": key[1], "left_rank": left_by_key[key]["rank"], "right_rank": right_by_key[key]["rank"], "rank_change": right_by_key[key]["rank"] - left_by_key[key]["rank"], "material_change": abs(right_by_key[key]["rank"] - left_by_key[key]["rank"]) >= 2} for key in sorted(set(left_by_key) & set(right_by_key)) if left_by_key[key]["rank"] is not None and right_by_key[key]["rank"] is not None]

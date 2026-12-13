"""Unit coverage for ranking meaning and cross-variant comparison policy."""

from automation_model_evaluation.reports import compare_rankings, ranked_rows


def row(model_id: str, condition_id: str, acceptable: int, unacceptable: int) -> dict:
    """Build a minimal observed model-condition row for report tests."""
    return {
        "control_id": "light",
        "model_id": model_id,
        "condition_id": condition_id,
        "evaluation_variant_id": "strict",
        "acceptable_duration_ms": acceptable,
        "unacceptable_duration_ms": unacceptable,
        "acceptable_to_unacceptable_transition_count": 1,
        "unacceptable_to_acceptable_transition_count": 1,
    }


def test_ranked_rows_orders_model_condition_combinations() -> None:
    """Higher long-run acceptable probability receives the better rank."""
    rows = ranked_rows([row("a", "night", 9, 1), row("b", "cold", 4, 1)])

    assert [(item["model_id"], item["condition_id"], item["rank"]) for item in rows] == [
        ("a", "night", 1),
        ("b", "cold", 2),
    ]


def test_ranked_rows_uses_stationary_distribution_not_occupancy() -> None:
    """Ranking reflects inferred transition behavior rather than raw occupancy."""
    occupancy_leader = row("occupancy", "night", 90, 10)
    occupancy_leader["acceptable_to_unacceptable_transition_count"] = 9
    occupancy_leader["unacceptable_to_acceptable_transition_count"] = 1
    stationary_leader = row("stationary", "night", 80, 20)
    stationary_leader["acceptable_to_unacceptable_transition_count"] = 1
    stationary_leader["unacceptable_to_acceptable_transition_count"] = 4

    rows = ranked_rows([occupancy_leader, stationary_leader])

    assert rows[0]["model_id"] == "stationary"
    assert rows[0]["stationary_acceptable_probability"] == 16 / 17


def test_compare_rankings_marks_two_position_change_material() -> None:
    """The stability report flags movement of at least two rank positions."""
    left = [row("a", "night", 9, 1), row("b", "cold", 8, 2), row("c", "hot", 7, 3)]
    right = [row("a", "night", 7, 3), row("b", "cold", 8, 2), row("c", "hot", 9, 1)]

    comparison = compare_rankings(left, right)

    assert comparison[0]["material_change"] is True
    assert comparison[2]["material_change"] is True

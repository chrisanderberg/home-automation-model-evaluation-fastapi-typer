"""Provide human-readable reports while treating the HTTP API as the contract."""

import json
from urllib.parse import quote, urlencode
from urllib.request import urlopen

import typer

from automation_model_evaluation.reports import compare_rankings

app = typer.Typer(no_args_is_help=True)


@app.command()
def version() -> None:
    """Print the CLI version."""
    typer.echo("automation-model-evaluation 0.1.0")


@app.command()
def report(control_id: str, variant_id: str, api_url: str = "http://127.0.0.1:8000") -> None:
    """Display model-condition ranks for one control and evaluation variant."""
    rows = fetch_rows(control_id, variant_id, api_url)
    typer.echo("rank\tmodel\tcondition\tstationary acceptable probability")
    for row in rows:
        score = row["stationary_acceptable_probability"]
        typer.echo("{}\t{}\t{}\t{}".format(row["rank"] or "n/a", row["model_id"], row["condition_id"], "n/a" if score is None else "{:.3f}".format(score)))


def fetch_rows(control_id: str, variant_id: str, api_url: str) -> list[dict]:
    """Obtain report data through the same public API available to other clients."""
    query = urlencode({"evaluation_variant_id": variant_id, "ranked": "true"})
    try:
        url = api_url.rstrip("/") + "/controls/" + quote(control_id, safe="") + "/aggregates?" + query
        with urlopen(url, timeout=10) as response:
            rows = json.loads(response.read().decode())
    except (OSError, ValueError) as exc:
        raise typer.BadParameter("could not fetch aggregate data: " + str(exc)) from exc
    return rows


@app.command()
def stability(control_id: str, left_variant_id: str, right_variant_id: str, api_url: str = "http://127.0.0.1:8000") -> None:
    """Show whether model-condition ranks materially change between variants."""
    comparisons = compare_rankings(fetch_rows(control_id, left_variant_id, api_url), fetch_rows(control_id, right_variant_id, api_url))
    typer.echo("model\tcondition\tleft rank\tright rank\tchange\tmaterial")
    for item in comparisons:
        typer.echo("{}\t{}\t{}\t{}\t{}\t{}".format(item["model_id"], item["condition_id"], item["left_rank"], item["right_rank"], item["rank_change"], item["material_change"]))


def main() -> None:
    """Run the reporting CLI."""
    app()

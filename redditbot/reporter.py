import json
from datetime import datetime
from pathlib import Path

from rich.console import Console
from rich.table import Table
from rich import box

console = Console()


def _barrier_color(barrier: str) -> str:
    return {"low": "green", "medium": "yellow", "high": "red"}.get(barrier, "white")


def print_table(opportunities: list[dict], min_score: float = 0.0) -> None:
    filtered = [o for o in opportunities if o.get("opportunity_score", 0) >= min_score]
    if not filtered:
        console.print("[yellow]No opportunities found above the minimum score.[/yellow]")
        return

    table = Table(
        title=f"Kerala Business Opportunities — Top {len(filtered)}",
        box=box.ROUNDED,
        show_lines=True,
    )
    table.add_column("#", style="bold", width=3)
    table.add_column("Score", width=6)
    table.add_column("Type", width=10)
    table.add_column("Demand Signal", width=30)
    table.add_column("Business Concept", width=35)
    table.add_column("First Sale Model", width=30)
    table.add_column("Barrier", width=8)
    table.add_column("Subreddit", width=12)
    table.add_column("Link", width=20)

    for rank, opp in enumerate(filtered, 1):
        barrier = opp.get("barrier_to_entry", "?")
        color = _barrier_color(barrier)
        table.add_row(
            str(rank),
            str(opp.get("opportunity_score", 0)),
            opp.get("opportunity_type", ""),
            opp.get("demand_signal", "")[:80],
            opp.get("business_concept", "")[:90],
            opp.get("first_sale_model", "")[:75],
            f"[{color}]{barrier}[/{color}]",
            f"r/{opp.get('subreddit', '')}",
            opp.get("url", ""),
        )

    console.print(table)


def save_json(opportunities: list[dict], output_path: str | None = None) -> Path:
    if output_path:
        path = Path(output_path)
    else:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = Path(f"opportunities_{stamp}.json")

    data = {
        "generated_at": datetime.now().isoformat(),
        "count": len(opportunities),
        "opportunities": opportunities,
    }
    path.write_text(json.dumps(data, indent=2))
    return path


def print_summary(total_scanned: int, total_found: int, top_score: float) -> None:
    console.print(
        f"\n[bold]Summary:[/bold] Scanned [cyan]{total_scanned}[/cyan] posts, "
        f"found [green]{total_found}[/green] opportunities. "
        f"Top score: [yellow]{top_score}[/yellow]\n"
    )

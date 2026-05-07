from pathlib import Path

import typer
from rich.console import Console

from app.agents.debrief_agent import DebriefAgent
from app.agents.proposal_agent import ProposalAgent
from app.core.persistence import (
    save_json,
    save_markdown,
)

app = typer.Typer()

console = Console()


@app.command()
def run(
    transcript: str = "a",
):

    intake_text = Path("data/intake.md").read_text()

    transcript_file = f"data/transcript_{transcript}.md"

    transcript_text = Path(transcript_file).read_text()

    console.print("[bold blue]Running Debrief Agent...[/bold blue]")

    matrix = DebriefAgent.run(
        intake_text=intake_text,
        transcript_text=transcript_text,
    )

    matrix_path = f"app/runs/transcript_{transcript}/matrix.json"

    save_json(
        matrix_path,
        matrix.model_dump(),
    )

    console.print("[green]Matrix generated[/green]")

    console.print("[bold blue]Running Proposal Agent...[/bold blue]")

    proposal = ProposalAgent.run(
        intake_text=intake_text,
        matrix_json=matrix.model_dump(),
    )

    proposal_path = f"app/runs/transcript_{transcript}/proposal.md"

    save_markdown(
        proposal_path,
        proposal,
    )

    console.print("[green]Proposal generated[/green]")


if __name__ == "__main__":
    app()

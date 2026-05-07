from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel

from app.agents.debrief_agent import DebriefAgent
from app.agents.proposal_agent import ProposalAgent
from app.agents.review_agent import ReviewAgent
from app.core.persistence import (
    save_json,
    save_markdown,
)

app = typer.Typer()

console = Console()

MAX_ITERATIONS = 5


@app.command()
def run(
    transcript: str = "a",
):

    intake_text = Path("data/intake.md").read_text()

    transcript_file = f"data/transcript_{transcript}.md"

    transcript_text = Path(transcript_file).read_text()

    run_dir = f"app/runs/transcript_{transcript}"

    console.print("[bold blue]Running Debrief Agent...[/bold blue]")

    matrix = DebriefAgent.run(
        intake_text=intake_text,
        transcript_text=transcript_text,
    )

    save_json(
        f"{run_dir}/matrix.json",
        matrix.model_dump(),
    )

    console.print("[green]Matrix generated[/green]")

    feedback_history = []

    repeat_issue_counter = {}

    for iteration in range(1, MAX_ITERATIONS + 1):

        console.print(f"\\n[bold yellow]" f"Iteration {iteration}" f"[/bold yellow]")

        proposal = ProposalAgent.run(
            intake_text=intake_text,
            matrix_json=matrix.model_dump(),
            prior_feedback=str(feedback_history),
        )

        proposal_path = f"{run_dir}/proposal_v{iteration}.md"

        save_markdown(
            proposal_path,
            proposal,
        )

        review = ReviewAgent.critique(
            proposal_markdown=proposal,
            matrix_json=matrix.model_dump(),
            prior_feedback=str(feedback_history),
        )

        review_path = f"{run_dir}/review_v{iteration}.json"

        save_json(
            review_path,
            review.model_dump(),
        )

        console.print(
            Panel.fit(
                review.model_dump_json(indent=2),
                title="Structured Review",
            )
        )

        # Repeat issue detection
        for issue in review.issues:

            key = issue.description

            repeat_issue_counter[key] = repeat_issue_counter.get(key, 0) + 1

            if issue.severity == "high" and repeat_issue_counter[key] >= 2:

                console.print(
                    "[red]" "Repeated high-severity " "issue detected." "[/red]"
                )

                return

        if review.recommendation == "approve":

            console.print("[bold green]" "Proposal approved." "[/bold green]")

            return

        human_feedback = input("\\nEnter feedback " "(or type APPROVE): ")

        if human_feedback.strip().lower() == "approve":

            console.print("[bold green]" "Human approved proposal." "[/bold green]")

            return

        translated_feedback = ReviewAgent.translate_feedback(human_feedback)

        feedback_history.append(translated_feedback)

        save_json(
            (f"{run_dir}/" f"feedback_v{iteration}.json"),
            translated_feedback,
        )

    console.print("[bold red]" "Max iterations reached." "[/bold red]")


if __name__ == "__main__":
    app()

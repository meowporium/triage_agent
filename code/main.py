"""
main.py — CLI entry point for the Multi-Domain Support Triage Agent.

Usage:
    python main.py --input support_issues.csv --output output.csv
    python main.py --input support_issues.csv --output output.csv --log agent_log.txt
    python main.py --demo   (runs on built-in demo tickets)
"""

import os
import sys
import argparse
import time
import pandas as pd

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeElapsedColumn
from rich.panel   import Panel
from rich.table   import Table
from rich import box

# Local modules
from config    import CORPUS_DIR, LOG_FILE
from utils     import load_corpus
from retriever import HybridRetriever
from classifier import EnsembleClassifier
from triage    import TriageAgent
from logger    import TriageLogger
import corpus_builder

console = Console()


# ── Demo tickets ──────────────────────────────────────────────────────────────

DEMO_TICKETS = [
    {"ticket_id": "T001", "issue": "I cannot log into my HackerRank account. I tried resetting my password but never received the email."},
    {"ticket_id": "T002", "issue": "My Visa card was declined at an international merchant. I am traveling in Europe and need this resolved ASAP."},
    {"ticket_id": "T003", "issue": "I am getting HTTP 429 errors when calling the Claude API. My rate limits seem too low for production."},
    {"ticket_id": "T004", "issue": "Someone made an unauthorized transaction on my Visa card. I did not authorize this charge of $450."},
    {"ticket_id": "T005", "issue": "The coding test I was taking crashed mid-way through. The browser froze and I lost my answers. Can the recruiter extend my test?"},
    {"ticket_id": "T006", "issue": "I need a refund for my HackerRank for Work subscription. We decided not to proceed with the platform."},
    {"ticket_id": "T007", "issue": "How do I set up SSO for my Anthropic enterprise account? We use Okta as our identity provider."},
    {"ticket_id": "T008", "issue": "My Visa card was stolen. I need to block it immediately and get an emergency replacement."},
    {"ticket_id": "T009", "issue": "What is your GDPR compliance policy for data stored through the Claude API?"},
    {"ticket_id": "T010", "issue": "The proctoring camera on HackerRank is not detecting my face during the assessment. What should I do?"},
]


# ── Helpers ───────────────────────────────────────────────────────────────────

def print_banner():
    console.print(Panel.fit(
        "[bold cyan]Multi-Domain Support Triage Agent[/bold cyan]\n"
        "[dim]HackerRank · Anthropic Claude · Visa Inc.[/dim]",
        border_style="cyan",
    ))


def print_result_table(results: list):
    table = Table(
        title="[bold]Triage Results[/bold]",
        box=box.ROUNDED,
        show_lines=True,
        header_style="bold magenta",
    )
    table.add_column("Ticket",      style="cyan",    width=8)
    table.add_column("Domain",      style="blue",    width=12)
    table.add_column("Request",     style="yellow",  width=18)
    table.add_column("Product",     style="green",   width=15)
    table.add_column("Decision",    style="bold",    width=10)
    table.add_column("Confidence",  style="white",   width=10)

    for r in results:
        decision_style = "[bold red]ESCALATE[/bold red]" if r["decision"] == "escalate" else "[bold green]REPLY[/bold green]"
        conf_color = "green" if r["confidence"] > 0.65 else ("yellow" if r["confidence"] > 0.42 else "red")
        table.add_row(
            r["ticket_id"],
            r["domain"],
            r["request_type"],
            r["product_area"],
            decision_style,
            f"[{conf_color}]{r['confidence']:.3f}[/{conf_color}]",
        )
    console.print(table)


def print_stats(results: list):
    total     = len(results)
    escalated = sum(1 for r in results if r["decision"] == "escalate")
    replied   = total - escalated
    avg_conf  = sum(r["confidence"] for r in results) / max(total, 1)

    domains = {}
    for r in results:
        d = r["domain"]
        domains[d] = domains.get(d, 0) + 1

    console.print(Panel(
        f"[bold]Total Tickets:[/bold] {total}  "
        f"[bold green]Auto-Replied:[/bold green] {replied}  "
        f"[bold red]Escalated:[/bold red] {escalated}  "
        f"[bold white]Avg Confidence:[/bold white] {avg_conf:.3f}\n"
        + "  ".join(f"[cyan]{d}[/cyan]:{c}" for d, c in sorted(domains.items())),
        title="[bold]Session Stats[/bold]",
        border_style="green",
    ))


# ── Main ──────────────────────────────────────────────────────────────────────

def run(input_csv: str | None, output_csv: str, log_path: str, demo: bool):
    print_banner()

    # ── Ensure corpus exists ───────────────────────────────────────────────
    if not os.path.isdir(CORPUS_DIR) or not any(
        os.listdir(os.path.join(CORPUS_DIR, d))
        for d in os.listdir(CORPUS_DIR)
        if os.path.isdir(os.path.join(CORPUS_DIR, d))
    ):
        console.print("[yellow]Building support corpus…[/yellow]")
        corpus_builder.build_corpus(CORPUS_DIR)

    # ── Load tickets ───────────────────────────────────────────────────────
    if demo:
        tickets = DEMO_TICKETS
        console.print(f"[cyan]Running on {len(tickets)} demo tickets…[/cyan]")
    else:
        df = pd.read_csv(input_csv)
        # Support both 'issue' and 'text' column names
        text_col = "issue" if "issue" in df.columns else (
            "text" if "text" in df.columns else df.columns[-1]
        )
        id_col = "ticket_id" if "ticket_id" in df.columns else (
            "id" if "id" in df.columns else None
        )
        tickets = []
        for i, row in df.iterrows():
            tid = str(row[id_col]) if id_col else f"T{i+1:04d}"
            tickets.append({"ticket_id": tid, "issue": str(row[text_col])})
        console.print(f"[cyan]Loaded {len(tickets)} tickets from {input_csv}[/cyan]")

    # ── Boot agents ────────────────────────────────────────────────────────
    with console.status("[bold green]Loading support corpus & building index…[/bold green]"):
        docs = load_corpus(CORPUS_DIR)
        console.print(f"  [dim]Corpus: {len(docs)} documents loaded[/dim]")

    with console.status("[bold green]Initializing retrieval engine (BM25 + FAISS + fuzzy)…[/bold green]"):
        retriever = HybridRetriever(docs)

    with console.status("[bold green]Initializing ensemble classifier…[/bold green]"):
        classifier = EnsembleClassifier()

    agent  = TriageAgent(retriever, classifier)
    logger = TriageLogger(log_path)

    console.print("[bold green]✓ All systems ready![/bold green]\n")

    # ── Process tickets ────────────────────────────────────────────────────
    results = []
    t0      = time.time()

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TimeElapsedColumn(),
        console=console,
    ) as progress:
        task = progress.add_task("[cyan]Processing tickets…", total=len(tickets))
        for ticket in tickets:
            progress.update(task, description=f"[cyan]Ticket {ticket['ticket_id']}…")
            result = agent.process(ticket["ticket_id"], ticket["issue"])
            logger.log_ticket(result)
            results.append(result)
            progress.advance(task)

    elapsed = time.time() - t0

    # ── Write CSV ──────────────────────────────────────────────────────────
    CSV_COLS = ["ticket_id", "domain", "request_type", "product_area",
                "decision", "confidence", "source_docs", "response"]
    pd.DataFrame([{k: r[k] for k in CSV_COLS} for r in results]).to_csv(
        output_csv, index=False
    )

    # ── Write log summary ──────────────────────────────────────────────────
    logger.log_summary(results)

    # ── Display results ────────────────────────────────────────────────────
    console.print()
    print_result_table(results)
    console.print()
    print_stats(results)
    console.print(
        f"\n[bold green]✓ Done![/bold green]  "
        f"[dim]{len(results)} tickets in {elapsed:.1f}s[/dim]\n"
        f"  📄 Output  → [cyan]{output_csv}[/cyan]\n"
        f"  📋 Log     → [cyan]{log_path}[/cyan]"
    )


# ── CLI ───────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Multi-Domain Support Triage Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --demo
  python main.py --input support_issues.csv --output output.csv
  python main.py --input tickets.csv --output preds.csv --log session.txt
        """,
    )
    parser.add_argument("--input",  "-i", help="Input CSV with columns: ticket_id, issue")
    parser.add_argument("--output", "-o", default="output.csv", help="Output predictions CSV")
    parser.add_argument("--log",    "-l", default=LOG_FILE,     help="Log file path")
    parser.add_argument("--demo",   action="store_true",         help="Run on built-in demo tickets")

    args = parser.parse_args()

    if not args.demo and not args.input:
        console.print("[red]Error: provide --input or use --demo[/red]")
        parser.print_help()
        sys.exit(1)

    run(
        input_csv=args.input,
        output_csv=args.output,
        log_path=args.log,
        demo=args.demo,
    )


if __name__ == "__main__":
    main()

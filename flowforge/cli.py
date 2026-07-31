"""FlowForge CLI — recall, remember, diagnose, stats."""

from __future__ import annotations

import sys
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.syntax import Syntax
from rich import box

from . import __version__
from .config import PATTERNS_DIR, METRICS_FILE, SIMILARITY_THRESHOLD
from .pattern import Pattern
from .store import PatternStore
from .matcher import PatternMatcher
from .diagnoser import diagnose_failure
from .metrics import MetricsTracker

console = Console()


def _store() -> PatternStore:
    return PatternStore(PATTERNS_DIR)


def _metrics() -> MetricsTracker:
    return MetricsTracker(METRICS_FILE)


@click.group()
@click.version_option(__version__, prog_name="flowforge")
def main() -> None:
    """FlowForge — Team engineering pattern memory.

    Learn from failures. Never re-solve the same problem.
    """


@main.command()
@click.argument("query")
def recall(query: str) -> None:
    """Search known patterns for a failure you've seen before."""
    store = _store()
    results = store.search(query)

    if not results:
        console.print(f"[yellow]No patterns found for:[/yellow] {query}")
        console.print("Try 'flowforge diagnose' to analyze a new failure.")
        return

    console.print(f"\n[green]Found {len(results)} matching pattern(s):[/green]\n")
    for p in results:
        _print_pattern(p)


@main.command()
@click.option("--title", "-t", required=True, help="Short title for the pattern")
@click.option("--trigger-type", "-T", default="ci_failure",
              type=click.Choice(["ci_failure", "build_error", "test_failure", "lint_error", "config_error"]))
@click.option("--log-pattern", "-l", required=True, help="Substring or regex that identifies this failure in logs")
@click.option("--cause", "-c", required=True, help="Root cause explanation")
@click.option("--fix", "-f", required=True, help="Fix description")
@click.option("--tag", "-g", multiple=True, help="Tags (repeatable)")
@click.option("--context", "-x", multiple=True, help="Repo names or file paths (repeatable)")
@click.option("--author", "-a", default="", help="Your name")
def remember(title: str, trigger_type: str, log_pattern: str, cause: str,
             fix: str, tag: tuple, context: tuple, author: str) -> None:
    """Save a new pattern from a failure you just solved."""
    store = _store()
    pattern = Pattern(
        id="",
        title=title,
        trigger_type=trigger_type,
        log_pattern=log_pattern,
        cause=cause,
        fix_description=fix,
        tags=list(tag),
        contexts=list(context),
        created_by=author,
    )
    path = store.save(pattern)
    metrics = _metrics()
    metrics.set_pattern_count(store.count())

    console.print(f"\n[green]Pattern saved:[/green] {pattern.id}")
    console.print(f"[dim]File: {path}[/dim]\n")
    _print_pattern(pattern)


@main.command()
@click.option("--file", "-f", type=click.Path(exists=True), help="Read CI log from file")
@click.option("--repo", "-r", default="", help="Repository name")
@click.option("--ci", default="", help="CI system (github-actions, tekton, gitlab-ci)")
@click.option("--save/--no-save", default=True, help="Save the diagnosed pattern")
def diagnose(file: str | None, repo: str, ci: str, save: bool) -> None:
    """Diagnose a CI failure — check memory first, then use AI for new failures."""
    if file:
        log_text = Path(file).read_text()
    else:
        if sys.stdin.isatty():
            console.print("[yellow]Paste CI log (Ctrl+D when done):[/yellow]")
        log_text = sys.stdin.read()

    if not log_text.strip():
        console.print("[red]No log input provided.[/red]")
        raise SystemExit(1)

    store = _store()
    matcher = PatternMatcher(store, threshold=SIMILARITY_THRESHOLD)
    metrics = _metrics()

    result = matcher.best_match(log_text)

    if result:
        result.pattern.record_match()
        store.save(result.pattern)
        metrics.record_match(tokens_saved=result.pattern.estimated_tokens_per_diagnosis)

        console.print(Panel(
            f"[green bold]KNOWN PATTERN[/green bold] (confidence: {result.confidence:.0%})\n\n"
            f"[bold]{result.pattern.title}[/bold]\n\n"
            f"[dim]Matched on:[/dim] {result.matched_line[:120]}\n\n"
            f"[yellow]Cause:[/yellow] {result.pattern.cause}\n\n"
            f"[cyan]Fix:[/cyan] {result.pattern.fix_description}\n\n"
            f"[green]Tokens saved: {result.pattern.estimated_tokens_per_diagnosis}[/green] "
            f"(this pattern has been matched {result.pattern.match_count} time(s))",
            title="FlowForge",
            border_style="green",
        ))
        if result.pattern.fix_steps:
            console.print("\n[bold]Fix steps:[/bold]")
            for i, step in enumerate(result.pattern.fix_steps, 1):
                console.print(f"  {i}. {step}")
        return

    console.print("[yellow]No matching pattern found. Running AI diagnosis...[/yellow]\n")

    pattern = diagnose_failure(log_text, repo_name=repo, ci_system=ci)
    if pattern is None:
        console.print("[red]AI diagnosis failed. Check your GEMINI_API_KEY (or ANTHROPIC_API_KEY).[/red]")
        raise SystemExit(1)

    tokens_used = pattern.estimated_tokens_per_diagnosis
    metrics.record_new_diagnosis(tokens_used=tokens_used)

    console.print(Panel(
        f"[yellow bold]NEW FAILURE DIAGNOSED[/yellow bold]\n\n"
        f"[bold]{pattern.title}[/bold]\n\n"
        f"[yellow]Cause:[/yellow] {pattern.cause}\n\n"
        f"[cyan]Fix:[/cyan] {pattern.fix_description}\n\n"
        f"[dim]Tokens used for diagnosis: {tokens_used}[/dim]",
        title="FlowForge",
        border_style="yellow",
    ))

    if pattern.fix_steps:
        console.print("\n[bold]Fix steps:[/bold]")
        for i, step in enumerate(pattern.fix_steps, 1):
            console.print(f"  {i}. {step}")

    if save:
        path = store.save(pattern)
        metrics.set_pattern_count(store.count())
        console.print(f"\n[green]Pattern saved for future matches:[/green] {path}")
        console.print("[dim]Next time this failure occurs, FlowForge will recognize it instantly (zero tokens).[/dim]")
    else:
        console.print("\n[dim]Pattern not saved (use --save to persist).[/dim]")


@main.command()
def stats() -> None:
    """Show FlowForge usage statistics and token savings."""
    store = _store()
    metrics = _metrics()
    summary = metrics.summary()

    table = Table(
        title="FlowForge Stats",
        box=box.ROUNDED,
        show_header=False,
        title_style="bold cyan",
    )
    table.add_column("Metric", style="bold")
    table.add_column("Value", justify="right")

    table.add_row("Patterns in memory", str(summary["unique_patterns"]))
    table.add_row("Total failures seen", str(summary["failures_seen"]))
    table.add_row("Known pattern matches", str(summary["patterns_matched"]))
    table.add_row("New diagnoses (AI)", str(summary["new_diagnoses"]))
    table.add_row("Auto-fixes applied", str(summary["auto_fixes"]))
    table.add_row("Pattern match rate", summary["match_rate"])
    table.add_row("", "")
    table.add_row("Tokens used (AI diagnoses)", f"{summary['tokens_used']:,}")
    table.add_row("Tokens saved (known matches)", f"{summary['tokens_saved']:,}")
    net = summary["net_token_savings"]
    style = "green" if net > 0 else "red"
    table.add_row("Net token savings", f"[{style}]{net:,}[/{style}]")

    console.print()
    console.print(table)

    if store.count() > 0:
        console.print("\n[bold]Top patterns by match count:[/bold]\n")
        top = sorted(store.all(), key=lambda p: p.match_count, reverse=True)[:5]
        for p in top:
            console.print(f"  [{p.match_count:3d}x] {p.title} [dim]({p.id})[/dim]")
    console.print()


@main.command(name="list")
def list_patterns() -> None:
    """List all stored patterns."""
    store = _store()
    patterns = store.all()

    if not patterns:
        console.print("[yellow]No patterns stored yet.[/yellow]")
        console.print("Use 'flowforge remember' or 'flowforge diagnose' to add patterns.")
        return

    table = Table(title=f"FlowForge Patterns ({len(patterns)})", box=box.ROUNDED)
    table.add_column("ID", style="dim")
    table.add_column("Title", style="bold")
    table.add_column("Type")
    table.add_column("Matches", justify="right")
    table.add_column("Tags", style="dim")

    for p in sorted(patterns, key=lambda x: x.match_count, reverse=True):
        table.add_row(
            p.id,
            p.title,
            p.trigger_type,
            str(p.match_count),
            ", ".join(p.tags[:3]),
        )

    console.print()
    console.print(table)
    console.print()


def _print_pattern(p: Pattern) -> None:
    console.print(Panel(
        f"[bold]{p.title}[/bold]\n"
        f"[dim]ID: {p.id} | Type: {p.trigger_type} | Matches: {p.match_count}[/dim]\n\n"
        f"[yellow]Trigger:[/yellow] {p.log_pattern}\n"
        f"[yellow]Cause:[/yellow] {p.cause}\n"
        f"[cyan]Fix:[/cyan] {p.fix_description}\n"
        + (f"[dim]Tags: {', '.join(p.tags)}[/dim]" if p.tags else ""),
        border_style="blue",
    ))


if __name__ == "__main__":
    main()

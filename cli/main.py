"""MetaGuardian CLI - Command-line interface for game economy analysis."""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

import click

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.services.pipeline import run_pipeline, load_sample_data


@click.group()
@click.version_option(version="1.0.0", prog_name="MetaGuardian")
def cli():
    """MetaGuardian - AI balance and abuse monitoring for game economies."""
    pass


@cli.command()
@click.option("--scenario", default="default", help="Scenario to analyze")
@click.option("--json-output", is_flag=True, help="Output raw JSON")
def scan(scenario: str, json_output: bool):
    """Run the full multi-agent analysis pipeline."""
    click.echo("🛡️  MetaGuardian - Launching multi-agent scan...\n")

    result = asyncio.run(run_pipeline(scenario=scenario))

    if json_output:
        click.echo(result.model_dump_json(indent=2))
        return

    click.echo(f"Pipeline ID: {result.pipeline_id}")
    click.echo(f"Duration: {result.duration_ms:.0f}ms")
    click.echo(f"Agents Run: {len(result.agents)}\n")

    click.echo("─" * 50)
    click.echo("📊 AGENT RESULTS")
    click.echo("─" * 50)
    for agent in result.agents:
        status_icon = "✅" if agent.status == "completed" else "❌"
        click.echo(f"  {status_icon} {agent.agent_name} ({agent.model}) - {agent.duration_ms:.0f}ms | {agent.tokens_used} tokens")

    click.echo(f"\n{'─' * 50}")
    click.echo("🔍 EXECUTIVE SUMMARY")
    click.echo("─" * 50)
    click.echo(f"\n{result.report.summary}\n")

    click.echo("Key Findings:")
    for finding in result.report.key_findings:
        click.echo(f"  • {finding}")

    click.echo("\nImmediate Actions:")
    for action in result.report.immediate_actions:
        click.echo(f"  🚨 {action}")

    click.echo(f"\n{'─' * 50}")
    click.echo(f"Risk Score: {result.report.risk_score}/100 | Health Index: {result.report.health_index}/100")
    click.echo(f"Total Tokens: {result.report.token_usage_total}")
    click.echo("─" * 50)


@cli.command()
@click.option("--format", "fmt", type=click.Choice(["text", "json"]), default="text")
def report(fmt: str):
    """Generate a detailed guardian report."""
    click.echo("🛡️  MetaGuardian - Generating Guardian Report...\n")

    result = asyncio.run(run_pipeline(scenario="default"))

    if fmt == "json":
        click.echo(json.dumps(result.report.model_dump(), indent=2))
        return

    report = result.report
    click.echo("=" * 60)
    click.echo("       METAGUARDIAN EXECUTIVE REPORT")
    click.echo("=" * 60)
    click.echo(f"\nTimestamp: {report.timestamp}")
    click.echo(f"Agents Deployed: {report.agents_run}")
    click.echo(f"Token Usage: {report.token_usage_total}")
    click.echo(f"\n{'─' * 60}")
    click.echo(f"\n📋 Summary:\n{report.summary}")
    click.echo(f"\n{'─' * 60}")
    click.echo("\n🎯 Key Findings:")
    for i, f in enumerate(report.key_findings, 1):
        click.echo(f"  {i}. {f}")
    click.echo(f"\n{'─' * 60}")
    click.echo("\n🚨 Immediate Actions Required:")
    for action in report.immediate_actions:
        click.echo(f"  → {action}")
    click.echo(f"\n{'─' * 60}")
    click.echo("\n📡 Ongoing Monitoring:")
    for rec in report.monitoring_recommendations:
        click.echo(f"  • {rec}")
    click.echo(f"\n{'=' * 60}")
    click.echo(f"  RISK: {report.risk_score}/100  |  HEALTH: {report.health_index}/100")
    click.echo("=" * 60)


@cli.command()
def demo():
    """Run a quick demo showing all pipeline stages."""
    click.echo("🛡️  MetaGuardian Demo Mode")
    click.echo("=" * 50)
    click.echo("\n🎮 Loading sample game economy data...")

    data = load_sample_data()
    click.echo(f"  • Currency supply: {data['game_economy']['currency_supply']['gold']:,} gold")
    click.echo(f"  • Players tracked: {len(data['players'])}")
    click.echo(f"  • Exploit signals: {len(data['exploit_signals'])}")
    click.echo(f"  • Market volume: {data['market_data']['total_volume_24h']:,}")

    click.echo("\n🤖 Launching 5-agent pipeline...")
    click.echo("  [1/5] Economy Monitor (deterministic)...")
    click.echo("  [2/5] Balance Checker (mimo-v2.5) ─┐")
    click.echo("  [3/5] Exploit Scanner (mimo-v2.5) ─┘ (parallel)")
    click.echo("  [4/5] Threat Assessor (mimo-v2.5pro)...")
    click.echo("  [5/5] Guardian Reporter (mimo-v2.5)...")

    result = asyncio.run(run_pipeline(scenario="default"))

    click.echo(f"\n✅ Pipeline complete in {result.duration_ms:.0f}ms")
    click.echo(f"\n{'─' * 50}")
    click.echo(f"  🔴 Risk Score: {result.report.risk_score}/100")
    click.echo(f"  🟢 Health Index: {result.report.health_index}/100")
    click.echo(f"  🔢 Total Tokens: {result.report.token_usage_total}")
    click.echo(f"{'─' * 50}")
    click.echo(f"\n{result.report.summary}")
    click.echo("\n🎬 Demo complete! Run 'metaguardian scan' for full analysis.")


if __name__ == "__main__":
    cli()

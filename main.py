#!/usr/bin/env python3
"""
News Trading Advisor - Main Entry Point
Analyzes news to provide day trading recommendations
"""
import argparse
import sys
import time
from datetime import datetime
from typing import List, Optional

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.layout import Layout
from rich.live import Live
from rich import box
from rich.text import Text

from src.utils import load_config, load_env_vars, format_confidence, format_signal, save_results, logger
from src.advisor import TradingAdvisor


console = Console()


def display_recommendation(rec, detailed: bool = False):
    """Display a single recommendation"""

    # Create main info table
    table = Table(show_header=False, box=box.ROUNDED, padding=(0, 1))
    table.add_column("Field", style="cyan", width=15)
    table.add_column("Value", style="white")

    table.add_row("Symbol", f"[bold]{rec.symbol}[/bold]")
    table.add_row("Signal", format_signal(rec.signal))
    table.add_row("Confidence", format_confidence(rec.confidence))
    table.add_row("Sentiment", f"{rec.sentiment_label} ({rec.sentiment:+.2f})")
    table.add_row("Articles", str(rec.article_count))

    console.print(table)
    console.print()

    # Reasoning
    console.print("[bold]Reasoning:[/bold]")
    console.print(f"  {rec.reasoning}")
    console.print()

    # Key insights
    if rec.key_insights and detailed:
        console.print("[bold]Key Insights:[/bold]")
        for insight in rec.key_insights:
            console.print(f"  • {insight}")
        console.print()

    # AI insights
    if rec.ai_insights and detailed:
        console.print("[bold]AI Analysis:[/bold]")
        console.print(Panel(rec.ai_insights, border_style="blue"))
        console.print()


def display_recommendations_table(recommendations: List):
    """Display recommendations in a summary table"""

    table = Table(title="Trading Recommendations", box=box.DOUBLE_EDGE)

    table.add_column("Symbol", justify="left", style="cyan", no_wrap=True)
    table.add_column("Signal", justify="center", no_wrap=True)
    table.add_column("Confidence", justify="center")
    table.add_column("Sentiment", justify="center")
    table.add_column("Articles", justify="center")
    table.add_column("Reasoning", justify="left")

    for rec in recommendations:
        table.add_row(
            f"[bold]{rec.symbol}[/bold]",
            format_signal(rec.signal),
            format_confidence(rec.confidence),
            f"{rec.sentiment_label}\n({rec.sentiment:+.2f})",
            str(rec.article_count),
            rec.reasoning[:80] + "..." if len(rec.reasoning) > 80 else rec.reasoning
        )

    console.print(table)


def display_market_overview(overview):
    """Display market overview"""

    # Create header
    timestamp = datetime.fromisoformat(overview['timestamp']).strftime("%Y-%m-%d %H:%M:%S")

    console.print(Panel.fit(
        f"[bold]Market Overview[/bold]\n{timestamp}",
        border_style="blue"
    ))
    console.print()

    # Market mood
    mood = overview['market_mood']
    mood_color = "green" if mood == "BULLISH" else "red" if mood == "BEARISH" else "yellow"

    console.print(f"Market Mood: [{mood_color}][bold]{mood}[/bold][/{mood_color}]")
    console.print(f"Average Sentiment: {overview['average_sentiment']:+.2f}")
    console.print(f"Average Confidence: {overview['average_confidence']:.1f}%")
    console.print()

    # Signal distribution
    dist = overview['signal_distribution']
    console.print(f"Signals: [green]BUY: {dist['buy']}[/green] | "
                 f"[red]SELL: {dist['sell']}[/red] | "
                 f"[yellow]HOLD: {dist['hold']}[/yellow]")
    console.print()


def run_advisor(
    symbols: Optional[List[str]] = None,
    detailed: bool = False,
    save: bool = False,
    overview: bool = False
):
    """Run the advisor once"""

    console.print("[bold blue]News Trading Advisor[/bold blue]")
    console.print("=" * 60)
    console.print()

    # Load configuration
    config = load_config()
    if not config:
        console.print("[red]Error: Could not load configuration[/red]")
        return

    api_keys = load_env_vars()

    # Initialize advisor
    console.print("[yellow]Initializing advisor...[/yellow]")
    advisor = TradingAdvisor(config, api_keys)
    console.print()

    # Get recommendations
    console.print("[yellow]Collecting and analyzing news...[/yellow]")
    console.print()

    if overview:
        # Get market overview
        market_overview = advisor.get_market_overview(symbols)
        display_market_overview(market_overview)

        # Display top recommendations
        recommendations = [
            type('Rec', (), rec)() for rec in market_overview['recommendations']
        ]
        if recommendations:
            console.print("[bold]Top Recommendations:[/bold]")
            console.print()
            display_recommendations_table(recommendations[:10])

        if save:
            filepath = save_results(market_overview)
            console.print()
            console.print(f"[green]Results saved to: {filepath}[/green]")

    else:
        # Get individual recommendations
        recommendations = advisor.get_recommendations(symbols)

        if not recommendations:
            console.print("[yellow]No recommendations available[/yellow]")
            return

        # Display
        if detailed:
            for i, rec in enumerate(recommendations):
                console.print(f"[bold blue]{'=' * 60}[/bold blue]")
                console.print(f"[bold]Recommendation {i + 1} of {len(recommendations)}[/bold]")
                console.print()
                display_recommendation(rec, detailed=True)
        else:
            display_recommendations_table(recommendations)

        if save:
            results = [rec.to_dict() for rec in recommendations]
            filepath = save_results(results)
            console.print()
            console.print(f"[green]Results saved to: {filepath}[/green]")

    console.print()
    console.print("[dim]Disclaimer: This is for educational purposes only. "
                 "Always do your own research before trading.[/dim]")


def run_continuous(
    symbols: Optional[List[str]] = None,
    interval: int = 300,
    detailed: bool = False
):
    """Run advisor continuously with updates"""

    console.print("[bold blue]News Trading Advisor - Continuous Mode[/bold blue]")
    console.print(f"Update interval: {interval} seconds")
    console.print("Press Ctrl+C to stop")
    console.print("=" * 60)
    console.print()

    try:
        while True:
            # Clear screen (optional)
            # console.clear()

            # Run advisor
            run_advisor(symbols, detailed=detailed, save=False, overview=True)

            # Wait
            console.print()
            console.print(f"[dim]Next update in {interval} seconds...[/dim]")
            time.sleep(interval)

    except KeyboardInterrupt:
        console.print()
        console.print("[yellow]Stopped by user[/yellow]")


def main():
    """Main entry point"""

    parser = argparse.ArgumentParser(
        description="News Trading Advisor - AI-powered trading recommendations based on news analysis"
    )

    parser.add_argument(
        '--symbols',
        type=str,
        help='Comma-separated list of symbols to analyze (e.g., AAPL,TSLA,BTC-USD)'
    )

    parser.add_argument(
        '--continuous',
        action='store_true',
        help='Run continuously with periodic updates'
    )

    parser.add_argument(
        '--interval',
        type=int,
        default=300,
        help='Update interval in seconds for continuous mode (default: 300)'
    )

    parser.add_argument(
        '--detailed',
        action='store_true',
        help='Show detailed analysis including key insights and AI analysis'
    )

    parser.add_argument(
        '--save',
        action='store_true',
        help='Save results to JSON file'
    )

    parser.add_argument(
        '--overview',
        action='store_true',
        help='Show market overview across all symbols'
    )

    parser.add_argument(
        '--version',
        action='version',
        version='News Trading Advisor 1.0.0'
    )

    args = parser.parse_args()

    # Parse symbols
    symbols = None
    if args.symbols:
        symbols = [s.strip().upper() for s in args.symbols.split(',')]

    # Run
    try:
        if args.continuous:
            run_continuous(symbols, args.interval, args.detailed)
        else:
            run_advisor(symbols, args.detailed, args.save, args.overview)

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        logger.exception("Unexpected error")
        sys.exit(1)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Demo script to test the News Trading Advisor without requiring API keys
Uses sample data to demonstrate functionality
"""
from datetime import datetime, timedelta
from rich.console import Console
from rich.table import Table
from rich import box

from src.news_collector import NewsArticle
from src.analyzer import SentimentAnalyzer
from src.utils import calculate_recency_score

console = Console()


def demo_sentiment_analysis():
    """Demo sentiment analysis on sample news"""
    console.print("[bold blue]Demo: Sentiment Analysis[/bold blue]")
    console.print("=" * 60)
    console.print()

    analyzer = SentimentAnalyzer()

    # Sample news headlines
    headlines = [
        ("Apple announces record-breaking iPhone sales", "AAPL"),
        ("Tesla faces major recall concerns", "TSLA"),
        ("Microsoft Azure shows strong growth", "MSFT"),
        ("NVIDIA plummets after disappointing earnings", "NVDA"),
        ("Amazon Prime Day drives massive revenue", "AMZN"),
        ("Google faces antitrust investigation", "GOOGL"),
        ("Meta shows strong user growth", "META"),
    ]

    table = Table(title="Sentiment Analysis Results", box=box.ROUNDED)
    table.add_column("Headline", style="cyan")
    table.add_column("Symbol", style="yellow")
    table.add_column("Sentiment", justify="center")
    table.add_column("Score", justify="center")

    for headline, symbol in headlines:
        score, label, phrases = analyzer.analyze_sentiment(headline)

        # Format sentiment with color
        if label == "POSITIVE":
            sentiment_str = f"[green]{label}[/green]"
        elif label == "NEGATIVE":
            sentiment_str = f"[red]{label}[/red]"
        else:
            sentiment_str = f"[yellow]{label}[/yellow]"

        table.add_row(headline, symbol, sentiment_str, f"{score:+.2f}")

    console.print(table)
    console.print()


def demo_news_article():
    """Demo NewsArticle class"""
    console.print("[bold blue]Demo: News Article Processing[/bold blue]")
    console.print("=" * 60)
    console.print()

    # Create sample articles
    articles = [
        NewsArticle(
            title="Apple's New AI Features Drive Strong iPhone Demand",
            description="Apple Inc. reported stronger-than-expected iPhone sales...",
            url="https://example.com/article1",
            source="Tech News",
            published_at=datetime.now() - timedelta(hours=2),
            content="Full article content here..."
        ),
        NewsArticle(
            title="Tesla Recalls 2 Million Vehicles Over Safety Concerns",
            description="Tesla has announced a major recall affecting vehicles...",
            url="https://example.com/article2",
            source="Auto News",
            published_at=datetime.now() - timedelta(hours=5),
            content="Details about the recall..."
        ),
    ]

    table = Table(title="Sample News Articles", box=box.ROUNDED)
    table.add_column("Source", style="cyan")
    table.add_column("Title", style="white")
    table.add_column("Age", justify="center")
    table.add_column("Recency Score", justify="center")

    for article in articles:
        age_hours = (datetime.now() - article.published_at).total_seconds() / 3600
        recency = calculate_recency_score(article.published_at)

        table.add_row(
            article.source,
            article.title[:50] + "..." if len(article.title) > 50 else article.title,
            f"{age_hours:.1f}h ago",
            f"{recency:.2f}"
        )

    console.print(table)
    console.print()


def demo_trading_signals():
    """Demo trading signal generation logic"""
    console.print("[bold blue]Demo: Trading Signal Generation[/bold blue]")
    console.print("=" * 60)
    console.print()

    # Sample scenarios
    scenarios = [
        ("Strong Buy", 0.52, 85.3, 15),
        ("Moderate Buy", 0.25, 72.1, 8),
        ("Weak Buy", 0.12, 61.5, 4),
        ("Neutral/Hold", 0.05, 55.0, 6),
        ("Weak Sell", -0.18, 63.2, 5),
        ("Moderate Sell", -0.32, 76.8, 10),
        ("Strong Sell", -0.58, 88.9, 12),
        ("Insufficient Data", 0.00, 0.0, 0),
    ]

    table = Table(title="Trading Signal Scenarios", box=box.ROUNDED)
    table.add_column("Scenario", style="cyan")
    table.add_column("Sentiment", justify="center")
    table.add_column("Confidence", justify="center")
    table.add_column("Articles", justify="center")
    table.add_column("Signal", justify="center")

    for scenario, sentiment, confidence, articles in scenarios:
        # Determine signal based on logic
        if articles < 2:
            signal = "[yellow]HOLD[/yellow]"
        elif confidence < 60:
            signal = "[yellow]HOLD[/yellow]"
        elif sentiment > 0.3:
            signal = "[bold green]BUY[/bold green]"
        elif sentiment > 0.1:
            signal = "[green]BUY[/green]"
        elif sentiment < -0.3:
            signal = "[bold red]SELL[/bold red]"
        elif sentiment < -0.1:
            signal = "[red]SELL[/red]"
        else:
            signal = "[yellow]HOLD[/yellow]"

        # Format confidence
        if confidence >= 80:
            conf_str = f"[bold green]{confidence:.1f}%[/bold green]"
        elif confidence >= 60:
            conf_str = f"[yellow]{confidence:.1f}%[/yellow]"
        else:
            conf_str = f"[red]{confidence:.1f}%[/red]"

        table.add_row(
            scenario,
            f"{sentiment:+.2f}",
            conf_str,
            str(articles),
            signal
        )

    console.print(table)
    console.print()


def demo_configuration():
    """Demo configuration loading"""
    console.print("[bold blue]Demo: Configuration[/bold blue]")
    console.print("=" * 60)
    console.print()

    try:
        from src.utils import load_config
        config = load_config()

        console.print("[green]✓[/green] Configuration loaded successfully")
        console.print()

        # Display some config info
        console.print(f"News sources enabled: {len(config.get('news_sources', {}))}")
        console.print(f"Default symbols: {len(config.get('symbols', {}).get('default', []))}")
        console.print(f"Analysis mode: {'AI-enhanced' if config.get('analysis', {}).get('use_ai') else 'Rule-based'}")

    except Exception as e:
        console.print(f"[red]✗[/red] Error loading configuration: {e}")

    console.print()


def main():
    """Run all demos"""
    console.print()
    console.print("[bold]News Trading Advisor - Demo Mode[/bold]")
    console.print("[dim]This demo shows the system functionality without requiring API keys[/dim]")
    console.print()

    # Run demos
    demo_configuration()
    demo_sentiment_analysis()
    demo_news_article()
    demo_trading_signals()

    # Final notes
    console.print("[bold yellow]Next Steps:[/bold yellow]")
    console.print("1. Get a free NewsAPI key from https://newsapi.org/")
    console.print("2. Create .env file with your API key")
    console.print("3. Run: [cyan]python main.py --overview[/cyan]")
    console.print()
    console.print("[dim]For more information, see QUICKSTART.md[/dim]")
    console.print()


if __name__ == "__main__":
    main()

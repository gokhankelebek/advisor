"""
Utility functions for the News Trading Advisor
"""
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from pathlib import Path
import logging
from rich.console import Console
from rich.logging import RichHandler

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True)]
)

logger = logging.getLogger("advisor")
console = Console()


def load_config(config_path: str = "config/settings.json") -> Dict[str, Any]:
    """Load configuration from JSON file"""
    try:
        with open(config_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        logger.error(f"Configuration file not found: {config_path}")
        return {}
    except json.JSONDecodeError as e:
        logger.error(f"Error parsing configuration file: {e}")
        return {}


def load_env_vars() -> Dict[str, str]:
    """Load environment variables"""
    from dotenv import load_dotenv
    load_dotenv()

    return {
        'news_api_key': os.getenv('NEWS_API_KEY', ''),
        'anthropic_api_key': os.getenv('ANTHROPIC_API_KEY', ''),
        'alpha_vantage_key': os.getenv('ALPHA_VANTAGE_KEY', ''),
        'update_interval': int(os.getenv('UPDATE_INTERVAL', '300')),
        'max_news_age': int(os.getenv('MAX_NEWS_AGE', '24'))
    }


def is_recent(timestamp: datetime, max_age_hours: int = 24) -> bool:
    """Check if a timestamp is within the specified hours"""
    now = datetime.now()
    if timestamp.tzinfo is not None:
        # Make now timezone-aware
        from dateutil import tz
        now = now.replace(tzinfo=tz.tzlocal())

    age = now - timestamp
    return age < timedelta(hours=max_age_hours)


def calculate_recency_score(timestamp: datetime, max_age_hours: int = 24) -> float:
    """Calculate a recency score (0-1) based on how recent the news is"""
    now = datetime.now()
    if timestamp.tzinfo is not None:
        from dateutil import tz
        now = now.replace(tzinfo=tz.tzlocal())

    age = now - timestamp
    age_hours = age.total_seconds() / 3600

    if age_hours < 0:
        return 1.0
    if age_hours >= max_age_hours:
        return 0.0

    # Exponential decay
    return max(0, 1.0 - (age_hours / max_age_hours) ** 0.5)


def extract_symbols_from_text(text: str, known_symbols: List[str]) -> List[str]:
    """Extract stock/crypto symbols mentioned in text"""
    text_upper = text.upper()
    found_symbols = []

    for symbol in known_symbols:
        symbol_upper = symbol.upper()
        # Check for symbol mentions (with word boundaries)
        if f" {symbol_upper} " in f" {text_upper} " or \
           f"${symbol_upper}" in text_upper or \
           f"({symbol_upper})" in text_upper:
            found_symbols.append(symbol)

    return list(set(found_symbols))


def sanitize_text(text: str) -> str:
    """Clean and sanitize text content"""
    if not text:
        return ""

    # Remove excessive whitespace
    text = " ".join(text.split())

    # Remove common HTML entities
    replacements = {
        '&amp;': '&',
        '&lt;': '<',
        '&gt;': '>',
        '&quot;': '"',
        '&#39;': "'",
        '&nbsp;': ' '
    }

    for entity, char in replacements.items():
        text = text.replace(entity, char)

    return text.strip()


def format_confidence(confidence: float) -> str:
    """Format confidence score with color coding"""
    if confidence >= 80:
        return f"[bold green]{confidence:.1f}%[/bold green]"
    elif confidence >= 60:
        return f"[yellow]{confidence:.1f}%[/yellow]"
    else:
        return f"[red]{confidence:.1f}%[/red]"


def format_signal(signal: str) -> str:
    """Format trading signal with color coding"""
    signal_upper = signal.upper()
    if signal_upper == "BUY":
        return f"[bold green]{signal_upper}[/bold green]"
    elif signal_upper == "SELL":
        return f"[bold red]{signal_upper}[/bold red]"
    else:
        return f"[yellow]{signal_upper}[/yellow]"


def save_results(results: List[Dict[str, Any]], filename: Optional[str] = None):
    """Save results to JSON file"""
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"results_{timestamp}.json"

    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    filepath = output_dir / filename

    with open(filepath, 'w') as f:
        json.dump(results, f, indent=2, default=str)

    logger.info(f"Results saved to: {filepath}")
    return str(filepath)


class RateLimiter:
    """Simple rate limiter for API calls"""

    def __init__(self, max_calls: int, time_window: int):
        self.max_calls = max_calls
        self.time_window = time_window  # in seconds
        self.calls = []

    def can_make_call(self) -> bool:
        """Check if a call can be made without exceeding rate limit"""
        now = datetime.now()
        # Remove calls outside the time window
        self.calls = [call_time for call_time in self.calls
                     if (now - call_time).total_seconds() < self.time_window]

        return len(self.calls) < self.max_calls

    def register_call(self):
        """Register that a call was made"""
        self.calls.append(datetime.now())

    def wait_time(self) -> float:
        """Get the time to wait before next call is allowed"""
        if self.can_make_call():
            return 0.0

        now = datetime.now()
        oldest_call = min(self.calls)
        wait_seconds = self.time_window - (now - oldest_call).total_seconds()
        return max(0, wait_seconds)

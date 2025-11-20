# News Trading Advisor

An AI-powered day trading advisor that analyzes real-time news to provide trading recommendations with reasoning and confidence scores.

## Features

- **Real-time News Collection**: Aggregates financial news from multiple sources
- **AI-Powered Analysis**: Uses advanced language models to analyze news sentiment and market impact
- **Trading Signals**: Provides BUY/SELL/HOLD recommendations
- **Detailed Reasoning**: Explains the logic behind each recommendation
- **Confidence Scores**: Rates each recommendation with a confidence percentage
- **Multiple Assets**: Supports stocks, crypto, forex, and commodities

## Installation

1. Clone the repository
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure your API keys in `.env`:
```
NEWS_API_KEY=your_newsapi_key
ANTHROPIC_API_KEY=your_claude_api_key  # Optional: for enhanced AI analysis
```

## Usage

### Run the advisor:
```bash
python main.py
```

### Analyze specific symbols:
```bash
python main.py --symbols AAPL,TSLA,BTC-USD
```

### Get continuous updates:
```bash
python main.py --continuous --interval 300
```

## Configuration

Edit `config/settings.json` to customize:
- News sources
- Update frequency
- Analysis parameters
- Confidence thresholds

## Architecture

- `src/news_collector.py`: Fetches news from multiple sources
- `src/analyzer.py`: Analyzes news and generates insights
- `src/advisor.py`: Generates trading recommendations
- `src/utils.py`: Helper functions
- `main.py`: Entry point

## Output Format

Each recommendation includes:
- **Symbol**: The trading asset
- **Signal**: BUY/SELL/HOLD
- **Confidence**: 0-100%
- **Reasoning**: Detailed explanation
- **Key News**: Relevant news articles
- **Timestamp**: When the analysis was performed

## Disclaimer

This tool is for educational and informational purposes only. Always do your own research and never invest more than you can afford to lose.

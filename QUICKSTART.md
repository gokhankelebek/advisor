# Quick Start Guide

Get started with the News Trading Advisor in 5 minutes!

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

## 2. Configure API Keys

### Required: NewsAPI Key (Free)

1. Go to https://newsapi.org/register
2. Sign up for a free account
3. Copy your API key
4. Create a `.env` file:

```bash
cp .env.example .env
```

5. Edit `.env` and add your key:

```
NEWS_API_KEY=your_actual_key_here
```

### Optional: Anthropic API Key (For Enhanced AI Analysis)

1. Go to https://console.anthropic.com/
2. Create an account and get an API key
3. Add to `.env`:

```
ANTHROPIC_API_KEY=your_anthropic_key_here
```

## 3. Run Your First Analysis

### Basic Usage - Analyze Default Stocks

```bash
python main.py
```

This will analyze popular stocks like AAPL, TSLA, MSFT, etc.

### Analyze Specific Symbols

```bash
python main.py --symbols AAPL,TSLA,BTC-USD
```

### Get Market Overview

```bash
python main.py --overview
```

### Detailed Analysis with AI Insights

```bash
python main.py --symbols AAPL --detailed
```

### Continuous Monitoring (Updates Every 5 Minutes)

```bash
python main.py --continuous --interval 300
```

### Save Results to File

```bash
python main.py --save
```

## 4. Understanding the Output

### Signal Types

- **BUY** 🟢: Positive sentiment, consider buying
- **SELL** 🔴: Negative sentiment, consider selling
- **HOLD** 🟡: Neutral or insufficient data

### Confidence Score

- **80-100%**: High confidence, strong signals
- **60-79%**: Moderate confidence, decent signals
- **Below 60%**: Low confidence, be cautious

### Sentiment Score

- **Positive (+)**: Bullish news sentiment
- **Negative (-)**: Bearish news sentiment
- **Range**: -1.0 (very negative) to +1.0 (very positive)

## 5. Example Output

```
Trading Recommendations
┏━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Symbol ┃ Signal ┃ Confidence ┃ Sentiment ┃ Articles┃ Reasoning        ┓
┡━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ AAPL   │  BUY   │   85.3%    │ POSITIVE  │   12    │ Strong positive  │
│        │        │            │  (+0.45)  │         │ sentiment...     │
└────────┴────────┴────────────┴───────────┴─────────┴──────────────────┘
```

## 6. Customization

Edit `config/settings.json` to customize:

- News sources and RSS feeds
- Analysis parameters and weights
- Default symbols to track
- Confidence thresholds

## 7. Tips for Best Results

1. **Use Multiple Sources**: The app works best with NewsAPI configured
2. **Check Regularly**: News sentiment changes quickly in day trading
3. **Verify Signals**: Always do your own research before trading
4. **Start Small**: Test with paper trading first
5. **Monitor Confidence**: Only act on high-confidence signals

## 8. Common Issues

### "No news found"
- Check your NewsAPI key is valid
- Ensure the symbol is spelled correctly
- Try different symbols

### "Rate limit reached"
- NewsAPI free tier: 100 requests/day
- Wait or upgrade your plan
- Use fewer symbols per request

### Low confidence scores
- Normal if there's little news
- Wait for more news coverage
- Try more popular symbols

## Need Help?

Check the main README.md for more detailed documentation.

Happy Trading! 📈

**Disclaimer**: This tool is for educational purposes only. Always do your own research.

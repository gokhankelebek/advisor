# Usage Examples

Practical examples of how to use the News Trading Advisor.

## Basic Examples

### 1. Quick Analysis of Tech Stocks

```bash
python main.py --symbols AAPL,MSFT,GOOGL,NVDA
```

### 2. Crypto Market Analysis

```bash
python main.py --symbols BTC-USD,ETH-USD,SOL-USD --detailed
```

### 3. Get Market Overview with All Default Symbols

```bash
python main.py --overview
```

### 4. Detailed Analysis for Single Stock

```bash
python main.py --symbols TSLA --detailed
```

## Advanced Examples

### 5. Continuous Monitoring with 10-Minute Updates

```bash
python main.py --continuous --interval 600 --overview
```

### 6. Save Analysis Results to File

```bash
python main.py --symbols AAPL,AMZN,META --save
```

Results will be saved to `output/results_TIMESTAMP.json`

### 7. Monitor Specific Sector (e.g., Banking)

```bash
python main.py --symbols JPM,BAC,WFC,GS --overview
```

### 8. Track Indices

```bash
python main.py --symbols SPY,QQQ,DIA,IWM
```

## Real-World Scenarios

### Scenario 1: Morning Market Check

```bash
# Get a quick overview of the market before trading opens
python main.py --overview
```

**Use case**: Check overall market sentiment and identify potential opportunities

### Scenario 2: Earnings Season Monitoring

```bash
# Monitor specific companies during earnings
python main.py --symbols AAPL,MSFT,GOOGL --detailed --continuous --interval 300
```

**Use case**: Track real-time sentiment changes during earnings announcements

### Scenario 3: Breaking News Response

```bash
# Quick check on specific stock after news breaks
python main.py --symbols TSLA --detailed
```

**Use case**: Assess impact of breaking news on a specific stock

### Scenario 4: Portfolio Review

```bash
# Analyze all stocks in your portfolio
python main.py --symbols AAPL,MSFT,TSLA,AMZN,NVDA --save --detailed
```

**Use case**: Regular review of your holdings with saved results for record-keeping

### Scenario 5: Sector Rotation Analysis

```bash
# Compare different sectors
python main.py --symbols XLF,XLE,XLK,XLV --overview
```

**Use case**: Identify which sectors have positive/negative sentiment for rotation

## Interpreting Results

### Example 1: Strong Buy Signal

```
Symbol: AAPL
Signal: BUY
Confidence: 87.5%
Sentiment: POSITIVE (+0.52)
Articles: 15

Reasoning: Strong positive sentiment (0.52). Based on 15 recent articles.
Key: POSITIVE: Apple announces record-breaking iPhone sales
```

**Interpretation**:
- High confidence (>80%)
- Strong positive sentiment
- Many recent articles
- **Action**: Strong buy signal, but verify with technical analysis

### Example 2: Weak Sell Signal

```
Symbol: XYZ
Signal: SELL
Confidence: 62.3%
Sentiment: NEGATIVE (-0.18)
Articles: 3

Reasoning: Negative sentiment trend (-0.18). Based on 3 recent articles.
```

**Interpretation**:
- Low confidence (~60%)
- Mild negative sentiment
- Few articles
- **Action**: Be cautious, wait for more data or confirmation

### Example 3: Hold Signal (Insufficient Data)

```
Symbol: ABC
Signal: HOLD
Confidence: 0.0%
Sentiment: NEUTRAL (0.00)
Articles: 0

Reasoning: No recent news available
```

**Interpretation**:
- No news coverage
- Cannot make informed recommendation
- **Action**: Check other sources or wait for news

## Pro Tips

### Tip 1: Combine with Technical Analysis

```bash
# Get news sentiment, then check charts
python main.py --symbols AAPL --detailed

# Then use your favorite charting tool to confirm
```

### Tip 2: Track Multiple Timeframes

```bash
# Morning check
python main.py --overview --save

# Midday update (save to compare)
python main.py --overview --save

# End of day review
python main.py --overview --save
```

### Tip 3: Filter by Confidence

Look for recommendations with:
- Confidence > 75%
- Sentiment magnitude > 0.3
- Article count > 5

### Tip 4: Watch for Sentiment Shifts

```bash
# Run hourly in continuous mode
python main.py --continuous --interval 3600 --symbols TSLA,NVDA
```

Watch for changes in sentiment direction as they can indicate trend reversals.

## Command Reference

```bash
# Show help
python main.py --help

# Basic run
python main.py

# Custom symbols
python main.py --symbols SYM1,SYM2

# Market overview
python main.py --overview

# Detailed analysis
python main.py --detailed

# Continuous mode
python main.py --continuous

# Custom interval (seconds)
python main.py --continuous --interval 600

# Save results
python main.py --save

# Combine options
python main.py --symbols AAPL,TSLA --detailed --save
```

## Integration Examples

### Use in Shell Script

```bash
#!/bin/bash
# morning_check.sh

echo "Running morning market analysis..."
python main.py --overview --save

echo "Checking portfolio stocks..."
python main.py --symbols AAPL,MSFT,GOOGL --detailed --save
```

### Schedule with Cron

```cron
# Run every hour during trading hours (9 AM - 4 PM)
0 9-16 * * 1-5 cd /path/to/advisor && python main.py --overview --save
```

### Python Integration

```python
from src.advisor import TradingAdvisor
from src.utils import load_config, load_env_vars

# Initialize
config = load_config()
api_keys = load_env_vars()
advisor = TradingAdvisor(config, api_keys)

# Get recommendations
recs = advisor.get_recommendations(['AAPL', 'TSLA'])

# Process results
for rec in recs:
    if rec.signal == 'BUY' and rec.confidence > 80:
        print(f"Strong buy signal for {rec.symbol}")
```

## Need More Help?

- See README.md for full documentation
- Check config/settings.json for customization options
- Review QUICKSTART.md for setup instructions

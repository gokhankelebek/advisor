"""
Trading Advisor Module
Generates trading recommendations based on news analysis
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

from src.news_collector import NewsCollector, NewsArticle
from src.analyzer import NewsAnalyzer

logger = logging.getLogger("advisor")


class TradingRecommendation:
    """Represents a trading recommendation"""

    def __init__(
        self,
        symbol: str,
        signal: str,
        confidence: float,
        reasoning: str,
        sentiment: float,
        sentiment_label: str,
        article_count: int,
        key_insights: List[str],
        timestamp: datetime,
        ai_insights: Optional[str] = None
    ):
        self.symbol = symbol
        self.signal = signal  # BUY, SELL, HOLD
        self.confidence = confidence  # 0-100
        self.reasoning = reasoning
        self.sentiment = sentiment
        self.sentiment_label = sentiment_label
        self.article_count = article_count
        self.key_insights = key_insights
        self.timestamp = timestamp
        self.ai_insights = ai_insights

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'symbol': self.symbol,
            'signal': self.signal,
            'confidence': self.confidence,
            'reasoning': self.reasoning,
            'sentiment': self.sentiment,
            'sentiment_label': self.sentiment_label,
            'article_count': self.article_count,
            'key_insights': self.key_insights,
            'timestamp': self.timestamp.isoformat(),
            'ai_insights': self.ai_insights
        }


class TradingAdvisor:
    """Main trading advisor that generates recommendations"""

    def __init__(self, config: Dict[str, Any], api_keys: Dict[str, str]):
        self.config = config
        self.api_keys = api_keys
        self.trading_config = config.get('trading', {})

        # Initialize components
        self.news_collector = NewsCollector(config, api_keys)
        self.analyzer = NewsAnalyzer(config, api_keys)

        logger.info("Trading Advisor initialized")

    def get_recommendations(
        self,
        symbols: Optional[List[str]] = None
    ) -> List[TradingRecommendation]:
        """Get trading recommendations for specified symbols"""

        if not symbols:
            symbols = self.config.get('symbols', {}).get('default', [])

        logger.info(f"Generating recommendations for {len(symbols)} symbols")
        recommendations = []

        for symbol in symbols:
            try:
                logger.info(f"Processing {symbol}...")
                recommendation = self._generate_recommendation_for_symbol(symbol)
                if recommendation:
                    recommendations.append(recommendation)
            except Exception as e:
                logger.error(f"Error processing {symbol}: {e}")
                continue

        # Sort by confidence
        recommendations.sort(key=lambda x: x.confidence, reverse=True)

        return recommendations

    def _generate_recommendation_for_symbol(self, symbol: str) -> Optional[TradingRecommendation]:
        """Generate a recommendation for a single symbol"""

        # Collect news
        articles = self.news_collector.search_symbol_news(symbol)

        if not articles:
            logger.warning(f"No news found for {symbol}")
            return self._create_neutral_recommendation(symbol, "No recent news available")

        # Analyze news
        analysis = self.analyzer.analyze_articles_for_symbol(symbol, articles)

        # Generate AI insights if available
        ai_insights = self.analyzer.generate_ai_insights(symbol, analysis)

        # Generate signal and reasoning
        signal, reasoning = self._determine_trading_signal(analysis)

        # Adjust confidence based on trading config
        confidence = self._adjust_confidence(analysis['confidence'], analysis)

        return TradingRecommendation(
            symbol=symbol,
            signal=signal,
            confidence=confidence,
            reasoning=reasoning,
            sentiment=analysis['overall_sentiment'],
            sentiment_label=analysis['sentiment_label'],
            article_count=analysis['article_count'],
            key_insights=analysis['key_insights'],
            timestamp=datetime.now(),
            ai_insights=ai_insights
        )

    def _determine_trading_signal(self, analysis: Dict[str, Any]) -> tuple[str, str]:
        """Determine trading signal based on analysis"""

        sentiment = analysis['overall_sentiment']
        sentiment_label = analysis['sentiment_label']
        confidence = analysis['confidence']
        article_count = analysis['article_count']

        # Get thresholds from config
        confidence_threshold = self.trading_config.get('confidence_threshold', 60)
        hold_range = self.trading_config.get('hold_range', 5)

        # Determine signal
        reasoning_parts = []

        if article_count < 2:
            signal = "HOLD"
            reasoning_parts.append(f"Limited news coverage ({article_count} article{'s' if article_count != 1 else ''})")
        elif confidence < confidence_threshold:
            signal = "HOLD"
            reasoning_parts.append(f"Low confidence in analysis ({confidence:.1f}%)")
        else:
            # Strong positive sentiment
            if sentiment > 0.3:
                signal = "BUY"
                reasoning_parts.append(f"Strong positive sentiment ({sentiment:.2f})")
            # Moderate positive sentiment
            elif sentiment > 0.1:
                signal = "BUY"
                reasoning_parts.append(f"Positive sentiment trend ({sentiment:.2f})")
            # Strong negative sentiment
            elif sentiment < -0.3:
                signal = "SELL"
                reasoning_parts.append(f"Strong negative sentiment ({sentiment:.2f})")
            # Moderate negative sentiment
            elif sentiment < -0.1:
                signal = "SELL"
                reasoning_parts.append(f"Negative sentiment trend ({sentiment:.2f})")
            # Neutral
            else:
                signal = "HOLD"
                reasoning_parts.append(f"Neutral sentiment ({sentiment:.2f})")

        # Add key insights to reasoning
        if analysis['key_insights']:
            reasoning_parts.append(f"Based on {article_count} recent articles")
            top_insight = analysis['key_insights'][0] if analysis['key_insights'] else ""
            if top_insight:
                # Shorten if too long
                if len(top_insight) > 100:
                    top_insight = top_insight[:97] + "..."
                reasoning_parts.append(f"Key: {top_insight}")

        reasoning = ". ".join(reasoning_parts)

        return signal, reasoning

    def _adjust_confidence(self, base_confidence: float, analysis: Dict[str, Any]) -> float:
        """Adjust confidence based on additional factors"""

        adjusted = base_confidence

        # Reduce confidence if very few articles
        if analysis['article_count'] < 3:
            adjusted *= 0.8

        # Reduce confidence if sentiment is close to neutral
        if abs(analysis['overall_sentiment']) < 0.1:
            adjusted *= 0.9

        # Increase confidence for strong sentiment with many articles
        if abs(analysis['overall_sentiment']) > 0.4 and analysis['article_count'] >= 5:
            adjusted *= 1.1

        return min(adjusted, 100.0)

    def _create_neutral_recommendation(
        self,
        symbol: str,
        reason: str
    ) -> TradingRecommendation:
        """Create a neutral/hold recommendation"""
        return TradingRecommendation(
            symbol=symbol,
            signal="HOLD",
            confidence=0.0,
            reasoning=reason,
            sentiment=0.0,
            sentiment_label="NEUTRAL",
            article_count=0,
            key_insights=[],
            timestamp=datetime.now(),
            ai_insights=None
        )

    def get_market_overview(self, symbols: Optional[List[str]] = None) -> Dict[str, Any]:
        """Get an overview of market sentiment across multiple symbols"""

        if not symbols:
            # Use default symbols from config
            default_symbols = self.config.get('symbols', {}).get('default', [])
            crypto_symbols = self.config.get('symbols', {}).get('crypto', [])
            symbols = default_symbols + crypto_symbols

        recommendations = self.get_recommendations(symbols)

        # Calculate overall market sentiment
        if recommendations:
            avg_sentiment = sum(r.sentiment for r in recommendations) / len(recommendations)
            avg_confidence = sum(r.confidence for r in recommendations) / len(recommendations)

            buy_count = sum(1 for r in recommendations if r.signal == "BUY")
            sell_count = sum(1 for r in recommendations if r.signal == "SELL")
            hold_count = sum(1 for r in recommendations if r.signal == "HOLD")

            # Market mood
            if avg_sentiment > 0.2:
                market_mood = "BULLISH"
            elif avg_sentiment < -0.2:
                market_mood = "BEARISH"
            else:
                market_mood = "NEUTRAL"

        else:
            avg_sentiment = 0.0
            avg_confidence = 0.0
            buy_count = sell_count = hold_count = 0
            market_mood = "UNKNOWN"

        return {
            'timestamp': datetime.now().isoformat(),
            'symbols_analyzed': len(recommendations),
            'market_mood': market_mood,
            'average_sentiment': avg_sentiment,
            'average_confidence': avg_confidence,
            'signal_distribution': {
                'buy': buy_count,
                'sell': sell_count,
                'hold': hold_count
            },
            'recommendations': [r.to_dict() for r in recommendations]
        }

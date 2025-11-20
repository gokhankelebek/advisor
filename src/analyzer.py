"""
News Analysis Module
Analyzes news sentiment and generates trading insights
"""
import re
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import logging

from src.news_collector import NewsArticle
from src.utils import calculate_recency_score

logger = logging.getLogger("advisor")


class SentimentAnalyzer:
    """Analyzes sentiment in news articles"""

    # Sentiment keywords
    POSITIVE_KEYWORDS = [
        'surge', 'soar', 'rally', 'gain', 'profit', 'growth', 'success', 'breakthrough',
        'record', 'high', 'beat', 'exceed', 'outperform', 'strong', 'robust', 'bullish',
        'upgrade', 'innovation', 'revenue', 'earnings', 'positive', 'optimistic',
        'expansion', 'acquire', 'partnership', 'deal', 'boost', 'jump', 'climb', 'rise'
    ]

    NEGATIVE_KEYWORDS = [
        'crash', 'plunge', 'fall', 'drop', 'decline', 'loss', 'fail', 'miss', 'weak',
        'concern', 'worry', 'risk', 'threat', 'bearish', 'downgrade', 'cut', 'reduce',
        'layoff', 'lawsuit', 'scandal', 'fraud', 'investigation', 'recession', 'crisis',
        'slump', 'tumble', 'sink', 'plummet', 'hurt', 'damage', 'struggle', 'disappoint'
    ]

    STRONG_POSITIVE = [
        'record profit', 'major breakthrough', 'significantly beat', 'massive growth',
        'strong buy', 'exceptional performance', 'doubled earnings'
    ]

    STRONG_NEGATIVE = [
        'bankruptcy', 'major loss', 'scandal', 'investigation', 'fraud',
        'massive layoffs', 'critical failure', 'emergency'
    ]

    def __init__(self):
        self.positive_pattern = '|'.join(self.POSITIVE_KEYWORDS)
        self.negative_pattern = '|'.join(self.NEGATIVE_KEYWORDS)

    def analyze_sentiment(self, text: str) -> Tuple[float, str, List[str]]:
        """
        Analyze sentiment of text
        Returns: (sentiment_score, sentiment_label, key_phrases)
        sentiment_score: -1.0 to 1.0 (negative to positive)
        """
        if not text:
            return 0.0, "NEUTRAL", []

        text_lower = text.lower()

        # Check for strong indicators first
        strong_pos_count = sum(1 for phrase in self.STRONG_POSITIVE if phrase in text_lower)
        strong_neg_count = sum(1 for phrase in self.STRONG_NEGATIVE if phrase in text_lower)

        # Count regular keywords
        pos_matches = re.findall(self.positive_pattern, text_lower)
        neg_matches = re.findall(self.negative_pattern, text_lower)

        pos_count = len(pos_matches) + (strong_pos_count * 3)
        neg_count = len(neg_matches) + (strong_neg_count * 3)

        # Calculate score
        total_count = pos_count + neg_count
        if total_count == 0:
            return 0.0, "NEUTRAL", []

        sentiment_score = (pos_count - neg_count) / (total_count + 5)  # Normalize

        # Determine label and confidence
        if sentiment_score > 0.2:
            label = "POSITIVE"
        elif sentiment_score < -0.2:
            label = "NEGATIVE"
        else:
            label = "NEUTRAL"

        # Extract key phrases
        key_phrases = list(set(pos_matches + neg_matches))[:5]

        return sentiment_score, label, key_phrases


class NewsAnalyzer:
    """Main news analysis engine"""

    def __init__(self, config: Dict[str, Any], api_keys: Dict[str, str]):
        self.config = config
        self.api_keys = api_keys
        self.analysis_config = config.get('analysis', {})
        self.sentiment_analyzer = SentimentAnalyzer()
        self.anthropic_client = None

        # Initialize Anthropic client if API key is available
        if api_keys.get('anthropic_api_key') and self.analysis_config.get('use_ai', True):
            try:
                from anthropic import Anthropic
                self.anthropic_client = Anthropic(api_key=api_keys['anthropic_api_key'])
                logger.info("Anthropic AI client initialized for enhanced analysis")
            except Exception as e:
                logger.warning(f"Could not initialize Anthropic client: {e}")

    def analyze_articles_for_symbol(
        self,
        symbol: str,
        articles: List[NewsArticle]
    ) -> Dict[str, Any]:
        """Analyze a collection of articles for a specific symbol"""

        if not articles:
            return {
                'symbol': symbol,
                'overall_sentiment': 0.0,
                'sentiment_label': 'NEUTRAL',
                'confidence': 0.0,
                'article_count': 0,
                'key_insights': [],
                'analyzed_articles': []
            }

        # Filter articles relevant to the symbol
        relevant_articles = self._filter_relevant_articles(symbol, articles)
        logger.info(f"Found {len(relevant_articles)} articles relevant to {symbol}")

        if not relevant_articles:
            return {
                'symbol': symbol,
                'overall_sentiment': 0.0,
                'sentiment_label': 'NEUTRAL',
                'confidence': 0.0,
                'article_count': 0,
                'key_insights': [],
                'analyzed_articles': []
            }

        # Analyze each article
        analyzed_articles = []
        total_weighted_sentiment = 0.0
        total_weight = 0.0

        for article in relevant_articles:
            analysis = self._analyze_single_article(symbol, article)
            analyzed_articles.append(analysis)

            # Weight by recency and source credibility
            weight = analysis['weight']
            total_weighted_sentiment += analysis['sentiment_score'] * weight
            total_weight += weight

        # Calculate overall sentiment
        overall_sentiment = total_weighted_sentiment / total_weight if total_weight > 0 else 0.0

        # Determine sentiment label
        if overall_sentiment > 0.15:
            sentiment_label = 'POSITIVE'
        elif overall_sentiment < -0.15:
            sentiment_label = 'NEGATIVE'
        else:
            sentiment_label = 'NEUTRAL'

        # Extract key insights
        key_insights = self._extract_key_insights(analyzed_articles)

        # Calculate confidence based on article count, recency, and sentiment consistency
        confidence = self._calculate_analysis_confidence(analyzed_articles, overall_sentiment)

        return {
            'symbol': symbol,
            'overall_sentiment': overall_sentiment,
            'sentiment_label': sentiment_label,
            'confidence': confidence,
            'article_count': len(analyzed_articles),
            'key_insights': key_insights,
            'analyzed_articles': sorted(
                analyzed_articles,
                key=lambda x: x['relevance_score'],
                reverse=True
            )[:10]  # Return top 10 most relevant
        }

    def _filter_relevant_articles(
        self,
        symbol: str,
        articles: List[NewsArticle]
    ) -> List[NewsArticle]:
        """Filter articles that are relevant to the symbol"""
        relevant = []
        symbol_upper = symbol.upper()

        # Also check for company name if available
        company_keywords = self._get_company_keywords(symbol)

        for article in articles:
            text = article.get_full_text().upper()

            # Check if symbol is mentioned
            if (f" {symbol_upper} " in f" {text} " or
                f"${symbol_upper}" in text or
                f"({symbol_upper})" in text):
                relevant.append(article)
                continue

            # Check for company keywords
            text_lower = text.lower()
            for keyword in company_keywords:
                if keyword.lower() in text_lower:
                    relevant.append(article)
                    break

        return relevant

    def _get_company_keywords(self, symbol: str) -> List[str]:
        """Get company-related keywords for a symbol"""
        # Basic mapping - could be extended with a database
        mappings = {
            'AAPL': ['Apple', 'iPhone', 'iPad', 'Mac', 'Tim Cook'],
            'TSLA': ['Tesla', 'Elon Musk', 'electric vehicle', 'EV'],
            'MSFT': ['Microsoft', 'Azure', 'Windows', 'Satya Nadella'],
            'GOOGL': ['Google', 'Alphabet', 'Android', 'Sundar Pichai'],
            'AMZN': ['Amazon', 'AWS', 'Jeff Bezos', 'e-commerce'],
            'NVDA': ['Nvidia', 'GPU', 'Jensen Huang'],
            'META': ['Meta', 'Facebook', 'Instagram', 'Mark Zuckerberg'],
            'BTC-USD': ['Bitcoin', 'BTC', 'cryptocurrency'],
            'ETH-USD': ['Ethereum', 'ETH', 'crypto']
        }
        return mappings.get(symbol, [])

    def _analyze_single_article(
        self,
        symbol: str,
        article: NewsArticle
    ) -> Dict[str, Any]:
        """Analyze a single article"""
        text = article.get_full_text()

        # Sentiment analysis
        sentiment_score, sentiment_label, key_phrases = \
            self.sentiment_analyzer.analyze_sentiment(text)

        # Calculate recency score
        recency_score = calculate_recency_score(
            article.published_at,
            max_age_hours=24
        )

        # Calculate relevance score (how prominently the symbol is mentioned)
        relevance_score = self._calculate_relevance(symbol, text)

        # Source credibility score
        credibility_score = self._get_source_credibility(article.source)

        # Overall weight for this article
        weights = self.analysis_config
        weight = (
            sentiment_score * weights.get('sentiment_weight', 0.4) +
            relevance_score * weights.get('relevance_weight', 0.3) +
            recency_score * weights.get('recency_weight', 0.2) +
            credibility_score * weights.get('source_credibility_weight', 0.1)
        )

        return {
            'title': article.title,
            'url': article.url,
            'source': article.source,
            'published_at': article.published_at.isoformat(),
            'sentiment_score': sentiment_score,
            'sentiment_label': sentiment_label,
            'key_phrases': key_phrases,
            'relevance_score': relevance_score,
            'recency_score': recency_score,
            'credibility_score': credibility_score,
            'weight': weight
        }

    def _calculate_relevance(self, symbol: str, text: str) -> float:
        """Calculate how relevant an article is to a symbol"""
        text_upper = text.upper()
        symbol_upper = symbol.upper()

        # Count mentions
        mention_count = text_upper.count(symbol_upper)

        # Check position (title/beginning more important)
        position_score = 0.0
        if symbol_upper in text_upper[:200]:  # First 200 chars
            position_score = 0.5

        # Calculate score (0-1)
        mention_score = min(mention_count / 5, 1.0)
        return min((mention_score * 0.5 + position_score), 1.0)

    def _get_source_credibility(self, source: str) -> float:
        """Get credibility score for a news source"""
        # Basic credibility ratings (0-1)
        credibility_map = {
            'Reuters': 0.95,
            'Bloomberg': 0.95,
            'Wall Street Journal': 0.95,
            'Financial Times': 0.95,
            'CNBC': 0.85,
            'MarketWatch': 0.85,
            'Yahoo Finance': 0.80,
            'The Economist': 0.90,
            'Forbes': 0.80,
            'Business Insider': 0.75
        }

        for known_source, score in credibility_map.items():
            if known_source.lower() in source.lower():
                return score

        return 0.70  # Default credibility for unknown sources

    def _extract_key_insights(self, analyzed_articles: List[Dict[str, Any]]) -> List[str]:
        """Extract key insights from analyzed articles"""
        insights = []

        # Get top 5 most relevant articles
        top_articles = sorted(
            analyzed_articles,
            key=lambda x: x['relevance_score'],
            reverse=True
        )[:5]

        for article in top_articles:
            if article['sentiment_label'] != 'NEUTRAL':
                insight = f"{article['sentiment_label']}: {article['title']}"
                insights.append(insight)

        return insights[:3]  # Return top 3

    def _calculate_analysis_confidence(
        self,
        analyzed_articles: List[Dict[str, Any]],
        overall_sentiment: float
    ) -> float:
        """Calculate confidence in the analysis"""
        if not analyzed_articles:
            return 0.0

        # Factor 1: Number of articles (more = higher confidence)
        article_count_factor = min(len(analyzed_articles) / 10, 1.0)

        # Factor 2: Sentiment consistency
        sentiments = [a['sentiment_score'] for a in analyzed_articles]
        if overall_sentiment > 0:
            consistent_count = sum(1 for s in sentiments if s > 0)
        else:
            consistent_count = sum(1 for s in sentiments if s < 0)

        consistency_factor = consistent_count / len(sentiments) if sentiments else 0

        # Factor 3: Average recency
        avg_recency = sum(a['recency_score'] for a in analyzed_articles) / len(analyzed_articles)

        # Factor 4: Average credibility
        avg_credibility = sum(a['credibility_score'] for a in analyzed_articles) / len(analyzed_articles)

        # Combined confidence
        confidence = (
            article_count_factor * 0.3 +
            consistency_factor * 0.4 +
            avg_recency * 0.15 +
            avg_credibility * 0.15
        )

        return min(confidence * 100, 100)  # Scale to 0-100

    def generate_ai_insights(
        self,
        symbol: str,
        analysis: Dict[str, Any]
    ) -> Optional[str]:
        """Generate enhanced insights using AI (if available)"""
        if not self.anthropic_client:
            return None

        try:
            # Prepare context for AI
            articles_summary = "\n".join([
                f"- {a['title']} ({a['sentiment_label']})"
                for a in analysis['analyzed_articles'][:5]
            ])

            prompt = f"""Analyze these recent news articles about {symbol} and provide trading insights:

{articles_summary}

Overall Sentiment: {analysis['sentiment_label']} ({analysis['overall_sentiment']:.2f})
Number of Articles: {analysis['article_count']}

Provide:
1. Brief market impact assessment
2. Key factors driving sentiment
3. Short-term outlook
Keep it concise (3-4 sentences)."""

            message = self.anthropic_client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=300,
                messages=[{"role": "user", "content": prompt}]
            )

            return message.content[0].text

        except Exception as e:
            logger.error(f"Error generating AI insights: {e}")
            return None

"""
News Trading Advisor
AI-powered day trading recommendations based on news analysis
"""

__version__ = "1.0.0"
__author__ = "Trading Advisor Team"

from src.advisor import TradingAdvisor, TradingRecommendation
from src.analyzer import NewsAnalyzer, SentimentAnalyzer
from src.news_collector import NewsCollector, NewsArticle
from src.utils import load_config, load_env_vars

__all__ = [
    'TradingAdvisor',
    'TradingRecommendation',
    'NewsAnalyzer',
    'SentimentAnalyzer',
    'NewsCollector',
    'NewsArticle',
    'load_config',
    'load_env_vars'
]

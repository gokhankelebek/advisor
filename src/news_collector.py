"""
News Collection Module
Fetches news from multiple sources including NewsAPI and RSS feeds
"""
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from dateutil import parser as date_parser
import logging

# Make feedparser optional
try:
    import feedparser
    FEEDPARSER_AVAILABLE = True
except ImportError:
    FEEDPARSER_AVAILABLE = False
    logger = logging.getLogger("advisor")
    logger.warning("feedparser not available, RSS feed support disabled")

from src.utils import sanitize_text, is_recent, RateLimiter

logger = logging.getLogger("advisor")


class NewsArticle:
    """Represents a news article"""

    def __init__(
        self,
        title: str,
        description: str,
        url: str,
        source: str,
        published_at: datetime,
        content: Optional[str] = None,
        author: Optional[str] = None
    ):
        self.title = sanitize_text(title)
        self.description = sanitize_text(description)
        self.url = url
        self.source = source
        self.published_at = published_at
        self.content = sanitize_text(content) if content else ""
        self.author = author

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'title': self.title,
            'description': self.description,
            'url': self.url,
            'source': self.source,
            'published_at': self.published_at.isoformat(),
            'content': self.content,
            'author': self.author
        }

    def get_full_text(self) -> str:
        """Get combined text for analysis"""
        parts = [self.title]
        if self.description:
            parts.append(self.description)
        if self.content:
            parts.append(self.content)
        return " ".join(parts)


class NewsCollector:
    """Collects news from multiple sources"""

    def __init__(self, config: Dict[str, Any], api_keys: Dict[str, str]):
        self.config = config
        self.api_keys = api_keys
        self.news_sources = config.get('news_sources', {})
        self.max_news_age = api_keys.get('max_news_age', 24)

        # Rate limiters
        self.newsapi_limiter = RateLimiter(max_calls=100, time_window=3600)  # 100/hour

    def collect_all_news(
        self,
        symbols: Optional[List[str]] = None,
        keywords: Optional[List[str]] = None
    ) -> List[NewsArticle]:
        """Collect news from all enabled sources"""
        all_articles = []

        # Collect from NewsAPI
        if self.news_sources.get('newsapi', {}).get('enabled', True):
            newsapi_articles = self._collect_from_newsapi(symbols, keywords)
            all_articles.extend(newsapi_articles)
            logger.info(f"Collected {len(newsapi_articles)} articles from NewsAPI")

        # Collect from RSS feeds
        if self.news_sources.get('rss_feeds', {}).get('enabled', True):
            rss_articles = self._collect_from_rss(symbols, keywords)
            all_articles.extend(rss_articles)
            logger.info(f"Collected {len(rss_articles)} articles from RSS feeds")

        # Remove duplicates based on URL
        unique_articles = self._deduplicate_articles(all_articles)
        logger.info(f"Total unique articles: {len(unique_articles)}")

        # Filter by recency
        recent_articles = [
            article for article in unique_articles
            if is_recent(article.published_at, self.max_news_age)
        ]
        logger.info(f"Recent articles (last {self.max_news_age}h): {len(recent_articles)}")

        return sorted(recent_articles, key=lambda x: x.published_at, reverse=True)

    def _collect_from_newsapi(
        self,
        symbols: Optional[List[str]] = None,
        keywords: Optional[List[str]] = None
    ) -> List[NewsArticle]:
        """Collect news from NewsAPI.org"""
        api_key = self.api_keys.get('news_api_key')
        if not api_key:
            logger.warning("NewsAPI key not found, skipping NewsAPI")
            return []

        articles = []
        newsapi_config = self.news_sources.get('newsapi', {})

        # Build query
        query_parts = []
        if symbols:
            query_parts.extend(symbols)
        if keywords:
            query_parts.extend(keywords)

        # Default to business news if no specific query
        if not query_parts:
            query_parts = ["stock market", "trading", "economy"]

        query = " OR ".join(query_parts[:10])  # NewsAPI has query length limits

        # Calculate from date
        from_date = (datetime.now() - timedelta(hours=self.max_news_age)).isoformat()

        # Make API request
        url = "https://newsapi.org/v2/everything"
        params = {
            'q': query,
            'apiKey': api_key,
            'language': newsapi_config.get('language', 'en'),
            'sortBy': 'publishedAt',
            'from': from_date,
            'pageSize': newsapi_config.get('max_results', 20)
        }

        try:
            if not self.newsapi_limiter.can_make_call():
                logger.warning("NewsAPI rate limit reached, skipping")
                return []

            self.newsapi_limiter.register_call()
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            for article_data in data.get('articles', []):
                try:
                    published_at = date_parser.parse(article_data.get('publishedAt', ''))

                    article = NewsArticle(
                        title=article_data.get('title', ''),
                        description=article_data.get('description', ''),
                        url=article_data.get('url', ''),
                        source=article_data.get('source', {}).get('name', 'NewsAPI'),
                        published_at=published_at,
                        content=article_data.get('content', ''),
                        author=article_data.get('author')
                    )
                    articles.append(article)
                except Exception as e:
                    logger.debug(f"Error parsing NewsAPI article: {e}")
                    continue

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching from NewsAPI: {e}")
        except Exception as e:
            logger.error(f"Unexpected error with NewsAPI: {e}")

        return articles

    def _collect_from_rss(
        self,
        symbols: Optional[List[str]] = None,
        keywords: Optional[List[str]] = None
    ) -> List[NewsArticle]:
        """Collect news from RSS feeds"""
        if not FEEDPARSER_AVAILABLE:
            logger.debug("RSS feed collection skipped - feedparser not available")
            return []

        articles = []
        rss_config = self.news_sources.get('rss_feeds', {})
        feeds = rss_config.get('feeds', [])

        for feed_url in feeds:
            try:
                logger.debug(f"Fetching RSS feed: {feed_url}")
                feed = feedparser.parse(feed_url)

                for entry in feed.entries:
                    try:
                        # Parse published date
                        published_at = None
                        if hasattr(entry, 'published_parsed') and entry.published_parsed:
                            published_at = datetime(*entry.published_parsed[:6])
                        elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                            published_at = datetime(*entry.updated_parsed[:6])
                        else:
                            published_at = datetime.now()

                        # Extract content
                        description = ""
                        if hasattr(entry, 'summary'):
                            description = entry.summary
                        elif hasattr(entry, 'description'):
                            description = entry.description

                        content = ""
                        if hasattr(entry, 'content'):
                            content = entry.content[0].value if entry.content else ""

                        article = NewsArticle(
                            title=entry.get('title', ''),
                            description=description,
                            url=entry.get('link', ''),
                            source=feed.feed.get('title', 'RSS Feed'),
                            published_at=published_at,
                            content=content,
                            author=entry.get('author')
                        )
                        articles.append(article)
                    except Exception as e:
                        logger.debug(f"Error parsing RSS entry: {e}")
                        continue

            except Exception as e:
                logger.error(f"Error fetching RSS feed {feed_url}: {e}")
                continue

        return articles

    def _deduplicate_articles(self, articles: List[NewsArticle]) -> List[NewsArticle]:
        """Remove duplicate articles based on URL"""
        seen_urls = set()
        unique_articles = []

        for article in articles:
            if article.url and article.url not in seen_urls:
                seen_urls.add(article.url)
                unique_articles.append(article)

        return unique_articles

    def search_symbol_news(self, symbol: str) -> List[NewsArticle]:
        """Search for news about a specific symbol"""
        logger.info(f"Searching news for symbol: {symbol}")
        return self.collect_all_news(symbols=[symbol])

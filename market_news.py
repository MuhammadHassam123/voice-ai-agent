import feedparser
import requests
import re
import time

NEWS_SOURCES = {
    "CoinDesk": "https://www.coindesk.com/arc/outboundfeeds/rss/",
    "Cointelegraph": "https://cointelegraph.com/rss",
    "The Block": "https://www.theblock.co/rss.xml"
}

COIN_NAMES = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "BNB": "binance coin",
    "SOL": "solana",
    "XRP": "ripple",
    "ADA": "cardano",
    "DOGE": "dogecoin",
    "LINK": "chainlink",
    "ARB": "arbitrum",
    "OP": "optimism",
    "ONDO": "ondo",
    "LDO": "lido"
}

_news_cache = []
_last_fetch = 0
CACHE_SECONDS = 300


def fetch_all_news():
    global _news_cache, _last_fetch

    if _news_cache and time.time() - _last_fetch < CACHE_SECONDS:
        return _news_cache

    articles = []

    for source, url in NEWS_SOURCES.items():
        try:
            response = requests.get(
                url,
                timeout=10,
                headers={"User-Agent": "Mozilla/5.0"}
            )
            response.raise_for_status()

            feed = feedparser.parse(response.content)

            for entry in feed.entries[:30]:
                title = entry.get("title", "")
                link = entry.get("link", "")

                if not title or not link:
                    continue

                articles.append({
                    "source": source,
                    "title": title,
                    "link": link,
                    "published": entry.get("published", ""),
                    "timestamp": entry.get("published_parsed")
                })

        except requests.RequestException as e:
            print(f"{source} error: {e}")

    articles.sort(
        key=lambda a: (
            tuple(a["timestamp"])
            if a["timestamp"] else (0,) * 9
        ),
        reverse=True
    )

    _news_cache = articles
    _last_fetch = time.time()

    return articles


def get_market_news(symbol=None, limit=5):
    articles = fetch_all_news()

    if symbol:
        symbol = symbol.upper().replace("USDT", "")

        keywords = [
            symbol.lower(),
            COIN_NAMES.get(symbol, symbol).lower()
        ]

        articles = [
            article for article in articles
            if any(
                re.search(
                    r"\b" + re.escape(word) + r"\b",
                    article["title"].lower()
                )
                for word in keywords
            )
        ]

    return articles[:limit]
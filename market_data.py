import requests
import re

BASE_URL = "https://data-api.binance.vision/api/v3"

COINS = {
    "BTC": ["btc", "bitcoin"],
    "ETH": ["eth", "ethereum"],
    "BNB": ["bnb", "binance coin"],
    "SOL": ["sol", "solana"],
    "XRP": ["xrp", "ripple"],
    "LINK": ["link", "chainlink"],
    "ADA": ["ada", "cardano"],
    "DOGE": ["doge", "dogecoin"],
    "ARB": ["arb", "arbitrum"],
    "OP": ["op", "optimism"],
    "ONDO": ["ondo"],
    "LDO": ["ldo", "lido"]
}


def detect_coins(question):
    words = re.findall(r"[a-z0-9]+", question.lower())

    return [
        symbol
        for symbol, names in COINS.items()
        if any(name in words for name in names)
    ]


def get_coin_data(symbol):
    response = requests.get(
        f"{BASE_URL}/ticker/24hr",
        params={"symbol": f"{symbol}USDT"},
        timeout=10
    )
    response.raise_for_status()
    data = response.json()

    return {
        "symbol": symbol,
        "price_usdt": float(data["lastPrice"]),
        "change_24h": float(data["priceChangePercent"]),
        "high_24h": float(data["highPrice"]),
        "low_24h": float(data["lowPrice"]),
        "volume_24h": float(data["volume"])
    }
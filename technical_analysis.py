import requests

BASE_URL = "https://data-api.binance.vision/api/v3"


def get_technical_analysis(symbol, interval="1h"):
    response = requests.get(
        f"{BASE_URL}/klines",
        params={
            "symbol": f"{symbol.upper()}USDT",
            "interval": interval,
            "limit": 200
        },
        timeout=10
    )

    response.raise_for_status()

    candles = response.json()

    # Exclude the current unfinished candle
    closes = [float(candle[4]) for candle in candles[:-1]]

    if len(closes) < 50:
        raise ValueError("Not enough candles.")

    def calculate_ema(period):
        multiplier = 2 / (period + 1)
        ema = closes[0]

        for price in closes[1:]:
            ema = price * multiplier + ema * (1 - multiplier)

        return ema

    ema20 = calculate_ema(20)
    ema50 = calculate_ema(50)

    # RSI using Wilder's smoothing
    gains = []
    losses = []

    for i in range(1, len(closes)):
        change = closes[i] - closes[i - 1]
        gains.append(max(change, 0))
        losses.append(max(-change, 0))

    period = 14
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period

    for i in range(period, len(gains)):
        avg_gain = (avg_gain * 13 + gains[i]) / period
        avg_loss = (avg_loss * 13 + losses[i]) / period

    if avg_loss == 0:
        rsi = 100 if avg_gain > 0 else 50
    else:
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))

    if rsi >= 70:
        rsi_status = "Overbought"
    elif rsi <= 30:
        rsi_status = "Oversold"
    else:
        rsi_status = "Neutral"

    if ema20 > ema50:
        trend = "Bullish"
    elif ema20 < ema50:
        trend = "Bearish"
    else:
        trend = "Neutral"

    return {
        "symbol": symbol.upper(),
        "timeframe": interval,
        "last_closed_price": closes[-1],
        "rsi_14": round(rsi, 2),
        "rsi_status": rsi_status,
        "ema_20": round(ema20, 6),
        "ema_50": round(ema50, 6),
        "trend": trend
    }
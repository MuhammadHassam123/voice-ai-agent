import streamlit as st
import re

from llm import generate_reply
from text_to_speech import speak
from market_data import detect_coins, get_coin_data
from market_news import get_market_news
from technical_analysis import get_technical_analysis

st.set_page_config(
    page_title="Trading Voice Assistant",
    page_icon="📈",
    layout="wide"
)

WELCOME_MESSAGE = (
    "Hello!I am your trading assistant."
    "How can I help you with today's trades?"
)


@st.cache_resource
def get_transcriber():
    from speech_to_text import transcribe_audio
    return transcribe_audio


@st.cache_data
def generate_welcome_audio():
    return speak(WELCOME_MESSAGE)


# Session state
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": WELCOME_MESSAGE}
    ]

if "last_coin" not in st.session_state:
    st.session_state.last_coin = None

if "welcome_played" not in st.session_state:
    st.session_state.welcome_played = False


# Voice playback
def play_voice(text, autoplay=True):
    try:
        if text == WELCOME_MESSAGE:
            audio = generate_welcome_audio()
        else:
            audio = speak(text)

        st.audio(
            audio,
            format="audio/mp3",
            autoplay=autoplay
        )

        return True

    except Exception as e:
        st.error(f"Speech error: {e}")
        return False


# Detect trading-related questions
def is_trading_question(prompt, coins):
    keywords = (
        r"\b(trading|trade|crypto|market|bitcoin|"
        r"buy|sell|rsi|ema|bullish|bearish|"
        r"price|chart|analysis|analyze|"
        r"news|signal|prediction|support|resistance)\b"
    )

    return bool(
        coins or re.search(keywords, prompt, re.IGNORECASE)
    )


# Main interface
st.title("📈 Trading Voice Assistant")
st.caption("Live prices, crypto news and technical analysis")


# Sidebar
with st.sidebar:
    st.header("Settings")

    voice_enabled = st.toggle("Enable Voice", value=True)

    timeframe = st.selectbox(
        "Timeframe",
        ["1h", "15m", "4h", "1d"]
    )

    if st.button("Play Welcome"):
        if voice_enabled:
            play_voice(WELCOME_MESSAGE)
        else:
            st.info("Enable Voice first.")

    if st.button("Clear Chat"):
        st.session_state.messages = [
            {"role": "assistant", "content": WELCOME_MESSAGE}
        ]

        st.session_state.last_coin = None
        st.session_state.welcome_played = False
        st.rerun()


# Welcome voice
if voice_enabled:
    if not st.session_state.welcome_played:
        if play_voice(WELCOME_MESSAGE, autoplay=True):
            st.session_state.welcome_played = True

    if st.button("🔊 Start Assistant"):
        play_voice(WELCOME_MESSAGE, autoplay=True)


# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])


# Text and microphone input
chat = st.chat_input(
    "Ask anything or discuss trading...",
    accept_audio=True
)

prompt = None

if chat is not None:
    prompt = chat.text

    if chat.audio is not None:
        try:
            with st.spinner("Converting speech to text..."):
                transcribe = get_transcriber()
                prompt = transcribe(chat.audio)

            if not prompt:
                st.warning("No speech detected.")

        except Exception as e:
            st.error(f"Microphone error: {e}")


# Process user message
if prompt:
    history = st.session_state.messages.copy()

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.write(prompt)

    coins = detect_coins(prompt) or []
    trading = is_trading_question(prompt, coins)

    # Handle follow-up trading questions
    if not trading and st.session_state.last_coin:
        follow_up = re.search(
            r"\b(buy it|sell it|analyze it|"
            r"this coin|that coin)\b",
            prompt,
            re.IGNORECASE
        )

        if follow_up:
            coins = [st.session_state.last_coin]
            trading = True

    if coins:
        st.session_state.last_coin = coins[0]

    context = ""
    unique_news = []

    # Fetch market data only for trading questions
    if trading:
        with st.spinner("Fetching market data..."):
            for coin in coins:
                try:
                    data = get_coin_data(coin)

                    context += (
                        f"\n{coin}/USDT:\n"
                        f"Price: {data['price_usdt']} USDT\n"
                        f"24h change: {data['change_24h']}%\n"
                        f"24h high: {data['high_24h']}\n"
                        f"24h low: {data['low_24h']}\n"
                        f"24h volume: {data['volume_24h']}\n"
                    )

                    st.metric(
                        f"{coin}/USDT",
                        f"{data['price_usdt']:,.4f}",
                        f"{data['change_24h']:.2f}%"
                    )

                except Exception as e:
                    st.warning(f"{coin} price error: {e}")

                try:
                    ta = get_technical_analysis(
                        coin, timeframe
                    )

                    context += (
                        f"\n{coin} technical analysis:\n"
                        f"Timeframe: {ta['timeframe']}\n"
                        f"Last closed price: {ta['last_closed_price']}\n"
                        f"RSI 14: {ta['rsi_14']}\n"
                        f"RSI status: {ta['rsi_status']}\n"
                        f"EMA 20: {ta['ema_20']}\n"
                        f"EMA 50: {ta['ema_50']}\n"
                        f"Trend: {ta['trend']}\n"
                    )

                    st.subheader(f"{coin} Technical Analysis")

                    col1, col2, col3 = st.columns(3)

                    col1.metric("RSI 14", ta["rsi_14"])
                    col2.metric("EMA 20", ta["ema_20"])
                    col3.metric("EMA 50", ta["ema_50"])

                    st.write(f"Trend: {ta['trend']}")
                    st.write(f"RSI status: {ta['rsi_status']}")

                except Exception as e:
                    st.warning(f"{coin} analysis error: {e}")

        # Fetch latest news
        news_articles = []

        try:
            if coins:
                for coin in coins:
                    news_articles.extend(
                        get_market_news(coin, limit=3)
                    )
            else:
                news_articles = get_market_news(limit=5)

        except Exception as e:
            st.warning(f"News error: {e}")

        # Remove duplicate news
        seen_links = set()

        for article in news_articles:
            if article["link"] not in seen_links:
                seen_links.add(article["link"])
                unique_news.append(article)

        for article in unique_news:
            context += (
                f"\nNews source: {article['source']}\n"
                f"Title: {article['title']}\n"
                f"Published: {article['published']}\n"
            )

    # Generate AI response
    with st.chat_message("assistant"):
        try:
            if trading:
                ai_prompt = (
                    f"User question: {prompt}\n\n"
                    f"Available market data:\n"
                    f"{context or 'No live data available.'}\n\n"
                    "Answer using relevant data. "
                    "Do not invent prices or indicators. "
                    "Do not guarantee profits."
                )
            else:
                ai_prompt = prompt

            with st.spinner("Thinking..."):
                reply = generate_reply(
                    ai_prompt,
                    history=history
                )

            st.write(reply)

            st.session_state.messages.append({
                "role": "assistant",
                "content": reply
            })

            if unique_news:
                with st.expander("Latest news sources"):
                    for article in unique_news:
                        st.write(article["source"])

                        st.link_button(
                            article["title"],
                            article["link"]
                        )

                        st.caption(article["published"])

            if voice_enabled:
                play_voice(reply)

        except Exception as e:
            st.error(f"AI error: {e}")
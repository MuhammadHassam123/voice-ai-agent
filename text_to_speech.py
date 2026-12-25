import edge_tts
import asyncio


async def generate_audio(text):
    voice = edge_tts.Communicate(
        text,
        voice="en-US-GuyNeural",
        rate="+15%",
        pitch="+5Hz"
    )

    audio = bytearray()

    async for chunk in voice.stream():
        if chunk["type"] == "audio":
            audio.extend(chunk["data"])

    return bytes(audio)


def speak(text):
    return asyncio.run(generate_audio(text))
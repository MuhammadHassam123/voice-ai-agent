from faster_whisper import WhisperModel
import tempfile
import os

model = WhisperModel(
    "base",
    device="cpu",
    compute_type="int8"
)

def transcribe_audio(audio):
    with tempfile.NamedTemporaryFile(
        suffix=".wav",
        delete=False
    ) as temp:
        temp.write(audio.getvalue())
        temp_path = temp.name

    try:
        segments, info = model.transcribe(
            temp_path,
            beam_size=1,
            vad_filter=True
        )

        return " ".join(
            segment.text.strip()
            for segment in segments
        ).strip()

    finally:
        os.remove(temp_path)
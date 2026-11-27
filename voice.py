import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()


def transcribe(audio_file, lang: str = "en") -> str:
    """Turn recorded audio from st.audio_input into text using Groq Whisper."""
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    result = client.audio.transcriptions.create(
        file=("question.wav", audio_file.getvalue()),
        model="whisper-large-v3",
        response_format="text",
        language=lang,
    )
    return (result if isinstance(result, str) else result.text).strip()
from groq import Groq
from config import Config

ALLOWED_AUDIO_EXTENSIONS = {
    ".ogg", ".webm", ".mp3", ".wav", ".m4a", ".mp4", ".mpeg", ".mpga", ".flac"
}


def _get_groq_client() -> Groq:
    api_key = Config.GROQ_API_KEY
    if not api_key or api_key.startswith("gsk_your_"):
        raise ValueError("GROQ_API_KEY is missing or still set to the placeholder value in backend/.env")
    return Groq(api_key=api_key)


def transcribe_audio(audio_bytes: bytes, filename: str = "audio.ogg") -> str:
    """Stage 1 (ASR): Transcribes raw audio bytes to text using Groq Whisper."""
    if not audio_bytes:
        raise ValueError("Audio file is empty.")

    client = _get_groq_client()

    params = {
        "file": (filename, audio_bytes),
        "model": Config.ASR_MODEL,
        "response_format": "text",
        "temperature": 0.0,
    }
    if Config.ASR_LANGUAGE:
        params["language"] = Config.ASR_LANGUAGE

    transcription = client.audio.transcriptions.create(**params)

    transcript = str(transcription).strip()
    if not transcript:
        raise ValueError("Could not detect any speech in the audio.")

    return transcript
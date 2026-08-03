import asyncio
import io
import wave
from functools import lru_cache
from pathlib import Path

from app.config import get_settings
from app.utils.logging import get_logger

logger = get_logger(__name__)


class TTSServiceError(Exception):
    pass


@lru_cache
def _get_voice():
    from piper import PiperVoice

    settings = get_settings()
    model_path = Path(settings.piper_voice_model_path)
    if not model_path.exists():
        raise TTSServiceError(
            f"Piper voice model not found at {model_path}. Download a .onnx voice "
            "(+ its .onnx.json config) from https://github.com/rhasspy/piper/releases "
            "and set PIPER_VOICE_MODEL_PATH."
        )
    logger.info("Loading Piper voice from %s...", model_path)
    return PiperVoice.load(str(model_path))


def _synthesize_sync(text: str) -> bytes:
    voice = _get_voice()
    buffer = io.BytesIO()
    wav_file: wave.Wave_write | None = None
    try:
        for chunk in voice.synthesize(text):
            if wav_file is None:
                wav_file = wave.open(buffer, "wb")
                wav_file.setnchannels(chunk.sample_channels)
                wav_file.setsampwidth(chunk.sample_width)
                wav_file.setframerate(chunk.sample_rate)
            wav_file.writeframes(chunk.audio_int16_bytes)
    finally:
        if wav_file is not None:
            wav_file.close()

    if wav_file is None:
        raise TTSServiceError("Piper produced no audio for the given text")
    return buffer.getvalue()


async def synthesize_speech(text: str) -> bytes:
    """Returns WAV-encoded audio bytes for the given text."""
    if not text or not text.strip():
        raise TTSServiceError("No text provided to synthesize")
    try:
        return await asyncio.to_thread(_synthesize_sync, text)
    except TTSServiceError:
        raise
    except Exception as exc:
        logger.error("Speech synthesis failed: %s", exc)
        raise TTSServiceError(f"Failed to synthesize speech: {exc}") from exc

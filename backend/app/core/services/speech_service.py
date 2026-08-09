
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from app.config import get_settings

settings = get_settings()


@lru_cache
def _whisper_model():
    from faster_whisper import WhisperModel

    return WhisperModel(
        settings.WHISPER_MODEL_SIZE,
        device=settings.WHISPER_DEVICE,
        compute_type=settings.WHISPER_COMPUTE_TYPE,
    )


@dataclass
class TranscriptionResult:
    text: str
    words: list[dict]
    duration_seconds: float


def transcribe_audio(audio_path: str) -> TranscriptionResult:
    model = _whisper_model()
    segments, info = model.transcribe(audio_path, word_timestamps=True, vad_filter=True)

    words: list[dict] = []
    full_text_parts: list[str] = []
    for seg in segments:
        full_text_parts.append(seg.text)
        if seg.words:
            words.extend({"word": w.word, "start": w.start, "end": w.end} for w in seg.words)

    return TranscriptionResult(
        text=" ".join(p.strip() for p in full_text_parts).strip(),
        words=words,
        duration_seconds=info.duration,
    )


import subprocess



def synthesize_speech(
    text: str,
    out_path: str,
) -> str:
    

    Path(out_path).parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    command = [

        settings.PIPER_EXECUTABLE,

        "--model",

        settings.PIPER_VOICE_MODEL,

        "--output_file",

        out_path,
    ]

    subprocess.run(

        command,

        input=text.encode("utf-8"),

        check=True,

        capture_output=True,

    )

    return out_path
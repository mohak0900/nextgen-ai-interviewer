
from dataclasses import dataclass

FILLER_WORDS = {"um", "uh", "erm", "like", "you know", "i mean", "basically", "actually", "so yeah"}


@dataclass
class SpeechFeatures:
    filler_word_count: int
    filler_word_rate_per_min: float
    average_pause_seconds: float
    speaking_rate_wpm: float


def extract_speech_features(words: list[dict], total_duration_seconds: float) -> SpeechFeatures:
    """`words` is the list of {"word": str, "start": float, "end": float}
    segments returned by faster-whisper's word_timestamps=True output."""
    if not words or total_duration_seconds <= 0:
        return SpeechFeatures(0, 0.0, 0.0, 0.0)

    filler_count = sum(1 for w in words if w["word"].strip().lower().strip(".,!?") in FILLER_WORDS)

    pauses = []
    for prev, curr in zip(words, words[1:]):
        gap = curr["start"] - prev["end"]
        if gap > 0.3:  
            pauses.append(gap)
    avg_pause = sum(pauses) / len(pauses) if pauses else 0.0

    minutes = total_duration_seconds / 60.0
    wpm = len(words) / minutes if minutes > 0 else 0.0
    filler_rate = filler_count / minutes if minutes > 0 else 0.0

    return SpeechFeatures(
        filler_word_count=filler_count,
        filler_word_rate_per_min=round(filler_rate, 2),
        average_pause_seconds=round(avg_pause, 2),
        speaking_rate_wpm=round(wpm, 1),
    )

import re
from collections import deque
from collections.abc import Iterable

FILLER_WORDS = {
    "uh",
    "um",
    "erm",
    "ah",
    "like",
    "you know",
    "i mean",
}


class ContextMemory:
    def __init__(self, max_sentences: int = 5) -> None:
        self._buffer: deque[str] = deque(maxlen=max_sentences)

    def add(self, sentence: str) -> None:
        cleaned = sentence.strip()
        if cleaned:
            self._buffer.append(cleaned)

    def extend(self, sentences: Iterable[str]) -> None:
        for sentence in sentences:
            self.add(sentence)

    def snapshot(self) -> list[str]:
        return list(self._buffer)


def normalize_realtime_text(text: str) -> str:
    candidate = (text or "").strip()
    if not candidate:
        return ""

    lowered = candidate.lower()
    for filler in sorted(FILLER_WORDS, key=len, reverse=True):
        lowered = re.sub(rf"\b{re.escape(filler)}\b", " ", lowered)

    lowered = re.sub(r"\b(\w+)\s+\1\b", r"\1", lowered)
    lowered = re.sub(r"\s+", " ", lowered).strip(" ,.-")
    return lowered

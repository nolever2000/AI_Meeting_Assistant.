import json
import os
import re
from collections.abc import Sequence
from typing import Any

from openai import OpenAI

from .prompt import SYSTEM_PROMPT, build_user_input
from .schema import validate_output
from .utils import ContextMemory, normalize_realtime_text

def _extract_json(raw_text: str) -> dict[str, Any]:
    text = raw_text.strip()
    if not text:
        raise ValueError("Model returned empty output")

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{[\s\S]*\}", text)
        if not match:
            raise ValueError("Model output is not valid JSON") from None
        return json.loads(match.group(0))


class MeetingAssistant:
    def __init__(
        self,
        model: str = "gpt-4.1-mini",
        api_key: str | None = None,
        max_output_tokens: int = 220,
    ) -> None:
        self.model = model
        self.max_output_tokens = max_output_tokens
        self.client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        self.memory = ContextMemory(max_sentences=5)

    def process(self, text: str, context: str | Sequence[str] | None = None) -> dict[str, Any]:
        precleaned = normalize_realtime_text(text)
        input_text = precleaned or text

        effective_context = context if context is not None else self.memory.snapshot()
        user_input = build_user_input(context=effective_context, text=input_text)

        response = self.client.responses.create(
            model=self.model,
            input=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_input},
            ],
            temperature=0,
            max_output_tokens=self.max_output_tokens,
        )

        parsed = _extract_json(response.output_text)
        validated = validate_output(parsed)
        self.memory.add(validated["clean_text"])
        return validated

    def process_stream(self, chunks: Sequence[str], initial_context: Sequence[str] | None = None) -> list[dict[str, Any]]:
        if initial_context:
            self.memory.extend(initial_context)

        results: list[dict[str, Any]] = []
        for chunk in chunks:
            if not chunk or not chunk.strip():
                continue
            results.append(self.process(text=chunk, context=None))
        return results

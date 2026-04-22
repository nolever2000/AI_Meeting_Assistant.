from typing import Any


REQUIRED_KEYS = {"clean_text", "translated_text", "confidence"}


def validate_output(payload: dict[str, Any]) -> dict[str, Any]:
    extra_keys = set(payload.keys()) - REQUIRED_KEYS
    missing_keys = REQUIRED_KEYS - set(payload.keys())

    if missing_keys:
        raise ValueError(f"Missing keys in model output: {sorted(missing_keys)}")

    if extra_keys:
        raise ValueError(f"Unexpected keys in model output: {sorted(extra_keys)}")

    clean_text = payload["clean_text"]
    translated_text = payload["translated_text"]
    confidence = payload["confidence"]

    if not isinstance(clean_text, str):
        raise ValueError("clean_text must be a string")

    if not isinstance(translated_text, str):
        raise ValueError("translated_text must be a string")

    if not isinstance(confidence, (float, int)):
        raise ValueError("confidence must be a number")

    clean_text = clean_text.strip()
    translated_text = translated_text.strip()

    if not clean_text:
        raise ValueError("clean_text must be a non-empty string")

    if not translated_text:
        raise ValueError("translated_text must be a non-empty string")

    confidence = round(float(confidence), 4)
    if confidence < 0.0 or confidence > 1.0:
        raise ValueError("confidence must be in range [0.0, 1.0]")

    return {
        "clean_text": clean_text,
        "translated_text": translated_text,
        "confidence": confidence,
    }

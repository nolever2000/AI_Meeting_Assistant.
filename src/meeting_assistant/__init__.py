import importlib

from .utils import ContextMemory, normalize_realtime_text

__all__ = ["MeetingAssistant", "ContextMemory", "normalize_realtime_text"]


def __getattr__(name: str):
    if name == "MeetingAssistant":
        module = importlib.import_module("meeting_assistant.processor")
        return getattr(module, "MeetingAssistant")
    raise AttributeError(f"module 'meeting_assistant' has no attribute '{name}'")

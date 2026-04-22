import unittest

from meeting_assistant.utils import ContextMemory, normalize_realtime_text


class TestProcessorUtils(unittest.TestCase):
    def test_normalize_realtime_text(self) -> None:
        src = "um we we need to ship this this by friday"
        self.assertEqual(normalize_realtime_text(src), "we need to ship this by friday")

    def test_context_memory(self) -> None:
        memory = ContextMemory(max_sentences=2)
        memory.add("one")
        memory.add("two")
        memory.add("three")
        self.assertEqual(memory.snapshot(), ["two", "three"])


if __name__ == "__main__":
    unittest.main()

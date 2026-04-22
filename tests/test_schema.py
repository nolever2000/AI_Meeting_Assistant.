import unittest

from meeting_assistant.schema import validate_output


class TestSchemaValidation(unittest.TestCase):
    def test_valid_payload(self) -> None:
        payload = {
            "clean_text": "We should move it to next Friday because QA is not done.",
            "translated_text": "Chúng ta nên chuyển sang thứ Sáu tuần tới vì QA chưa xong.",
            "confidence": 0.84,
        }
        result = validate_output(payload)
        self.assertEqual(result["confidence"], 0.84)

    def test_invalid_extra_key(self) -> None:
        payload = {
            "clean_text": "A",
            "translated_text": "B",
            "confidence": 0.7,
            "note": "x",
        }
        with self.assertRaises(ValueError):
            validate_output(payload)


if __name__ == "__main__":
    unittest.main()

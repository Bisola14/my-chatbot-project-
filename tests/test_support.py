import os
import subprocess
import unittest
from unittest.mock import patch

from support import FAQS, FALLBACK, find_intent, reply, ollama_reply


class ReplyTests(unittest.TestCase):
    def test_delivery_variations(self):
        for question in ["How long does DELIVERY take?", "When will it arrive?"]:
            self.assertEqual(reply(question), (FAQS["delivery"], "FAQ", "delivery"))

    def test_return_policy(self):
        self.assertEqual(find_intent("What is your return policy?"), "returns")

    def test_follow_up(self):
        self.assertEqual(reply("Tell me more!", "delivery")[0], FAQS["delivery"])

    def test_human_support(self):
        self.assertEqual(find_intent("Talk to a human"), "contact")

    def test_word_boundary(self):
        self.assertIsNone(find_intent("The bookkeeper is here"))

    @patch.dict(os.environ, {"ENABLE_OLLAMA": "0"})
    def test_offline_fallback(self):
        self.assertEqual(reply("Something unusual"), (FALLBACK, "Fallback", None))

    @patch.dict(os.environ, {"ENABLE_OLLAMA": "1"})
    @patch("support.ollama_reply", return_value="Sample AI reply")
    def test_ai_reply(self, mocked):
        self.assertEqual(reply("Other question"), ("Sample AI reply", "AI", None))
        mocked.assert_called_once()

    @patch("support.subprocess.run", side_effect=subprocess.TimeoutExpired("ollama", 20))
    def test_model_timeout(self, mocked):
        self.assertIsNone(ollama_reply("Other question"))


if __name__ == "__main__":
    unittest.main()

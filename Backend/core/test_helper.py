from rest_framework.test import APITestCase

from .helper import TOPICS, find_topic


class HelperTests(APITestCase):
    def test_matching(self):
        cases = {
            "What are signs of breast cancer?": "breast", "HPV vaccine age": "hpv",
            "fever after chemo": "fever", "I want to die": "crisis", "ನನಗೆ ಜ್ವರ ಇದೆ": "fever",
            "स्तन में गांठ": "breast", "I can’t breathe": "emergency",
        }
        for question, expected in cases.items():
            self.assertEqual(find_topic(question)["id"], expected, question)
        self.assertIsNone(find_topic("tell me about the campaign"))

    def test_every_topic_has_all_languages(self):
        for topic in TOPICS:
            self.assertTrue(all(topic.get(code) for code in ("en", "kn", "hi")), topic["id"])

    def test_api_fallback_and_validation(self):
        reply = self.client.post("/api/helper/ask/", {"question": "xyz", "language": "kn"}, format="json")
        self.assertEqual(reply.status_code, 200)
        self.assertFalse(reply.data["urgent"])
        self.assertEqual(self.client.post("/api/helper/ask/", {}, format="json").status_code, 400)
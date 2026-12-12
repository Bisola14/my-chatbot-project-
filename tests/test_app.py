import unittest
from unittest.mock import patch
from xml.etree.ElementTree import fromstring

from app import app


class RouteTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_web_and_static(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/static/styles.css").status_code, 200)

    def test_json_reply_and_reset(self):
        result = self.client.post("/api/chat", json={"message": "Delivery?"})
        self.assertEqual(result.json["source"], "FAQ")
        self.assertIn("3–5", result.json["reply"])
        self.assertEqual(self.client.post("/api/chat", json={"message": "Tell me more"}).json["source"], "FAQ")
        self.assertEqual(self.client.post("/api/reset").status_code, 200)

    def test_invalid_message(self):
        for data in [[], {}, {"message": ""}, {"message": "x" * 601}]:
            self.assertEqual(self.client.post("/api/chat", json=data).status_code, 400)

    def test_whatsapp_xml(self):
        result = self.client.post("/whatsapp", data={"Body": "Delivery?"})
        self.assertEqual(result.mimetype, "application/xml")
        self.assertIn("3–5", fromstring(result.data).findtext("Message"))

    @patch("app.reply", return_value=("A < B & C", "AI", None))
    def test_xml_escaping(self, _):
        result = self.client.post("/whatsapp", data={"Body": "other question"})
        self.assertEqual(fromstring(result.data).findtext("Message"), "A < B & C")

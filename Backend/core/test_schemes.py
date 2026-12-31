from rest_framework.test import APITestCase


class SchemeTests(APITestCase):
    def ids(self, **answers):
        response = self.client.post("/api/schemes/check/", answers, format="json")
        return [scheme["id"] for scheme in response.data["schemes"]]

    def test_matching(self):
        self.assertEqual(self.ids(age=72, state="karnataka", card="bpl"), ["vay_vandana", "ab_ark", "hmcpf", "pmnrf"])
        self.assertEqual(self.ids(age=69, state="other", card="apl"), ["pmjay"])

    def test_bad_input(self):
        response = self.client.post("/api/schemes/check/", {"age": 200, "state": "x"}, format="json")
        self.assertEqual(response.status_code, 400)
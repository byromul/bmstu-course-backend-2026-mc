from django.test import SimpleTestCase


class PreviewTests(SimpleTestCase):
    def test_preview_returns_scene(self):
        response = self.client.get("/api/v1/preview/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["scene"]["id"], "start")

    def test_wrong_method_has_json_and_allow_header(self):
        response = self.client.post("/api/v1/preview/")
        self.assertEqual(response.status_code, 405)
        self.assertEqual(response["Allow"], "GET")
        self.assertEqual(response.json()["code"], "method_not_allowed")

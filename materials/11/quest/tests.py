from django.test import TestCase


class PreviewTests(TestCase):
    fixtures = ["quest"]

    def test_preview_reads_latest_text_and_orders_actions(self):
        from .models import Scene

        Scene.objects.filter(pk="start").update(text="Вход открыт.")
        response = self.client.get("/api/v1/preview/")
        self.assertEqual(response.status_code, 200)
        scene = response.json()["scene"]
        self.assertEqual(scene["text"], "Вход открыт.")
        self.assertEqual([item["number"] for item in scene["actions"]], [1, 2])
        self.assertTrue(scene["ascii_image"].startswith("  "))

    def test_wrong_method_has_json_and_allow_header(self):
        response = self.client.post("/api/v1/preview/")
        self.assertEqual(response.status_code, 405)
        self.assertEqual(response["Allow"], "GET")
        self.assertEqual(response.json()["code"], "method_not_allowed")

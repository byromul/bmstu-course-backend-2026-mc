from django.test import TestCase

from .models import Player


class SessionTests(TestCase):
    fixtures = ["quest"]

    def test_resume_returns_saved_scene_and_rotates_token(self):
        registration = self.client.post(
            "/api/v1/players/", {"name": "Лина"}, content_type="application/json"
        ).json()
        Player.objects.filter(name="Лина").update(current_scene_id="tower")
        endpoint = "/api/v1/sessions/"
        wrong_code = "00000000" if registration["access_code"] != "00000000" else "00000001"
        wrong = self.client.post(
            endpoint, {"name": "Лина", "access_code": wrong_code}, content_type="application/json"
        )
        self.assertEqual(wrong.status_code, 403)
        response = self.client.post(
            endpoint,
            {"name": "Лина", "access_code": registration["access_code"]},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["scene"]["id"], "tower")
        self.assertNotEqual(response.json()["token"], registration["token"])

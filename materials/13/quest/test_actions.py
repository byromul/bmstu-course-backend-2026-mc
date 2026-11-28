from django.test import TestCase

from .models import Player


class ActionTests(TestCase):
    fixtures = ["quest"]

    def test_only_an_action_from_current_scene_changes_progress(self):
        player = self.client.post(
            "/api/v1/players/", {"name": "Лина"}, content_type="application/json"
        ).json()
        authorization = f"Bearer {player['token']}"
        endpoint = "/api/v1/game/actions/"

        def choose(scene, number):
            return self.client.post(
                endpoint,
                {"scene_id": scene, "number": number},
                content_type="application/json",
                HTTP_AUTHORIZATION=authorization,
            )

        invalid = choose("start", 99)
        self.assertEqual(invalid.status_code, 400)
        self.assertEqual(invalid.json()["code"], "invalid_action")
        self.assertEqual(Player.objects.get(name="Лина").current_scene_id, "start")

        valid = choose("start", 1)
        self.assertEqual(valid.status_code, 200)
        self.assertEqual(valid.json()["scene"]["id"], "tower")
        stale = choose("start", 2)
        self.assertEqual(stale.status_code, 409)
        self.assertEqual(stale.json()["code"], "stale_scene")
        self.assertEqual(Player.objects.get(name="Лина").current_scene_id, "tower")

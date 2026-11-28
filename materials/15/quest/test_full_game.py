from django.test import TestCase


class FullGameTests(TestCase):
    fixtures = ["quest"]

    def post_json(self, path, data, token=None):
        headers = {"Authorization": f"Bearer {token}"} if token is not None else {}
        return self.client.post(
            "/api/v1/" + path, data, content_type="application/json", headers=headers
        )

    def register(self, name):
        response = self.post_json("players/", {"name": name})
        self.assertEqual(response.status_code, 201)
        return response.json()

    def move(self, token, scene_id, number):
        return self.post_json("game/actions/", {"scene_id": scene_id, "number": number}, token)

    def test_two_players_can_resume_and_reach_different_endings(self):
        lina = self.register("Лина")
        mir = self.register("Мир")
        halfway = self.move(lina["token"], "start", 1)
        self.assertEqual(halfway.status_code, 200)
        self.assertEqual(halfway.json()["scene"]["id"], "tower")
        other_end = self.move(mir["token"], "start", 2)
        self.assertEqual(other_end.status_code, 200)
        self.assertTrue(other_end.json()["scene"]["finished"])

        resumed = self.post_json("sessions/", {"name": "Лина", "access_code": lina["access_code"]})
        self.assertEqual(resumed.status_code, 200)
        self.assertEqual(resumed.json()["scene"]["id"], "tower")
        old_token = self.move(lina["token"], "tower", 1)
        self.assertEqual(old_token.status_code, 401)
        token = resumed.json()["token"]
        ending = self.move(token, "tower", 1)
        self.assertEqual(ending.status_code, 200)
        self.assertEqual(ending.json()["scene"]["id"], "rescue")
        self.assertTrue(ending.json()["scene"]["finished"])
        self.assertEqual(other_end.json()["scene"]["id"], "forest")

        from_final = self.move(token, "rescue", 1)
        self.assertEqual(from_final.status_code, 400)
        self.assertEqual(from_final.json()["code"], "invalid_action")

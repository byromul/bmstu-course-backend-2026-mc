from django.test import TestCase


class StateTests(TestCase):
    fixtures = ["quest"]

    def test_only_active_token_can_read_state(self):
        joined = self.client.post(
            "/api/v1/players/", {"name": "Лина"}, content_type="application/json"
        ).json()
        resumed = self.client.post(
            "/api/v1/sessions/",
            {"name": "Лина", "access_code": joined["access_code"]},
            content_type="application/json",
        ).json()

        endpoint = "/api/v1/game/"
        no_token = self.client.get(endpoint)
        self.assertEqual(no_token.status_code, 401)
        self.assertEqual(no_token["WWW-Authenticate"], "Bearer")
        self.assertEqual(no_token.json()["code"], "invalid_token")
        old_token = self.client.get(endpoint, HTTP_AUTHORIZATION=f"Bearer {joined['token']}")
        self.assertEqual(old_token.status_code, 401)
        active_token = self.client.get(endpoint, HTTP_AUTHORIZATION=f"Bearer {resumed['token']}")
        self.assertEqual(active_token.status_code, 200)
        self.assertEqual(active_token.json()["scene"]["id"], "start")

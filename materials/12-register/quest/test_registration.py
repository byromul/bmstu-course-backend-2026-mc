from unittest.mock import patch

from django.contrib.auth.hashers import check_password
from django.test import TestCase

from .accounts import token_hash
from .models import Player


class RegistrationTests(TestCase):
    fixtures = ["quest"]

    @patch("quest.accounts.secrets.randbelow", return_value=1234567)
    def test_registration_preserves_zero_and_stores_hashes(self, random_number):
        response = self.client.post(
            "/api/v1/players/", {"name": " Лина "}, content_type="application/json"
        )
        self.assertEqual(response.status_code, 201)
        body = response.json()
        self.assertEqual(body["access_code"], "01234567")
        self.assertEqual(body["scene"]["id"], "start")
        player = Player.objects.get(name="Лина")
        self.assertTrue(player.access_code_hash.startswith("pbkdf2_sha1$"))
        self.assertTrue(check_password(body["access_code"], player.access_code_hash))
        self.assertEqual(player.active_token_hash, token_hash(body["token"]))

    def test_existing_name_asks_for_access_code(self):
        endpoint = "/api/v1/players/"
        body = {"name": "Лина"}
        self.client.post(endpoint, body, content_type="application/json")
        response = self.client.post(endpoint, body, content_type="application/json")
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.json(), {"code": "name_taken", "message": "Введите код доступа."})

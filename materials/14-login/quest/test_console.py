from unittest import TestCase
from unittest.mock import patch

from game import ApiError, sign_in


class ConsoleTests(TestCase):
    @patch("game.api_request")
    @patch("builtins.input", side_effect=["Лина", "01234567"])
    @patch("builtins.print")
    def test_existing_name_goes_straight_to_code(self, output, read, request):
        request.side_effect = [
            ApiError("name_taken", "Введите код доступа."),
            {"scene": {}, "token": "new"},
        ]
        self.assertEqual(sign_in()["token"], "new")
        self.assertEqual(read.call_args.args, ("Введите код доступа: ",))
        output.assert_not_called()

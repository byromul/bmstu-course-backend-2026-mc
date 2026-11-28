from unittest import TestCase
from unittest.mock import patch

from game import ApiError, ConnectionProblem, play, sign_in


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

    @patch("game.api_request")
    @patch("builtins.input")
    @patch("builtins.print")
    def test_final_prints_only_story(self, output, read, request):
        play({"text": "Конец", "finished": True, "ascii_image": "  *"}, "token")
        output.assert_called_once_with("Конец")
        read.assert_not_called()
        request.assert_not_called()

    @patch("game.api_request")
    @patch("builtins.input", side_effect=["1", "1"])
    @patch("builtins.print")
    def test_lost_reply_reads_state_before_another_move(self, output, read, request):
        request.side_effect = [ConnectionProblem(), {"scene": {"text": "Конец", "finished": True}}]
        play(
            {"id": "start", "text": "Вход", "finished": False, "ascii_image": None, "actions": []},
            "token",
        )
        output.assert_any_call("Исход хода неизвестен.")
        self.assertEqual(request.call_count, 2)
        request.assert_called_with("game/", token="token")

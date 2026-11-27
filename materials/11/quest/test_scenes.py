from unittest import TestCase

from .scenes import scene_payload


class ScenePayloadTests(TestCase):
    def test_actions_are_sorted(self):
        actions = [{"number": 2, "label": "Лес"}, {"number": 1, "label": "Башня"}]
        scene = scene_payload("start", "Вход", "  /\\\n /__\\", actions)
        self.assertEqual([item["number"] for item in scene["actions"]], [1, 2])
        self.assertFalse(scene["finished"])

    def test_empty_actions_mark_a_final_scene(self):
        scene = scene_payload("rescue", "Финал", None, [])
        self.assertIsNone(scene["ascii_image"])
        self.assertTrue(scene["finished"])

from django.db import IntegrityError, transaction
from django.test import TestCase

from .models import Scene, Transition


class TransitionTests(TestCase):
    def test_number_is_unique_within_scene(self):
        start = Scene.objects.create(id="start", text="Начало")
        end = Scene.objects.create(id="end", text="Конец")
        Transition.objects.create(source=start, target=end, number=1, label="Вперёд")
        Transition.objects.create(source=end, target=start, number=1, label="Назад")

        with self.assertRaises(IntegrityError), transaction.atomic():
            Transition.objects.create(source=start, target=end, number=1, label="Дубликат")

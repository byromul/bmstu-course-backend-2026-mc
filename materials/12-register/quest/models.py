from django.db import models


class Scene(models.Model):
    id = models.CharField(max_length=80, primary_key=True)
    text = models.TextField()

    def __str__(self):
        return self.id


class Transition(models.Model):
    source = models.ForeignKey(Scene, on_delete=models.CASCADE, related_name="outgoing")
    target = models.ForeignKey(Scene, on_delete=models.CASCADE, related_name="incoming")
    number = models.PositiveIntegerField()
    label = models.CharField(max_length=120)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(number__gt=0), name="action_number_positive"),
            models.UniqueConstraint(fields=["source", "number"], name="unique_action_per_scene"),
        ]

    def __str__(self):
        return f"{self.source_id}: {self.number}. {self.label}"


class AsciiImage(models.Model):
    scene = models.OneToOneField(Scene, on_delete=models.CASCADE, related_name="image")
    text = models.TextField()

    def __str__(self):
        return self.scene_id


class Player(models.Model):
    name = models.CharField(max_length=40, unique=True)
    current_scene = models.ForeignKey(Scene, on_delete=models.PROTECT)
    access_code_hash = models.CharField(max_length=128)
    active_token_hash = models.CharField(max_length=64, unique=True)

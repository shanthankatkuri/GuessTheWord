from django.db import models
from django.contrib.auth.models import User
from django.conf import settings

class Word(models.Model):
    text = models.CharField(max_length=5, unique=True)

    def __str__(self):
        return self.text

class Game(models.Model):
    player = models.ForeignKey(User, on_delete=models.CASCADE)
    target_word = models.ForeignKey(Word, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    guesses = models.IntegerField(default=0)
    is_completed = models.BooleanField(default=False)
    won = models.BooleanField(default=False)

class Guess(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE)
    guess_word = models.CharField(max_length=5)
    result = models.CharField(max_length=5) 
    guessed_at = models.DateTimeField(auto_now_add=True)
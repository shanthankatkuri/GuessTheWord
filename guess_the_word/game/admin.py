from django.contrib import admin
from .models import Word, Game, Guess

admin.site.register(Word)

@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ['player', 'target_word', 'guesses', 'is_completed', 'won', 'created_at']
    list_filter = ['is_completed', 'won', 'created_at']
    search_fields = ['player__username', 'target_word__text']

@admin.register(Guess)
class GuessAdmin(admin.ModelAdmin):
    list_display = ['game', 'guess_word', 'result', 'guessed_at']
    list_filter = ['guessed_at']
    search_fields = ['guess_word', 'game__player__username']
from django.shortcuts import redirect, render
from django.db.models import Count, Q
from datetime import datetime
from django.utils import timezone
from .models import Word, Game, Guess
import random


def game_view(request):
    if not request.user.is_authenticated:
        return redirect('login')

    today = timezone.now().date()
    games_today = Game.objects.filter(player=request.user, created_at__date=today).count()

    # If user already played 3 games today and no ongoing game
    if games_today >= 3 and "game_id" not in request.session:
        return render(request, "game/max_games.html")

    # Handle play again
    if request.method == "POST" and "play_again" in request.POST:
        random_word = random.choice(Word.objects.all())
        game = Game.objects.create(player=request.user, target_word=random_word)
        request.session["game_id"] = game.id
        return redirect("game")

    # Load current game from session or create new one
    game = None
    if "game_id" in request.session:
        try:
            game = Game.objects.get(id=request.session["game_id"], player=request.user)
        except Game.DoesNotExist:
            game = None

    if not game:
        random_word = Word.objects.order_by('?').first()
        game = Game.objects.create(player=request.user, target_word=random_word)
        request.session["game_id"] = game.id

    guess_result = None
    error = None
    message = None

    # Handle guess submission
    if request.method == "POST" and "guess" in request.POST:
        guess_word = request.POST.get("guess", "").upper()

        if len(guess_word) != 5:
            error = "Guess must be 5 letters."
        elif game.guesses >= 5:
            message = "Game Over"
        else:
            target_word = game.target_word.text.upper()
            result = ""

            for i in range(5):
                if guess_word[i] == target_word[i]:
                    result += "G"  # Green (correct position)
                elif guess_word[i] in target_word:
                    result += "O"  # Orange (wrong position, exists)
                else:
                    result += "X"  # Grey (not in word)

            Guess.objects.create(game=game, guess_word=guess_word, result=result)
            game.guesses += 1

            if guess_word == target_word or game.guesses == 5:
                game.is_completed = True
                if guess_word == target_word:
                    game.won = True
                    message = "🎉 Congratulations! You guessed the word correctly!"
                else:
                    message = f"Game Over! The word was: {target_word}"
                if "game_id" in request.session:
                    del request.session["game_id"]

            game.save()
            guess_result = result

    guesses = Guess.objects.filter(game=game)

   # After getting guesses
    guesses_with_colors = []
    for guess in guesses:
        letters = []
        for i, letter in enumerate(guess.guess_word):
            color_code = guess.result[i]
            letters.append({
                'letter': letter,
                'color': color_code
            })
        guesses_with_colors.append(letters)

    return render(request, "game/game.html", {
        "game": game,
        "guess_result": guess_result,
        "error": error,
        "message": message,
        "guesses_with_colors": guesses_with_colors
    })

def daily_report(request):
    """Report showing stats for a specific day"""
    if not request.user.is_staff:
        return redirect('home')
    
    selected_date = request.GET.get('date', timezone.now().date())
    
    if isinstance(selected_date, str):
        selected_date = datetime.strptime(selected_date, '%Y-%m-%d').date()
    
    # Get games for the selected date
    games = Game.objects.filter(created_at__date=selected_date, is_completed=True)
    
    # Calculate statistics
    total_users = games.values('player').distinct().count()
    total_games = games.count()
    correct_guesses = games.filter(won=True).count()
    
    context = {
        'selected_date': selected_date,
        'total_users': total_users,
        'total_games': total_games,
        'correct_guesses': correct_guesses,
    }
    
    return render(request, 'game/daily_report.html', context)


def user_report(request):
    """Report showing stats for a specific user"""
    if not request.user.is_staff:
        return redirect('home')
    
    from django.contrib.auth.models import User
    users = User.objects.all()
    selected_user_id = request.GET.get('user_id')
    
    context = {'users': users}
    
    if selected_user_id:
        selected_user = User.objects.get(id=selected_user_id)
        games = Game.objects.filter(player=selected_user, is_completed=True).order_by('-created_at')
        
        # Group by date
        game_stats = []
        for game in games:
            date = game.created_at.date()
            game_stats.append({
                'date': date,
                'target_word': game.target_word.text,
                'guesses': game.guesses,
                'won': game.won
            })
        
        context['selected_user'] = selected_user
        context['game_stats'] = game_stats
    
    return render(request, 'game/user_report.html', context)

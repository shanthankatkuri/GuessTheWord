from django.urls import path
from . import views

urlpatterns = [
    path("", views.game_view, name="game"),
    path("reports/daily/", views.daily_report, name="daily_report"),
    path("reports/user/", views.user_report, name="user_report"),
]
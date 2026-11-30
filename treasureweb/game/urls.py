from django.urls import path
from . import views

urlpatterns = [
    path('', views.welcome, name='index'), #displays board, scores, gives opt to choose player
    path('create/', views.create_or_regen_game, name='create_game'),
    path('player/display/<symbol>/', views.get_player_display, name='player_display'), ##playable board for p int
    path('player/move/<symbol>/', views.move_player_display, name='player_move'), #moves player based on button.
]
from django.urls import path
from . import views

urlpatterns = [
    # path('game/new/', views.create_game, name='create_game'),


    path('', views.welcome, name='index'), #displays board, scores, gives opt to choose player
    path('create/', views.create_or_regen_game, name='create_game'),
    path('player/display/<symbol>/', views.get_player_display, name='player_display'), ##playable board for p int
    path('player/move/<int:player_id>/', views.move_player, name='player_move'), #moves player based on button.
    
    # path('player/', views.get_all_players, name='players'),
    # path('player/<int:player_id>/', views.get_player, name='player'),
    # path('player/<str:name>/', views.get_player, name='player'),
    # path('player/create/<str:name>/', views.create_player, name='player_create'),
    # path('player/update/<int:player_id>/', views.UpdatePlayer.as_view(), name='player_update'),
]
    # path('player/create/', views.CreatePlayer.as_view(), name='player_create'),
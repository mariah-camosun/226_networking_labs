from django.shortcuts import render
from django.http import HttpResponse
from django.urls import reverse_lazy
from django.views.generic.edit import CreateView, UpdateView
from .models import Board, Player, Tile, Barrier, Treasure
# from .cls import Board, Player, Tile
# Create your views here.

# ===============DATABASE CHANGES=====================
# ====================================================
# ~~~~~~~~~~~~~~~BOARD~~~~~~~~~~~~~~~~
def create_game(self):
    board = Board.Board(10, 5, 4)
    players = board.get_players()
    p1 = players[0]
    p2 = players[1]

    Board_Model.create_board(board.get_size(), board.get_barrier_count(), board.get_treasure_count())

def show_game():
    board_str = str(board)
    board_str += "<br>"
    board_str += "Player 1 Score " + (str)(p1.get_score())
    board_str += "<br>"
    board_str += "Player 2 Score " + (str)(p2.get_score())
    create_player_at( "One", p1.get_name(), p1.get_coords()[0], p1.get_coords()[1] )
    create_player_at( "Two", p2.get_name(), p2.get_coords()[0], p2.get_coords()[1] )
    output = "<div style='align-content: center; height: 100vh;'><h4 class='h4' style='text-align: center; margin-top: -4em;'>New game started!</h4>"
    # output += "<br>"
    output += "<p style='font-family: monospace; text-align: center; margin-top: 30px;'>"
    output += board_str
    output += "</p></div>"
    return HttpResponse( output )    

def get_board():
    board = Board.objects.all()
    if len(board) is not 1:
        return HttpResponse( 'Problem Retrieving Gameboard')
    else:
        return board

# ~~~~~~~~~~~~~~~PLAYER~~~~~~~~~~~~~~~~
def create_or_update_player(name):
    players = Player.objects.filter(name=name)
    if (players and len(players)==1): # single player with name found
        player = players[0]
        # update_player_position(player, row, col)
        # update_player_score(player, 0)
        return player
    elif (players): # player name found, belongs to more than one player
        return None
    else: # no player with name found
        Player.create_player(name).save()
        player = ( Player.objects.filter(name=name) )[0]
        return player

def get_player(name:str):
    players = Player_Model.objects.filter(name=name)
    if len(players) == 1:
        player = players[0]
        return player
    else:
        raise LookupError 

def get_player(player_id:int):
    players = Player_Model.objects.filter(pk=player_id)
    if len(players) == 1:
        player = players[0]
        return player
    else:
        raise LookupError

def get_all_player_objects():
    return Player_Model.objects.all()

def update_player_position(player, row, col):
    player.row = row
    player.col = col
    player.save()
    return player

def update_player_score(player, score):
    player.score = score
    player.save()
    return player

def join_game(self):
    board = get_board()
    players = get_all_players()
    p1 = players[0]
    p2 = players[1]
    board_str = str(board)
    board_str += "<br>"
    board_str += "Player 1 Score " + (str)(p1.get_score())
    board_str += "<br>"
    board_str += "Player 2 Score " + (str)(p2.get_score())
    output = f"<div style='align-content: center; height: 100vh;'><h4 class='h4' style='text-align: center; margin-top: -4em;'>Player {player.name}</h4>"
    # output += "<br>"
    output += "<p style='font-family: monospace; text-align: center; margin-top: 30px;'>"
    output += board_str
    output += "</p>"
    output += "<button type='button'>&UPWARDSARROW</button>"
    output += "</div>"
    return HttpResponse( output )

def play_game_as(self):
    pass

# ===============WEBSITE DISPLAY======================
# ====================================================
def build_new_board():


    grid = []
    for self.grid.append( [ Tile() for _ in range (size) ] )


build_board_display
    board = get_board()

def welcome(request):
    # build HTTP for player number ask (header)
    out = "<h3 class='h3' style='text-align: center; margin-top: 50px;'>"
    out += "Welcome! Do you want to be "
    out += "<a href='/game/player/create/One/0/0/' >Player One</a>"
    out +=" or " 
    out += "<a href='/game/player/create/Two/0/1/'>Player Two</a>"
    out += "?</h3>"

    #get or make board


    return HttpResponse(out)

def get_player_display(request, name:str):
    players = Player_Model.objects.filter(name=name)
    if len(players) == 1:
        player = players[0]
        return HttpResponse( f'Player {player.name} is at row {player.row} and col {player.col}')
    else:
        return HttpResponse( 'No such player')

# def get_player_display(request, player_id:int):
#     players = Player_Model.objects.filter(pk=player_id)
#     if len(players) == 1:
#         player = players[0]
#         return HttpResponse( f'Player {player.name} is at row {player.row} and col {player.col}')
#     else:
#         return HttpResponse( 'No such player')

def get_all_players(request):
    players = get_all_player_objects()
    result = ''
    for player in players:
        result += str(player) + '<br>'
    return HttpResponse(result)

def create_player(request, name):
    try:
        get_board()
    except:
        out = "<h3 class='h3' style='text-align: center; margin-top: 50px;'>"
        out += "Problem Finding Game - "
        out += "<a href='/game/create/' >Start a new game?</a>"
        out += "</h3>"
        return HttpResponse( out )
    
    player = create_or_update_new_player_at(name, row, col)

    if player:
        return HttpResponse( f'Player {player.name} created at row {player.row}, col {player.col} <br> score = {player.score}')
    else:
        return HttpResponse( 'Problem Finding Player' )

class UpdatePlayer(UpdateView):
    model = Player
    fields = ['row', 'col', 'score']
    success_url = reverse_lazy('players')


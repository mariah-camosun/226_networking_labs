from django.shortcuts import render
from django.http import HttpResponse
from django.urls import reverse_lazy
from django.template.loader import render_to_string
from django.views.generic.edit import CreateView, UpdateView
from .cls import constants, Board, Player, Tile
from .cls. CustExcept import  RetrievalError, InvalidMoveError
from .models import BoardData, BoardRow, PlayerData, TileData
# Create your views here.

# ===============DATABASE CHANGES=====================
# ====================================================
# ~~~~~~~~~~~~BOARD~~~~~~~~~~~~~~~~
def create_or_regen_game():
    board = Board.Board(10, 5, 4)
    # print(board)
    data = BoardData.create_or_regen_game( board )
    # print(data) 

def get_board_data():
    board = BoardData.objects.select_for_update().all()

    if not board:
        raise RetrievalError( 'No Current Game')
        return
    elif len( board ) > 1:
        raise RetrievalError( "Could not identify game")
        return

    return board[0]

def get_game_controller():
    return get_board_data().reconstruct_game()

def get_players():
        players = PlayerData.objects.select_for_update().all()

        if (not players or len( players ) < 2 ):
            raise RetrievalError( 'Missing players')
        elif len( players ) > 2:
            raise RetrievalError( 'Could not identify players')
        return players

def get_player(symbol):
        players = PlayerData.objects.select_for_update().filter( symbol=symbol ) 

        if (not players or len( players ) < 1 ):
            raise RetrievalError( 'Missing player')
        elif len( players ) > 1:
            raise RetrievalError( 'Could not identify player')
        return players[0]      

def update_player_position(symbol, x, y):
    player = get_player( symbol )
    player.move( col, row)
    return player

def update_player_score(player, score):
    player.score = score
    player.save()
    return player

def play_game_as(self):
    pass

# ===============WEBSITE DISPLAY======================
# ====================================================
# ~~~~~~~~~~~~PAGES~~~~~~~~~~~~~~~~
def welcome(request):
    # build HTTP for player number ask (header)
    out = "<h2 style='text-align: center; margin-top: 50px;'>"
    out += "Welcome! Do you want to be "
    out += "<a href='/game/player/display/1/'>Player One</a>"
    out +=", " 
    out += "<a href='/game/player/display/2/'>Player Two</a>"
    out += ",</h2>"
    out += "<h3 style='text-align: center;'>"
    out +=" or "
    out += "<a href='/game/create/'>start a new game</a>" 
    out += "?</h3>"

    try:
        out += build_game_parag()
    except Exception as e:
        out += "<p style='font-family: monospace; text-align: center;'>"
        out += "<span style='font-size: 1.5rem;'>"        
        out +=  str(e)
        out += "</span></p>"

    return HttpResponse( out )

def new_game(request):
    create_or_regen_game()
    return welcome(request)

def join_game(self):
    board = get_board_data()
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

def get_player_display(request, symbol):
    try:
        player = get_player(symbol)
        header_text = f"Player {player.get_name()}"
    except RetrievalError as e:
        header_text = f'{e}'
    
    return HttpResponse( build_game_frame(request, header_text, symbol) )

def move_player_display(request, symbol):
    direction = request.POST.get('direction')

    try:
        player_data = get_player( symbol )
        move( player_data, direction )
        header_text = f"Player {player_data.get_name()}"
    except RetrievalError as e:
        header_text = f'{e}'

    return HttpResponse( build_game_frame(request, header_text, symbol) )

# ~~~~~~~~~~~~HELPERS~~~~~~~~~~~~~~~~
def build_game_parag():
    board = get_board_data()
    players = get_players()
    p1 = players[0]
    p2 = players[1]

    out = "<p style='font-family: monospace; text-align: center;'>"
    out += "<span style='font-size: 1.5rem;'>"
    out += prettify_board( board )
    out += "</span>"
    out += "<span style='font-size: 1.2rem;'>"
    out += "<br>"
    out += "Player One Score " + (str)(p1.get_score())
    out += "<br>"
    out += "Player Two Score " + (str)(p2.get_score())
    out += "</span>"
    out += "</p>"

    return out

def build_game_frame( request, header_text, player_symbol=None ):
    output = "<div style='align-content: center; height: 100vh;'>"

    output += f"<h2 class='h2' style='text-align: center; margin-top: -4em;'>"
    output += f"{header_text}</h2>"

    try:
        output += build_game_parag()
    except Error as e:
        output +=  str(e)

    if (player_symbol):
        output += get_buttons( request, player_symbol )

    output += "</div>"
    return output    

def get_buttons( request, symbol ):
    return render_to_string( 'game/player_buttons.html', { 'symbol': symbol, 'constants': constants, }, request = request)

def prettify_board( board ):
    '''
    transforms the raw board string recieved from the server to a prettier 
    format for displaying in terminal
    :param board: BoardData instance, the active board
    :returns string: 'pretty' version of string
    '''
    board_size = board.get_size()
    board_str = str( board )
    newBoard = ''
    col_counter = 0
    for c in board_str:
        if not ( c == "X" or c == "$" or c == "_"):
            if int(c) == 1:
                color = 'RoyalBlue'
            else:
                color = 'FireBrick'
            out = f"<span style='color: {color}; font-weight: bold;'>"
            out += c
            out += "</span>"
            c = out
        newBoard += c
        col_counter += 1
        if col_counter == board_size:
            newBoard += '<br>'
            col_counter = 0
        else:
            newBoard += ' '            
    return newBoard

def move( player_data, direction ):
    game = get_game_controller()
    player = game.get_player( int(player_data.get_symbol()) )
    player.move( direction )

    xt, yt = player.get_coords()
    score = player.get_score()
    player_data.set_player_data(xt, yt, score)
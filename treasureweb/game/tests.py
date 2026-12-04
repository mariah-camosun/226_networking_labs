from django.test import TestCase
from models import BoardData, BoardRow, PlayerData, TileData
import views
from .cls import Board
from .cls.CustExcept import RetrievalError, InvalidMoveError

# Create your tests here.

class CreateBoardTestCase(TestCase):
    def setup(self):
        self.client.post('/game/create/')
        return views.get_board_data()

    def test_create_new_board(self):
        b = self.setup()
        self.assertEqual(b.get_size() == 10)
        self.assertEqual(b.get_barrier_number() == 5)
        self.assertEqual(b.get_treasure_number() == 4)

    def test_new_board_tiles(self):
        b = self.setup()
        tiles = TileData.objects.all()
        self.assertEqual( tiles.count() == 100 )
        treasure_tiles = TileData.objects.filter( TileData.value > 0 )
        self.assertEqual( treasure_tiles.count() == 4 )
        barrier_tiles = TileData.objects.filter( TileData.is_barrier == True )
        self.assertEqual( 11 <= barrier_tiles.count() <= (5*4) )
        player_tiles = TileData.objects.filter( TileData.player_here != None )
        self.assertEqual( player_tiles.count() == 2 )

    def test_new_board_player_create(self, board):
        b = self.setup()        
        players = PlayerData.objects.all()
        self.assertEqual( players.count() == 2 )
        self.assertEqual( players[0].get_name() == 'One' )
        self.assertEqual( players[0].get_symbol() == '1' )
        self.assertEqual( players[0].get_score() == 0 )
        self.assertEqual( players[1].get_name() == 'Two' )
        self.assertEqual( players[1].get_symbol() == '2' )
        self.assertEqual( players[1].get_score() == 0 )

    def duplicate_board_error(self, board):
        prev_board = BoardData.objects.all()

        board_data = BoardData( 
            size = 10,
            barrier_number = 5,
            treasure_number = 4
        )
        board_data.save()

        try:
            views.get_board_data()
            self.fail() #does not exist, crashes, fails test
        except RetrievalError as e:
            pass # do nothing; in this case, passes test

    def missing_board_error(self, board):
        BoardData.objects.all().delete()

        try:
            views.get_board_data()
            self.fail() #does not exist, crashes, fails test
        except RetrievalError as e:
            pass # do nothing; in this case, passes test



        
class PlayerMovementTestCase(TestCase):
    def setup_empty(self):
        board = Board.Board(10, 0, 0)
        board = BoardData.objects.all()

        return views.get_board_data


class PlayerTestCase(TestCase):



# TEST:
# 
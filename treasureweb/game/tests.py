from django.test import TestCase
from .models import BoardData, BoardRow, PlayerData, TileData
from .views import *
from .cls import Board, Tile
from .cls.CustExcept import RetrievalError, InvalidMoveError

# Create your tests here.

class CreateBoardTestCase(TestCase):
    def setup(self):
        self.client.post('/game/create/')
        return get_board_data()

    def test_create_new_board(self):
        b = self.setup()
        self.assertEqual(b.get_size(), 10)
        self.assertEqual(b.get_barrier_number(), 5)
        self.assertEqual(b.get_treasure_number(), 4)

    def test_new_board_tiles(self):
        b = self.setup()
        tiles = TileData.objects.all()
        self.assertEqual( tiles.count(), 100 )
        treasure_tiles = TileData.objects.filter( value__gt=0 )
        self.assertEqual( treasure_tiles.count(), 4 )
        barrier_tiles = TileData.objects.filter( is_barrier=True )
        self.assertLessEqual( barrier_tiles.count(), 5*4 )
        self.assertGreaterEqual( barrier_tiles.count(), 11 )
        player_tiles = TileData.objects.exclude( player_here = None )
        # print( player_tiles )
        # print( b )
        self.assertEqual( player_tiles.count(), 2 )

    def test_new_board_player_create(self):
        b = self.setup()        
        players = PlayerData.objects.all()
        self.assertEqual( players.count(), 2 )
        self.assertEqual( players[0].get_name(), 'One' )
        self.assertEqual( players[0].get_symbol(), '1' )
        self.assertEqual( players[0].get_score(), 0 )
        self.assertEqual( players[1].get_name(), 'Two' )
        self.assertEqual( players[1].get_symbol(), '2' )
        self.assertEqual( players[1].get_score(), 0 )

    def duplicate_board_error(self):
        prev_board = BoardData.objects.all()

        board_data = BoardData( 
            size = 10,
            barrier_number = 5,
            treasure_number = 4
        )
        board_data.save()

        try:
            get_board_data()
            self.fail() #does not exist, crashes, fails test
        except RetrievalError as e:
            pass # do nothing; in this case, passes test

    def missing_board_error(self):
        BoardData.objects.all().delete()

        try:
            get_board_data()
            self.fail() #does not exist, crashes, fails test
        except RetrievalError as e:
            pass # do nothing; in this case, passes test

class UnitTestPlayerTileLink(TestCase):
    def test_new_board_player_Tile_Link(self):
        board = Board.Board(10, 0, 0)
        BoardData.create_or_regen_game(board)

        board_data = BoardData.objects.all()[0]
        players = PlayerData.objects.all()

        tile = players[0].get_tile()
        self.assertEqual(tile.get_player(), players[0])

        tile = players[1].get_tile()
        self.assertEqual(tile.get_player(), players[1])

        return board, board_data

    def test_recreate_player_Player_Tile_Link(self):
        board, board_data = self.test_new_board_player_Tile_Link()

        PlayerData.create_or_regen_player_at( "One", 1, 0, 0, board_data, board)
        PlayerData.create_or_regen_player_at( "Two", 2, 9, 9, board_data, board)

        players = PlayerData.objects.all()

        tile = players[0].get_tile()
        self.assertEqual(tile.get_player(), players[0])

        tile = players[1].get_tile()
        self.assertEqual(tile.get_player(), players[1])

        return board, players[0], players[1], board_data

    def test_recreate_tile_Player_Tile_Link(self):
        board, board_data = self.test_new_board_player_Tile_Link()

        PlayerData.create_or_regen_player_at( "One", 1, 0, 0, board_data, board)
        PlayerData.create_or_regen_player_at( "Two", 2, 9, 9, board_data, board)

        BoardRow.create_or_regen_row(board_data, 0)
        players = PlayerData.objects.all()
        tile = players[0].get_tile()
        self.assertEqual(tile.get_player(), players[0])        

        BoardRow.create_or_regen_row(board_data, 9)
        players = PlayerData.objects.all()
        tile = players[1].get_tile()
        self.assertEqual(tile.get_player(), players[1])

        # print( "at board psn 0,0", board.get_coord_tile(0,0).get_contents() )
        row = BoardRow.objects.filter(row=0)[0]
        TileData.create_or_regen_tile( row, 0, board.get_coord_tile(0,0) )
        players = PlayerData.objects.all()
        # print( 'player array', players )
        tile = players[0].get_tile()
        self.assertEqual(tile.get_player(), players[0])


        row2 = BoardRow.objects.filter(row=9)[0]
        TileData.create_or_regen_tile( row2, 9, board.get_coord_tile(9,9) )
        players = PlayerData.objects.all()
        tile = players[1].get_tile()
        self.assertEqual(tile.get_player(), players[1])

        return board, players[0], players[1]

    def test_player_move(self):
        board_obj, board_data = self.test_new_board_player_Tile_Link()
        # board_data = BoardData.objects.filter().all()[0]
        players = PlayerData.objects.all()
        p1 = players[0]
        p2 = players[1]
        
        self.assertEqual( p1.tiledata.get_coords(), board_obj.get_player(1).get_coords() )
        self.assertEqual( p2.tiledata.get_coords(), board_obj.get_player(2).get_coords() )
        print( "pre-move, players from obj",  players[0].get_symbol(), players[0].get_coords(), "from data", p1.get_coords() )
        print( "pre-move, players from obj",  players[1].get_symbol(), players[1].get_coords(), "from data", p2.get_coords() )        

        move( p1, constants.DOWN )
        move( p2, constants.UP )
        print( "post-move, players from obj",  players[0].get_symbol(), players[0].get_coords(), "from data", p1.get_coords() )
        print( "post-move, players from obj",  players[1].get_symbol(), players[1].get_coords(), "from data", p2.get_coords() )        
        
        self.assertEqual( p1.tiledata.get_coords(), board_obj.get_player(1).get_coords() )
        self.assertEqual( p2.tiledata.get_coords(), board_obj.get_player(2).get_coords() )

class PlayerMovementTestCase(TestCase):
    def setup_empty_w_players(self):
        board = Board.Board(10, 0, 0)
        BoardData.create_or_regen_game(board)
   
        board_data = BoardData.objects.all()[0]

        PlayerData.create_or_regen_player_at( "One", 1, 0, 0, board_data, board)
        PlayerData.create_or_regen_player_at( "Two", 2, 9, 9, board_data, board)

        players = PlayerData.objects.all()
        p1 = players[0]
        p2 = players[1]
        self.assertEqual( p1.get_coords(), (0,0) )
        self.assertEqual( p2.get_coords(), (9,9) )

        #initial position assertions
        self.assertEqual( p1.get_score(), 0)
        self.assertEqual( p2.get_score(), 0)
        self.assertEqual( p1.get_name(), "One")
        self.assertEqual( p2.get_name(), "Two")

        return get_board_data(), p1, p2, board

    def setup_barriers_test(self):

        board = Board.Board(10, 0, 0)
        BoardData.create_or_regen_game(board)
   
        board_data = BoardData.objects.all()[0]

        PlayerData.create_or_regen_player_at( "One", 1, 2, 2, board_data, board)
        PlayerData.create_or_regen_player_at( "Two", 2, 9, 9, board_data, board)

        players = PlayerData.objects.all()
        p1 = players[0]
        p2 = players[1]
        self.assertEqual( p1.get_coords(), (2,2) )
        self.assertEqual( p2.get_coords(), (9,9) )

        #initial position assertions
        self.assertEqual( p1.get_score(), 0)
        self.assertEqual( p2.get_score(), 0)
        self.assertEqual( p1.get_name(), "One")
        self.assertEqual( p2.get_name(), "Two")

        board_data = get_board_data()

        self.assertEqual(board_data.get_barrier_number(), 0)

        # place barrier on board onject and save data
        ## Trap Player 1
        board.get_coord_tile( 2,1 ).set_to_barrier(False)
        TileData.create_or_regen_tile( BoardRow.objects.filter(row=2)[0],1, board.get_coord_tile( 2,1 ))
        self.assertEqual( TileData.objects.filter( row=BoardRow.objects.filter(row=2)[0], col=1 )[0].get_is_barrier(), True )

        board.get_coord_tile( 1,2 ).set_to_barrier(False)
        TileData.create_or_regen_tile( BoardRow.objects.filter(row=1)[0],2, board.get_coord_tile( 1,2 ))
        self.assertEqual( TileData.objects.filter( row=BoardRow.objects.filter(row=1)[0], col=2 )[0].get_is_barrier(), True )

        board.get_coord_tile( 2,3 ).set_to_barrier(False)
        TileData.create_or_regen_tile( BoardRow.objects.filter(row=2)[0],3, board.get_coord_tile( 2,3 ))
        self.assertEqual( TileData.objects.filter( row=BoardRow.objects.filter(row=2)[0], col=3 )[0].get_is_barrier(), True )

        board.get_coord_tile( 3,2 ).set_to_barrier(False)
        TileData.create_or_regen_tile( BoardRow.objects.filter(row=3)[0],2, board.get_coord_tile( 3,2 ))
        self.assertEqual( TileData.objects.filter( row=BoardRow.objects.filter(row=3)[0], col=2 )[0].get_is_barrier(), True )

        # setup move after hit barrier w player 2

        board.get_coord_tile( 7,9 ).set_to_barrier(False)
        TileData.create_or_regen_tile( BoardRow.objects.filter(row=7)[0],9, board.get_coord_tile( 7,9 ))
        self.assertEqual( TileData.objects.filter( row=BoardRow.objects.filter(row=7)[0], col=9 )[0].get_is_barrier(), True )        

        return get_board_data(), p1, p2, board
    
    def setup_treasure_test(self):
        board_data, p1, p2, board = self.setup_empty_w_players()

        # print(board_data.get_treasure_number())
        self.assertEqual(board_data.get_treasure_number(), 0)

        # place treasure on board onject and save data
        board.get_coord_tile( 1,1 ).set_to_treasure( 1 )
        BoardRow.objects.filter(row=1)[0]
        TileData.create_or_regen_tile( BoardRow.objects.filter(row=1)[0] ,1, board.get_coord_tile( 1,1 ))
        # self.assertEqual( TileData.objects.filter( row=BoardRow.objects.filter(row=1)[0], col=1 )[0].get_value(), 1 )

        board.get_coord_tile( 2,2 ).set_to_treasure( 1 )
        TileData.create_or_regen_tile( BoardRow.objects.filter(row=2)[0],2, board.get_coord_tile( 2,2 ))
        # self.assertEqual( TileData.objects.filter( row=2, col=2 )[0].get_value(), 1 )

        board.get_coord_tile( 3,3 ).set_to_treasure( 5 )
        TileData.create_or_regen_tile( BoardRow.objects.filter(row=3)[0],3, board.get_coord_tile( 3,3 ))
        # self.assertEqual( TileData.objects.filter( row=3, col=3 )[0].get_value(), 5 )

        board.get_coord_tile( 9,9 ).set_to_treasure( 1 )
        TileData.create_or_regen_tile( BoardRow.objects.filter(row=9)[0],9, board.get_coord_tile( 9,9 ))
        # self.assertEqual( TileData.objects.filter( row=9, col=9 )[0].get_value(), 1 )

        board.get_coord_tile( 8,8 ).set_to_treasure( 1 )
        TileData.create_or_regen_tile( BoardRow.objects.filter(row=8)[0],8, board.get_coord_tile( 8,8 ))
        # self.assertEqual( TileData.objects.filter( row=8, col=8 )[0].get_value(), 1 )
        
        board.get_coord_tile( 7,7 ).set_to_treasure( 5 )
        TileData.create_or_regen_tile( BoardRow.objects.filter(row=7)[0],7, board.get_coord_tile( 7,7 ))
        # self.assertEqual( TileData.objects.filter( row=7, col=7 )[0].get_value(), 5 )

        self.assertEqual( p1.get_score(), 0)
        self.assertEqual( p2.get_score(), 0)
        return get_board_data(), p1, p2, board

    def test_player_move_off_board(self):
        _, p1, p2, _ = self.setup_empty_w_players()

        #attempting to move off the board
        self.client.post('player/move/1/', {'direction': constants.UP}), #moves player based on button.
        self.assertEqual( PlayerData.objects.filter( symbol=1 )[0].get_coords(), (0,0) )
        self.assertEqual( PlayerData.objects.filter( symbol=1 )[0].get_score(), 0 )
            
        self.client.post('player/move/1/', {'direction': constants.LEFT}), #moves player based on button.
        self.assertEqual( p1.get_coords(), (0,0) )
        self.assertEqual( p1.get_score(), 0)

        self.client.post('player/move/2/', {'direction': constants.DOWN}), #moves player based on button.
        self.assertEqual( p2.get_coords(), (9,9) )
        self.client.post('player/move/2/', {'direction': constants.RIGHT}), #moves player based on button.
        self.assertEqual( p2.get_coords(), (9,9) )
        self.assertEqual( p2.get_score(), 0)

    def test_player_move_empty_space(self):
        _, p1, p2, _ = self.setup_empty_w_players()
        # self.setup_barriers_test()

        board = get_board_data()
        players = get_players() # data model
        p1 = players[0]
        p2 = players[1]

        self.assertEqual(p1.get_coords(), (0,0) )
        self.assertEqual(p1.get_score(), 0 )


    #     # move into empty space
    #     response = self.client.post('/game/player/move/1/', {'direction': constants.DOWN}) #moves player based on button.
    #     p1.refresh_from_db()
    #     self.assertEqual( p1.get_coords(), (0,1) )
    #     self.client.post('/game/player/move/1/', {'direction': constants.RIGHT}) #moves player based on button.
    #     p1.refresh_from_db()
    #     self.assertEqual( p1.get_coords(), (1,1) )
    #     self.client.post('/game/player/move/1/', {'direction': constants.RIGHT}) #moves player based on button.
    #     p1.refresh_from_db()
    #     self.assertEqual( p1.get_coords(), (2,1) )
    #     self.client.post('/game/player/move/1/', {'direction': constants.RIGHT}) #moves player based on button.
    #     p1.refresh_from_db()
    #     self.assertEqual( p1.get_coords(), (3,1) )
    #     self.client.post('/game/player/move/1/', {'direction': constants.DOWN}) #moves player based on button.
    #     p1.refresh_from_db()
    #     self.assertEqual( p1.get_coords(), (3,2) )
    #     self.client.post('/game/player/move/1/', {'direction': constants.DOWN}) #moves player based on button.
    #     p1.refresh_from_db()
    #     self.assertEqual( p1.get_coords(), (3,3) )
    #     self.client.post('/game/player/move/1/', {'direction': constants.UP}) #moves player based on button.
    #     p1.refresh_from_db()
    #     self.assertEqual( p1.get_coords(), (3,2) )
    #     self.client.post('/game/player/move/1/', {'direction': constants.LEFT}) #moves player based on button.
    #     p1.refresh_from_db()
    #     self.assertEqual( p1.get_coords(), (2,2) )
    #     self.assertEqual( p1.get_score(), 0)

    #     self.client.post('/game/player/move/2/', {'direction': constants.UP}) #moves player based on button.
    #     p2.refresh_from_db()
    #     self.assertEqual( p2.get_coords(), (9,8) )
    #     self.client.post('/game/player/move/2/', {'direction': constants.LEFT}) #moves player based on button.
    #     p2.refresh_from_db()
    #     self.assertEqual( p2.get_coords(), (8,8) )
    #     self.client.post('/game/player/move/2/', {'direction': constants.LEFT}) #moves player based on button.
    #     p2.refresh_from_db()
    #     self.assertEqual( p2.get_coords(), (7,8) )
    #     self.client.post('/game/player/move/2/', {'direction': constants.LEFT}) #moves player based on button.
    #     p2.refresh_from_db()
    #     self.assertEqual( p2.get_coords(), (6,8) )
    #     self.client.post('/game/player/move/2/', {'direction': constants.UP}) #moves player based on button.
    #     p2.refresh_from_db()
    #     self.assertEqual( p2.get_coords(), (6,7) )
    #     self.client.post('/game/player/move/2/', {'direction': constants.UP}) #moves player based on button.
    #     p2.refresh_from_db()
    #     self.assertEqual( p2.get_coords(), (6,6) )
    #     self.client.post('/game/player/move/2/', {'direction': constants.DOWN}) #moves player based on button.
    #     p2.refresh_from_db()
    #     self.assertEqual( p2.get_coords(), (6,7) )
    #     self.client.post('/game/player/move/2/', {'direction': constants.RIGHT}) #moves player based on button.
    #     p2.refresh_from_db()
    #     self.assertEqual( p2.get_coords(), (7,7) )
    #     self.assertEqual( p2.get_score(), 0)

    # def test_player_move_barriers(self):
    #     _, p1, p2, _ = self.setup_barriers_test()

    #     self.assertEqual( p1.get_coords(), (2,2) ) # p1 initial position

    #     self.client.post('player/move/1/', {'direction': constants.DOWN}), #moves player based on button.
    #     self.assertEqual( p1.get_coords(), (2,2) )

    #     self.client.post('player/move/1/', {'direction': constants.UP}), #moves player based on button.
    #     self.assertEqual( p1.get_coords(), (2,2) )

    #     self.client.post('player/move/1/', {'direction': constants.RIGHT}), #moves player based on button.
    #     self.assertEqual( p1.get_coords(), (2,2) )

    #     self.client.post('player/move/1/', {'direction': constants.LEFT}), #moves player based on button.
    #     self.assertEqual( p1.get_coords(), (2,2) )

    # def test_player_move_treasure(self):
    #     _, p1, p2, board = self.setup_empty_w_players()
    #     self.setup_treasure_test()

    #     self.assertEqual( TileData.objects.filter( row=BoardRow.objects.filter(row=1)[0], col=1 )[0].get_value(), 1 )
    #     self.client.post('/game/player/move/1/', {'direction': constants.DOWN}), #moves player based on button.
    #     self.assertEqual( p1.get_score(), 0)
    #     self.client.post('/game/player/move/1/', {'direction': constants.RIGHT}), #moves player based on button.
    #     self.assertEqual( p1.get_coords(), (1,1) )
    #     self.assertEqual( p1.get_score(), 1)
    #     self.assertEqual( TileData.objects.filter( row=BoardRow.objects.filter(row=1)[0], col=1 )[0].get_value(), 0 )
    #     self.assertEqual( board.get_coord_tile(1,1).check_is_treasure, False)

    #     self.assertEqual( TileData.objects.filter( row=BoardRow.objects.filter(row=2)[0], col=2 )[0].get_value(), 1 )
    #     self.client.post('/game/player/move/1/', {'direction': constants.RIGHT}), #moves player based on button.
    #     p1.refresh_from_db()
    #     self.assertEqual( p1.get_score(), 1)
    #     self.client.post('/game/player/move/1/', {'direction': constants.DOWN}), #moves player based on button.
    #     p1.refresh_from_db()
    #     self.assertEqual( p1.get_score(), 2)
    #     self.assertEqual( p1.get_coords(), (2,2) )
    #     self.assertEqual( TileData.objects.filter( row=BoardRow.objects.filter(row=2)[0], col=2 )[0].get_value(), 0 )
    #     self.assertEqual( board.get_coord_tile(2,2).check_is_treasure, False)

    #     self.assertEqual( TileData.objects.filter( row=BoardRow.objects.filter(row=3)[0], col=3 )[0].get_value(), 1 )
    #     self.client.post('/game/player/move/1/', {'direction': constants.RIGHT}), #moves player based on button.
    #     p1.refresh_from_db()
    #     self.assertEqual( p1.get_score(), 2)
    #     self.client.post('/game/player/move/1/', {'direction': constants.DOWN}), #moves player based on button.
    #     p1.refresh_from_db()
    #     self.assertEqual( p1.get_score(), 7)
    #     self.assertEqual( p1.get_coords(), (3,3) )
    #     self.assertEqual( TileData.objects.filter( row=BoardRow.objects.filter(row=3)[0], col=3 )[0].get_value(), 0 )
    #     self.assertEqual( board.get_coord_tile(3,3).check_is_treasure, False)



    #     self.assertEqual( TileData.objects.filter( row=BoardRow.objects.filter(row=8)[0], col=8 )[0].get_value(), 1 )
    #     self.client.post('/game/player/move/2/', {'direction': constants.UP}), #moves player based on button.
    #     p2.refresh_from_db()
    #     self.assertEqual( p1.get_score(), 0)
    #     self.client.post('/game/player/move/2/', {'direction': constants.LEFT}), #moves player based on button.
    #     p2.refresh_from_db()
    #     self.assertEqual( p2.get_score(), 1)
    #     self.assertEqual( p2.get_coords(), (8,8) )
    #     self.assertEqual( TileData.objects.filter( row=8, col=8 )[0].get_value(), 0 )
    #     self.assertEqual( board.get_coord_tile(8,8).check_is_treasure, False)

    #     self.assertEqual( TileData.objects.filter( row=BoardRow.objects.filter(row=7)[0], col=7 )[0].get_value(), 1 )
    #     self.client.post('/game/player/move/2/', {'direction': constants.LEFT}), #moves player based on button.
    #     p2.refresh_from_db()
    #     self.assertEqual( p1.get_score(), 1)
    #     self.client.post('/game/player/move/2/', {'direction': constants.UP}), #moves player based on button.
    #     p2.refresh_from_db()
    #     self.assertEqual( p2.get_score(), 2)
    #     self.assertEqual( p2.get_coords(), (7,7) )
    #     self.assertEqual( TileData.objects.filter( row=7, col=7 )[0].get_value(), 0 )
    #     self.assertEqual( board.get_coord_tile(7,7).check_is_treasure, False)

    #     self.assertEqual( TileData.objects.filter( row=BoardRow.objects.filter(row=6)[0], col=6 )[0].get_value(), 1 )
    #     self.client.post('/game/player/move/2/', {'direction': constants.LEFT}), #moves player based on button.
    #     p2.refresh_from_db()
    #     self.assertEqual( p1.get_score(), 2)
    #     self.client.post('/game/player/move/2/', {'direction': constants.UP}), #moves player based on button.
    #     p2.refresh_from_db()
    #     self.assertEqual( p2.get_score(), 5)
    #     self.assertEqual( p2.get_coords(), (6,6) )
    #     self.assertEqual( TileData.objects.filter( row=6, col=6 )[0].get_value(), 0 )
    #     self.assertEqual( board.get_coord_tile(6,6).check_is_treasure, False)


    #     # board.get_coord_tile( column: int, row: int ).set_to_treasure( treasure_value: int )
    #     # board.get_coord_tile( column: int, row: int ).set_to_barrier( is_origin: bool )


    #     # Tile.create_or_regen_tile(cls, row, x, tile_object)


    #     # move into treasure

    #     # move into barrier
    


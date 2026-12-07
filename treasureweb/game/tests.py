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


class PlayerMovementTestCase(TestCase):
    def setup_empty(self):
        # new game ->
        # create or regen game - but empty
        board = Board.Board(10,0,0)
        data = BoardData.create_or_regen_game( board )
        
        players_data = PlayerData.objects.all()
        self.assertEqual( players_data.count(), 2)
        p1 = players_data[0]
        p2 = players_data[1]

        tiles = TileData.objects.all()
        self.assertEqual( tiles.count(), 100)

        self.assertEqual( p1.get_score(), 0 )
        self.assertEqual( p2.get_score(), 0 )

        # move p1 to 3,3 & p2 to 9,9
        if (p2.get_coords()==(3,3)):
            p2.set_new_coords(9,9)
            p2.refresh_from_db()
            self.assertEqual( p2.get_coords(), (9,9) )
        p1x, p1y = p1.get_coords()
        print( p1x, p1y)
        p1.set_new_coords(3,3)
        p1.refresh_from_db()
        self.assertEqual( p1.get_coords(), (3,3) )

        p2.set_new_coords(9,9)
        p2.refresh_from_db()
        self.assertEqual( p2.get_coords(), (9,9) )

    def test_player_move_normal(self):
        print("basic move test")
        self.setup_empty()

        p1 = PlayerData.objects.all()[0]

        self.client.post('/game/player/move/1/', {'direction': constants.DOWN})
        p1.refresh_from_db()
        self.assertEqual( p1.get_coords(), (3,4) )

        self.client.post('/game/player/move/1/', {'direction': constants.UP})
        p1.refresh_from_db()
        self.assertEqual( p1.get_coords(), (3,3) ) 

        self.client.post('/game/player/move/1/', {'direction': constants.RIGHT})
        p1.refresh_from_db()
        self.assertEqual( p1.get_coords(), (4,3) ) 

        self.client.post('/game/player/move/1/', {'direction': constants.LEFT})
        p1.refresh_from_db()
        self.assertEqual( p1.get_coords(), (3,3) ) 

    def test_player_move_offboard(self):
        print("out of bounds test")
        self.setup_empty()

        players = PlayerData.objects.all()
        p1 = players[0]
        p2 = players[1]


        self.assertEqual( p2.get_coords(), (9,9) ) 
        self.client.post('/game/player/move/2/', {'direction': constants.DOWN})
        p2.refresh_from_db()
        self.assertEqual( p2.get_coords(), (9,9) )

        self.client.post('/game/player/move/2/', {'direction': constants.RIGHT})
        p2.refresh_from_db()
        self.assertEqual( p2.get_coords(), (9,9) ) 

        self.client.post('/game/player/move/2/', {'direction': constants.UP})
        p2.refresh_from_db()
        self.assertEqual( p2.get_coords(), (9,8) ) 

        self.client.post('/game/player/move/2/', {'direction': constants.LEFT})
        p2.refresh_from_db()
        self.assertEqual( p2.get_coords(), (8,8) )

        self.client.post('/game/player/move/2/', {'direction': constants.DOWN})
        self.client.post('/game/player/move/2/', {'direction': constants.DOWN})
        p2.refresh_from_db()
        self.assertEqual( p2.get_coords(), (8,9) )

        self.client.post('/game/player/move/2/', {'direction': constants.RIGHT})
        self.client.post('/game/player/move/2/', {'direction': constants.RIGHT})
        p2.refresh_from_db()
        self.assertEqual( p2.get_coords(), (9,9) )

        #move player 1 to other end
        self.client.post('/game/player/move/1/', {'direction': constants.UP})        
        self.client.post('/game/player/move/1/', {'direction': constants.UP})        
        self.client.post('/game/player/move/1/', {'direction': constants.UP})        
        self.client.post('/game/player/move/1/', {'direction': constants.LEFT})        
        self.client.post('/game/player/move/1/', {'direction': constants.LEFT})        
        self.client.post('/game/player/move/1/', {'direction': constants.LEFT})        
        p1.refresh_from_db()
        self.assertEqual( p1.get_coords(), (0,0) )
        
        self.client.post('/game/player/move/1/', {'direction': constants.UP})        
        p1.refresh_from_db()
        self.assertEqual( p1.get_coords(), (0,0) )

        self.client.post('/game/player/move/1/', {'direction': constants.LEFT})        
        p1.refresh_from_db()
        self.assertEqual( p1.get_coords(), (0,0) )

        self.client.post('/game/player/move/1/', {'direction': constants.DOWN})        
        p1.refresh_from_db()
        self.assertEqual( p1.get_coords(), (0,1) )

        self.client.post('/game/player/move/1/', {'direction': constants.RIGHT})        
        p1.refresh_from_db()
        self.assertEqual( p1.get_coords(), (1,1) )

        self.client.post('/game/player/move/1/', {'direction': constants.UP})        
        self.client.post('/game/player/move/1/', {'direction': constants.UP})        
        p1.refresh_from_db()
        self.assertEqual( p1.get_coords(), (1,0) )

        self.client.post('/game/player/move/1/', {'direction': constants.LEFT})        
        self.client.post('/game/player/move/1/', {'direction': constants.LEFT})        
        p1.refresh_from_db()
        self.assertEqual( p1.get_coords(), (0,0) )

    def test_player_move_barrier(self):
        print("barrier test")
        self.setup_empty()

        players = PlayerData.objects.all()
        p1 = players[0]
        p2 = players[1]


        self.assertEqual( p1.get_coords(), (3,3) ) 
        self.assertEqual( p2.get_coords(), (9,9) ) 

        # add barriers around p1 test blocks
        row = BoardRow.objects.all()
        tile = TileData.objects.filter( row=row[3], col=2)[0]
        tile.set_barrier()
        tile = TileData.objects.filter( row=row[3], col=4)[0]
        tile.set_barrier()
        tile = TileData.objects.filter( row=row[2], col=3)[0]
        tile.set_barrier()
        tile = TileData.objects.filter( row=row[4], col=3)[0]
        tile.set_barrier()

        # add barrier beside p2 (test move barrier move works as shoudl)
        tile = TileData.objects.filter( row=row[9], col=7)[0]
        tile.set_barrier()
        tile = TileData.objects.filter( row=row[8], col=7)[0]
        tile.set_barrier()
        tile = TileData.objects.filter( row=row[7], col=7)[0]
        tile.set_barrier()

        # test move into barrier fails (p1)
        self.client.post('/game/player/move/1/', {'direction': constants.DOWN})
        p1.refresh_from_db()
        self.assertEqual( p1.get_coords(), (3,3) )

        self.client.post('/game/player/move/1/', {'direction': constants.UP})
        p1.refresh_from_db()
        self.assertEqual( p1.get_coords(), (3,3) )

        self.client.post('/game/player/move/1/', {'direction': constants.RIGHT})
        p1.refresh_from_db()
        self.assertEqual( p1.get_coords(), (3,3) )

        self.client.post('/game/player/move/1/', {'direction': constants.LEFT})
        p1.refresh_from_db()
        self.assertEqual( p1.get_coords(), (3,3) )


        # self.client.post('/game/player/move/2/', {'direction': constants.DOWN})
        # p2.refresh_from_db()
        # self.assertEqual( p2.get_coords(), (9,9) )  
        # 

        self.client.post('/game/player/move/2/', {'direction': constants.LEFT})
        p2.refresh_from_db()
        self.assertEqual( p2.get_coords(), (8,9) )
        self.client.post('/game/player/move/2/', {'direction': constants.LEFT})
        p2.refresh_from_db()
        self.assertEqual( p2.get_coords(), (8,9) )
        self.client.post('/game/player/move/2/', {'direction': constants.RIGHT})
        p2.refresh_from_db()
        self.assertEqual( p2.get_coords(), (9,9) )

        self.client.post('/game/player/move/2/', {'direction': constants.UP})
        p2.refresh_from_db()
        self.assertEqual( p2.get_coords(), (9,8) )

        self.client.post('/game/player/move/2/', {'direction': constants.LEFT})
        p2.refresh_from_db()
        self.assertEqual( p2.get_coords(), (8,8) )
        self.client.post('/game/player/move/2/', {'direction': constants.LEFT})
        p2.refresh_from_db()
        self.assertEqual( p2.get_coords(), (8,8) )
        self.client.post('/game/player/move/2/', {'direction': constants.RIGHT})
        p2.refresh_from_db()
        self.assertEqual( p2.get_coords(), (9,8) )

    def test_player_move_treasure(self):
        print("treasure test")
        self.setup_empty()

        players = PlayerData.objects.all()
        p1 = players[0]
        p2 = players[1]

        self.assertEqual( p1.get_coords(), (3,3) ) 
        self.assertEqual( p2.get_coords(), (9,9) ) 

        # add treasures around p1 (line)
        row = BoardRow.objects.all()
        tile = TileData.objects.filter( row=row[4], col=3)[0]
        tile.set_value_treasure(1)
        tile_t = TileData.objects.filter( row=row[4], col=3)[0] # test value set
        self.assertEqual( tile_t.get_value(), 1)        
        tile = TileData.objects.filter( row=row[6], col=3)[0]
        tile.set_value_treasure(3)
        tile = TileData.objects.filter( row=row[8], col=4)[0]
        tile.set_value_treasure(1)

        #add treasures by p2
        tile = TileData.objects.filter( row=row[7], col=9)[0]
        tile.set_value_treasure(1)
        tile = TileData.objects.filter( row=row[5], col=9)[0]
        tile.set_value_treasure(3)
        tile = TileData.objects.filter( row=row[4], col=8)[0]
        tile.set_value_treasure(1)
        self.assertEqual( tile_t.get_value(), 1) # first treasure tile still value = 1


        # use p1 to collect treasures
        self.assertEqual( p1.get_score(), 0 )

        tile_t = TileData.objects.filter( row=row[4], col=3)[0]
        self.assertEqual( tile_t.get_coords(), (3,4))
        self.assertEqual( tile_t.get_value(), 1)
        self.client.post('/game/player/move/1/', {'direction': constants.DOWN})
        p1.refresh_from_db()
        tile_t.refresh_from_db()
        self.assertEqual( p1.get_coords(), (3,4) )
        self.assertEqual( p1.get_score(), 1 ) 
        self.assertEqual( tile_t.get_value(), 0)

        tile_t = TileData.objects.filter( row=row[5], col=3)[0]
        self.assertEqual( tile_t.get_value(), 0)
        self.client.post('/game/player/move/1/', {'direction': constants.DOWN})
        p1.refresh_from_db()
        tile_t.refresh_from_db()
        self.assertEqual( p1.get_coords(), (3,5) )
        self.assertEqual( p1.get_score(), 1 ) 
        self.assertEqual( tile_t.get_value(), 0)

        tile_t = TileData.objects.filter( row=row[6], col=3)[0]
        self.assertEqual( tile_t.get_value(), 3)
        self.client.post('/game/player/move/1/', {'direction': constants.DOWN})
        p1.refresh_from_db()
        tile_t.refresh_from_db()
        self.assertEqual( p1.get_coords(), (3,6) )
        self.assertEqual( p1.get_score(), 4 ) 
        self.assertEqual( tile_t.get_value(), 0)

        tile_t = TileData.objects.filter( row=row[7], col=3)[0]
        self.assertEqual( tile_t.get_value(), 0)
        self.client.post('/game/player/move/1/', {'direction': constants.DOWN})
        p1.refresh_from_db()
        tile_t.refresh_from_db()
        self.assertEqual( p1.get_coords(), (3,7) )
        self.assertEqual( p1.get_score(), 4 ) 
        self.assertEqual( tile_t.get_value(), 0)

        tile_t = TileData.objects.filter( row=row[8], col=3)[0]
        self.assertEqual( tile_t.get_value(), 0)
        self.client.post('/game/player/move/1/', {'direction': constants.DOWN})
        p1.refresh_from_db()
        tile_t.refresh_from_db()
        self.assertEqual( p1.get_coords(), (3,8) )
        self.assertEqual( p1.get_score(), 4 ) 
        self.assertEqual( tile_t.get_value(), 0)

        tile_t = TileData.objects.filter( row=row[8], col=4)[0]
        self.assertEqual( tile_t.get_value(), 1)
        self.client.post('/game/player/move/1/', {'direction': constants.RIGHT})
        p1.refresh_from_db()
        tile_t.refresh_from_db()
        self.assertEqual( p1.get_coords(), (4,8) )
        self.assertEqual( p1.get_score(), 5 ) 
        self.assertEqual( tile_t.get_value(), 0)

        tile_t = TileData.objects.filter( row=row[8], col=5)[0]
        self.assertEqual( tile_t.get_value(), 0)
        self.client.post('/game/player/move/1/', {'direction': constants.RIGHT})
        p1.refresh_from_db()
        tile_t.refresh_from_db()
        self.assertEqual( p1.get_coords(), (5,8) )
        self.assertEqual( p1.get_score(), 5 ) 
        self.assertEqual( tile_t.get_value(), 0)


        # use p2 to collect treasures
        self.assertEqual( p2.get_score(), 0 )

        tile_t = TileData.objects.filter( row=row[8], col=9)[0]
        self.assertEqual( tile_t.get_value(), 0)
        self.client.post('/game/player/move/2/', {'direction': constants.UP})
        p2.refresh_from_db()
        tile_t.refresh_from_db()
        self.assertEqual( p2.get_coords(), (9,8) )
        self.assertEqual( p2.get_score(), 0 ) 
        self.assertEqual( tile_t.get_value(), 0)

        tile_t = TileData.objects.filter( row=row[7], col=9)[0]
        self.assertEqual( tile_t.get_value(), 1)
        self.client.post('/game/player/move/2/', {'direction': constants.UP})
        p2.refresh_from_db()
        tile_t.refresh_from_db()
        self.assertEqual( p2.get_coords(), (9,7) )
        self.assertEqual( p2.get_score(), 1 ) 
        self.assertEqual( tile_t.get_value(), 0)

        tile_t = TileData.objects.filter( row=row[6], col=9)[0]
        self.assertEqual( tile_t.get_value(), 0)
        self.client.post('/game/player/move/2/', {'direction': constants.UP})
        p2.refresh_from_db()
        tile_t.refresh_from_db()
        self.assertEqual( p2.get_coords(), (9,6) )
        self.assertEqual( p2.get_score(), 1 ) 
        self.assertEqual( tile_t.get_value(), 0)

        tile_t = TileData.objects.filter( row=row[5], col=9)[0]
        self.assertEqual( tile_t.get_value(), 3)
        self.client.post('/game/player/move/2/', {'direction': constants.UP})
        p2.refresh_from_db()
        tile_t.refresh_from_db()
        self.assertEqual( p2.get_coords(), (9,5) )
        self.assertEqual( p2.get_score(), 4 ) 
        self.assertEqual( tile_t.get_value(), 0)

        tile_t = TileData.objects.filter( row=row[4], col=9)[0]
        self.assertEqual( tile_t.get_value(), 0)
        self.client.post('/game/player/move/2/', {'direction': constants.UP})
        p2.refresh_from_db()
        tile_t.refresh_from_db()
        self.assertEqual( p2.get_coords(), (9,4) )
        self.assertEqual( p2.get_score(), 4 ) 
        self.assertEqual( tile_t.get_value(), 0)

        tile_t = TileData.objects.filter( row=row[4], col=8)[0]
        self.assertEqual( tile_t.get_value(), 1)
        self.client.post('/game/player/move/2/', {'direction': constants.LEFT})
        p2.refresh_from_db()
        tile_t.refresh_from_db()
        self.assertEqual( p2.get_coords(), (8,4) )
        self.assertEqual( p2.get_score(), 5 ) 
        self.assertEqual( tile_t.get_value(), 0)

        tile_t = TileData.objects.filter( row=row[4], col=7)[0]
        self.assertEqual( tile_t.get_value(), 0)
        self.client.post('/game/player/move/2/', {'direction': constants.LEFT})
        p2.refresh_from_db()
        tile_t.refresh_from_db()
        self.assertEqual( p2.get_coords(), (7,4) )
        self.assertEqual( p2.get_score(), 5 ) 
        self.assertEqual( tile_t.get_value(), 0)

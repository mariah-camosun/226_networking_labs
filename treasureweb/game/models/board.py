from django.db import models

class Board(models.Model):
    size = models.IntegerField()
    barrier_number = models.IntegerField()
    treasure_number = models.IntegerField()
    # board_str = models.TextField()

    def clean()

    def __init__(cls, size, barriers, treasures):
        '''
        Creates new board

        :param size: number of tiles per side of board
        :param barrier_number: number of barrier blocks to generate (multiple tiles per block)
        :param treasure_number: number of treasures to generate
        '''
        # these 3 will potentially raise value and type errors 
        validate_size( size )
        validate_barrier_number( barriers )
        validate_treasure_number( treasures )

        model = cls(  
            size = size,
            barriers = barriers,
            treasures = treasures,
            )

        board = make_board(size, barriers, treasures)

        self.make_empty_board( size )
        self.make_barriers( barrier_number )
        self.make_treasures( treasure_number )

        self.players = [ ]        
        p1 = self.make_initial_player()
        p2 = self.make_new_player()

    def __str__(self)->str:
        '''
        returns a sting representing the current state of the board

        :return: str, current board state
        '''
        output = ""
        for row in self.grid:
            for tile in row:
                output += tile.__str__()
                output += "  "
            output += "<br>"
        # output += "\nnum treasures remaining: " + (str)(self.treasure_count) + "\n"
        # output += self.report_player_scores()
        return output


# init functions
    def make_empty_board(self, size):
        '''
        make an empty board of size x size tiles
        sets tile count to size**2, clears treasure and barrier counts
        '''
            self.size = size
            self.grid = []
            self.set_treasure_count( 0 )
            self.set_barrier_count( 0 )

        for item in range( size ):
            self.grid.append( [ Tile() for _ in range (size) ] )

    def make_barriers( self, barrier_number: int )->None:
        '''
        generate board barriers

        :param barrier_number: number of barrier blocks to make
        :return: bool is_valid
        '''
        board_size = self.get_size()
        try: 
            self.validate_barrier_number(barrier_number)
        except ValueError:
            # max_blocks = (board_size*board_size)*.2/4
            # if barrier_number <= 0:
            #     print( "must have at least 1 barrier block, and no more than ", max_blocks)
            # else: 
            #     print(f"{barrier_number} is too many barriers for board size, at current size, generate no more than ", max_blocks)
            #     print("increase board size, or decrease number of barriers")
            raise
        except TypeError:
            # print(barrier_number + "is not a number")
            raise
        else:            
            for i in range( barrier_number ): 
                self.make_one_barrier( board_size )

    def make_one_barrier( self, board_size: int, column=None, row=None )->None:
        '''
        create 1 'block' of barriers (2x2 tiles) at a random position
        includes check for complete overlap and increments barrierCount on success

        # NOTE realized I can eliminate this parameter wherever it is used
        :param board_size: int, size of board
        '''
        x = column
        y = row
        while(True):
            if ( x == None or y == None):
                origin_tile, x, y = self.randomize_position()
            else:
                origin_tile = self.get_coord_tile( x,y )
            is_success = origin_tile.set_to_barrier( True )
            if ( not is_success ):
                break

        #once successfull barrier origin, add 1 to barrierCount
        self.set_barrier_count( self.get_barrier_count()+1 )

        board_size = self.get_size()

        # if barrier would overflow an edge, wrap overflow barrier tiles (set coord value = 0)
        if ( x+1 == board_size ):
            x2 = 0
        else:
            x2 = x+1
        if ( y+1 == board_size ):
            y2 = 0
        else:
            y2 = y+1

        # add remaining barrier tiles of the 2x2 barrier
        self.get_coord_tile(x2,y).set_to_barrier( False )        
        self.get_coord_tile(x2,y2).set_to_barrier( False )        
        self.get_coord_tile(x,y2).set_to_barrier( False )        

    def make_treasures( self, treasure_number: int )->bool:
        '''
        generate board treasures

        :param treasure_number: number of treasures to make
        :return: bool is_valid
        '''
        board_size = self.get_size()               
        try: 
            self.validate_treasure_number(treasure_number)
        except ValueError:
            raise
            # max_blocks = (board_size*board_size)*.05
            # if treasure_number <= 0:
            #     print( "must have at least 1 treasures, and no more than ", max_blocks)
            # else: 
            #     print("Too many treasures for board size, at current size, generate no more than ", max_blocks)
            #     print("increase board size, or decrease number of treasures")
            # return False
        except TypeError:
            raise
            # print(treasure_number + "is not a number")
            # return False
        else:            
            for i in range( treasure_number ):
                self.make_one_treasure()

    def make_one_treasure( self )->None:
        '''
        create 1 treasure at a random position
        includes check for previous tile contents and increments treasure_count on success
        '''
        board_size = self.get_size()
        while(True):
            x = random.randint(0, board_size-1)
            y = random.randint(0, board_size-1)
            treasure_tile = self.get_coord_tile(x,y)
            is_success = treasure_tile.set_to_treasure( 1 )
            if ( is_success ):
                break

        #once successfull treasure, add 1 to treasure_count
        self.set_treasure_count( self.get_treasure_count() + 1 )

    def make_initial_player( self )->Player:
        Player.set_player_count(0)
        return self.make_new_player()

    def make_new_player( self )->Player:
        '''
        creates a new player and places it on a random empty tile

        :return: Player, the new player
        '''
        '''
        creates a new player and places it on a random empty tile

        :return: Player, the new player
        '''
        while True:
            tile, column, row = self.randomize_position()
            if tile.get_contents() == None:
                # place new player instance into contents
                new_player = tile.set_contents( Player( column, row, self ) )
                self.players.append( new_player )
                return new_player

    def randomize_position(self):
        '''
        get a random board position and return tile, if any

        :return: tile instance: Tile, x-coordinate: int, y-coordinate: int
        '''
        board_size = self.get_size()
        column = random.randint(0, board_size-1)
        row = random.randint(0, board_size-1)
        tile = self.get_coord_tile( column, row )
        return tile, column, row


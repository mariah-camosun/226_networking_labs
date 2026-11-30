from django.db import models, transaction
# from . import const
from .cls.Board import Board
from .cls.Player import Player
from .cls.Tile import Tile
from .cls.Treasure import Treasure
from .cls.Barrier import Barrier
from .cls. CustExcept import  RetrievalError, InvalidMoveError

# Create your models here.

class BoardData(models.Model):
    size = models.IntegerField()
    barrier_number = models.IntegerField()
    treasure_number = models.IntegerField()

    @classmethod
    @transaction.atomic
    def create_or_regen_game(cls, board_object): #note NOT BoardData

        if ( cls.objects.all() ):
            cls.objects.all().delete()

        board_data = cls( 
            size = board_object.get_size(),
            barrier_number = board_object.get_barrier_count(),
            treasure_number = board_object.get_treasure_count()
        )
        board_data.save()

        size = board_data.size
        # copy over rows and tiles (columns)
        for y in range(size):
            row = BoardRow.create_or_regen_row( board_data, y)
            for x in range(size):
                TileData.create_or_regen_tile( row, x, board_object.get_coord_tile( x, y ))

        #copy over players & update players' tile
        players = board_object.get_players()

        x1, y1 = players[0].get_coords()
        x2, y2 = players[1].get_coords()

        PlayerData.create_or_regen_player_at( "One", players[0].get_symbol(), x1, y1, board_data)
        PlayerData.create_or_regen_player_at( "Two", players[1].get_symbol(), x2, y2, board_data)

        board_data.full_clean()
        board_data.save()
        return board_data

    def reconstruct_game(self):
        board_data = BoardData.objects.all()

        if len(board_data) != 1:
            raise RetrievalError("Cannot retrieve game")

        board_data = board_data[0]
        size = board_data.get_size()
        board = Board.init_empty_board( size )
        board.set_treasure_count( board_data.get_treasure_number() )
        board.set_barrier_count( board_data.get_barrier_number() )

        players = self.reconstruct_players( board )

        tiles = TileData.objects.order_by('row__row', 'col')

        if len(tiles) != (size*size):
            raise RetrievalError('Board and contents out of sync')

        for y in range(size):
            row = tiles.filter( row__row = y )
            # for x in range(size):
            for tiledata in row:
                x, _ = tiledata.get_coords()
                tile = board.get_coord_tile( x, y )

                treasure_value = tiledata.get_value()
                is_barrier = tiledata.get_is_barrier()
                player = tiledata.get_player()

                content = None

                if (treasure_value):
                    content = Treasure( treasure_value )
                elif ( is_barrier ):
                    content = Barrier(False)
                elif ( player ):
                    player_num = player.get_symbol()
                    if player_num == 1:
                        content = players[0]
                    else:
                        content = players[1]
                tile.set_contents( content )

        return board

    def reconstruct_players( self, board ):
        players_data = PlayerData.objects.order_by('symbol')
        if len(players_data) != 2:
            raise RetrievalError('incorrect number of players')
        
        players = []

        for player_data in players_data:
            player = board.get_player( player_data.get_symbol() )
            px, py = player_data.get_coords()
            player.set_coords( px, py )
            player.set_score( player_data.get_score() )   
            players.append( player )

        return players

    def __str__(self):
        out = ''
        for row in self.boardrow_set.all():
            out += str(row)
            # out += '\n'
        return out.strip()

    def get_size(self):
        return self.size

    def get_barrier_number(self):
        return self.barrier_number
    
    def get_treasure_number(self):
        return self.treasure_number
    def set_treasure_number( self, count ):
        self.treasure_number = count

class BoardRow(models.Model):
    board = models.ForeignKey( BoardData, on_delete=models.CASCADE )
    row = models.IntegerField()

    class Meta:
        ordering = ['row']

    def __str__(self):
        out = ''
        for tile in self.tiledata_set.all():
            out += str(tile.get_symbol())
            # out += ' '
        return out.strip()

    @classmethod
    def create_or_regen_row(cls, board, row):

        rows = cls.objects.order_by('pk').filter(row = row)

        if ( rows ):
            row_data = rows[0]
            cls.objects.exclude(pk=row_data.pk).filter(row = row).delete()
        else:
            row_data = cls(board = board, row = row)
        row_data.full_clean()
        row_data.save()
        return row_data

class PlayerData(models.Model):
    name=models.CharField(max_length=3)
    symbol=models.CharField(max_length=1)
    score=models.IntegerField()
    board=models.ForeignKey(BoardData, on_delete=models.CASCADE)

    class meta:
        ordering = ['symbol']

    def __str__(self):
        x, y = self.get_coords()
        return f'{self.name} {self.symbol} @ ({x},{y})'

    @classmethod
    def create_or_regen_player_at(cls, name, symbol, x, y, board_data):

        # currently get around move restriction by deleting the old player
        # and creating a brand new one. Wont work well if/once multi-game comes into consideration
        players = cls.objects.order_by('pk').filter(symbol=symbol).delete()
        player = cls(board=board_data, name=name, symbol=symbol, score=0)
        player.save()

        locn = TileData.objects.filter( col=x, row__row=y) # builds from successful board obj, should never hit the error
        locn = locn[0]
        locn.set_new_player(player)
        locn.set_symbol( player.symbol )
        locn.full_clean()
        locn.save()

        player.full_clean()
        player.save()
        return player
    # def create_player_at(cls, name, row, col):
        # model = cls(name=name, row=row, col=col, score=0)

    def get_coords(self):
        '''
        returns a tuple (x,y) coordinates of player
        '''
        return self.tiledata.get_coords()
    def get_tile(self):
        tile = self.tiledata[0]
        if len(tile) > 1:
            raise RetrievalError('Problem retrieving player tile data')
        return tile

    @transaction.atomic
    def set_new_coords(self, x, y):

        tile_i = self.tiledata
        tile_i.set_has_player( None )
        tile_i.save()

        tile_t = TileData.objects.filter( row__row=y, col=x)
        if len(tile_t) != 1:
            raise RetrievalError

        tile_t[0].set_has_player( self )
        tile_t[0].save()   

    def get_name(self):
        return self.name

    def get_symbol(self):
        return self.symbol

    def get_score(self):
        return self.score
    @transaction.atomic
    def set_score( self, points ):
        self.score = points
        self.save()
    # @transaction.atomic
    # def increase_score( self, points ):
        self.score += points 
        self.save() 
    @transaction.atomic
    def clear_score(self):
        self.scsore = 0
        self.save()

    @transaction.atomic
    def set_player_data( self, x, y, score ):
        self.set_score( score )
        self.set_new_coords( x, y )

    # @transaction.atomic
    # def move(self, dir):
    #     xi, yi = self.get_coords()
    #     xt, yt = (xi, yi)

    #     match dir:
    #         case constants.UP: 
    #             yt = yt - 1
    #         case constants.DOWN:
    #             yt = yt + 1
    #         case constants.LEFT: 
    #             xt = xt - 1
    #         case constants.RIGHT:
    #             xt = xt + 1

    #     tile_i = self.get_tile()
    #     tile_t = TileData.objects.filter(row__row = yt,  col = xt)

    #     tile_i.clear()
    #     try:
    #         tile_t.set_has_player()
    #     except InvalidMoveError as e:
    #         # print(e)
    #         pass

    #     # player.move_player # the instance object on board not the table data!
    #     self.save()

class TileData(models.Model):
    row=models.ForeignKey( BoardRow, on_delete=models.CASCADE )
    col=models.IntegerField()
    value=models.IntegerField( default=0 )
    is_barrier=models.BooleanField( default = False)
    player_here=models.OneToOneField( 
        PlayerData, 
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        default=None
        )

    class Meta:
        ordering = ['row','col']

    @classmethod
    def create_or_regen_tile(cls, row, x, tile_object): #note NOT TileData
        tiles = cls.objects.order_by('pk').filter( col=x, row=row )
        
        if tiles:
            cls.objects.filter( col=x, row=row ).delete()
        
        tile_data = cls( row = row, col = x )
        tile_data.save()

        obj = tile_object.get_contents()
        if (not obj or tile_object.check_empty()):
            tile_data.full_clean()
            tile_data.save()
            return tile_data

        is_barrier, _ = tile_object.check_if_barrier()
        val = tile_object.check_is_treasure()

        if is_barrier:
            tile_data.set_barrier()
        elif val:
            tile_data.set_value_treasure( val )
        # player will change symbol of location and link when placed
        # elif obj.check_is_player(): 

        tile_data.full_clean()
        tile_data.save()
        return tile_data
          
    def __str__(self):
        out = f'({self.row.row},{self.col}) '
        if ( self.player_here ):
            out += f'has player {self.player_here.get_symbol()}'
        else:
            out += f'is {self.value}'
        return out

    def get_symbol(self):
        if (self.player_here):
            return self.player_here.get_symbol()
            
        if self.is_barrier == True:
            return 'X'
        match self.value:
            case 0:
                return '_'
            case _: 
                return '$'
    def set_symbol(self, symbol):
        self.symbol=symbol

    def get_coords(self):
        return self.col, self.row.row

    def get_value(self):
        return self.value

    def get_is_barrier(self):
        return self.is_barrier

    def get_player(self):
        return self.player_here

    @transaction.atomic
    def set_new_player( self, player ):
        if (self.is_barrier or self.player_here or self.value > 0):
            raise InvalidMoveError
            return

        self.player_here = player
        self.save()

    @transaction.atomic
    def set_has_player( self, player ):
        if ( player and self.value > 0 ):
            # would add to player score, but thats handled by the game obj & set
            # collect_treasure( player. )
            self.clear_tile()
        self.player_here = player
        self.save()
    
    def set_barrier(self):
            self.is_barrier = True
            self.save()         

    def set_value_treasure( self, value ):
            self.value = value
            self.save()

    @transaction.atomic    
    def clear_tile(self):
            self.value = 0
            self.is_barrier = False
            self.player_here = None
            self.save()

    # def interpret_value( self, value ):
    #     match new_content:
    #         case 0:
    #             if (self.player_here):
    #                 return self.player_here
    #             else:
    #                 return None
    #         case -1:
    #             return 'Barrier'
    #         case _:
    #             return 'treasure, value=' + self.value

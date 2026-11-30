from django.db import models, transaction
# from . import const
from .cls import Board, Player, Tile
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

    def __str__(self):
        out = ''
        for row in self.boardrow_set.all():
            out += str(row)
            # out += '\n'
        return out.strip()

    def get_size(self):
        return self.size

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
    # game=models.ForeignKey(Game, on_delete=models.CASCADE, related_name="players")
    # row=models.IntegerField()
    # col=models.IntegerField()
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

        locn = TileData.objects.filter( col=y, row__row=x) # builds from successful board obj, should never hit the error
        locn = locn[0]
        locn.set_has_player(player)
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

    def get_name(self):
        return self.name

    def get_symbol(self):
        return self.symbol

    def get_score(self):
        return self.score
    def set_score( self, points ):
        self.score = points
    def increase_score( self, points ):
        self.score += points  
    def clear_score(self):
        self.scsore = 0

    def move(self, x_target, y_target):
        xi, yi = self.get_coords()

        if (  (1 >= (x_target-xi) >= -1) and (1 >= (y_target-yi) >= -1)   ):

                player.move_player # the instance object on board not the table data!
                self.save()

        else:
            raise InvalidMoveError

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

    def get_player(self):
        return self.player_here

    def set_has_player( self, player ):
        if (self.is_barrier or self.player_here):
            raise InvalidMoveError
            return
        if ( self.value > 0 ):
            collect_treasure( player )
            self.clear_tile()
        self.player_here = player
        self.save()
    
    def set_barrier(self):
            self.is_barrier = True
            self.save()         

    def set_value_treasure( self, value ):
            self.value = value
            self.save()
    
    def clear_tile(self):
            self.value = 0
            self.is_barrier = False
            self.player_here = None
            self.save()

    def interpret_value( self, value ):
        match new_content:
            case 0:
                if (self.player_here):
                    return self.player_here
                else:
                    return None
            case -1:
                return 'Barrier'
            case _:
                return 'treasure, value=' + self.value

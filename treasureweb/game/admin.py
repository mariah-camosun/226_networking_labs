from django.contrib import admin

# Register your models here.
from .models import Board, Tile, Treasure, Barrier, Player

admin.site.register(Board)
admin.site.register(Tile)
admin.site.register(Treasure)
admin.site.register(Barrier)
admin.site.register(Player)
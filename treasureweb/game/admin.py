from django.contrib import admin

# Register your models here.
from .models import BoardData, BoardRow, PlayerData, TileData

admin.site.register(BoardData)
admin.site.register(BoardRow)
admin.site.register(PlayerData)
admin.site.register(TileData)
from django.db import models

# Tile Model : row, column, value
class Tile(models.Model):
    row=models.IntegerField()
    col=models.IntegerField()
    value=models.IntegerField()

    def __str__(self):
        return f'({self.row},{self.col}) is {self.value}'


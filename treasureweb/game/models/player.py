from django.db import models

# Player Model : name, row, column, score
class Player(models.Model):
    name=models.CharField(max_length=3)
    # game=models.ForeignKey(Game, on_delete=models.CASCADE, related_name="players")
    row=models.IntegerField()
    col=models.IntegerField()
    score=models.IntegerField()

    def __str__(self):
        return f'{self.name} @ ({self.row},{self.col})'

    @classmethod
    def create_player_at(cls, name, row, col):
        model = cls(name=name, row=row, col=col, score=0)
        model.full_clean()
        return model

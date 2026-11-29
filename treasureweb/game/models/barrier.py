
from django.db import models


class Barrier( models.Model):
    isOrigin = models.BooleanField(default=False)

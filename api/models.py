from django.db import models
from django.utils import timezone

# Create your models here.


class PageView(models.Model):
    timestamp = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Page view at {self.timestamp}"

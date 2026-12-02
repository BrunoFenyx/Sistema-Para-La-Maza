from django.db import models
from django.contrib.auth.models import AbstractUser


class Area(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Área"
        verbose_name_plural = "Áreas"


class NewUser(AbstractUser):
    username = models.CharField(max_length=150, unique=True, verbose_name='username')
    birth_date = models.DateField(null=True, blank=True)
    document = models.CharField(max_length=14, blank=True)
    area = models.ForeignKey(Area, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.username

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"

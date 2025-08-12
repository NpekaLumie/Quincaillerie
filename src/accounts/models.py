from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import AbstractUser
from django.db import models

# Create your models here.
class User(AbstractUser):
    USER_TYPE_CHOICES = (
        ('caissier', 'Caissier'),
        ('magasinier', 'Magasinier'),
    )
    typeUser=models.CharField(max_length=100, choices=USER_TYPE_CHOICES, null=False)
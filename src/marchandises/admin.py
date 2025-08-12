from django.contrib import admin
from marchandises.models import Pers, Categorie, Marchandise, Vente
# Register your models here.
admin.site.register(Pers)
admin.site.register(Categorie)
admin.site.register(Marchandise)
admin.site.register(Vente)

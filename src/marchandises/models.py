from decimal import InvalidOperation

from django.db import models
from accounts.models import  User


class Pers(models.Model):
    nom=models.CharField(max_length=100)
    email=models.EmailField(unique=True)
    telephone=models.CharField(unique=True)
    typePers=models.CharField()

    def __str__(self):
        return f"{self.nom}"

class Categorie(models.Model):
    nom = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.nom}"


class Marchandise(models.Model):
    nom = models.CharField(max_length=100)
    prixUnitaire=models.DecimalField(max_digits=10, decimal_places=2, default=0)
    quantite=models.IntegerField()
    dateEntre=models.DateTimeField(null=False)
    dateSortie=models.DateTimeField(blank=True, null=True)
    fournisseur=models.ForeignKey(Pers,on_delete=models.CASCADE, related_name='marchandise')
    categorie=models.ForeignKey(Categorie,on_delete=models.CASCADE, related_name='marchandise')
    magasinier = models.ForeignKey(User, on_delete=models.CASCADE, related_name='marchandise')

    def __str__(self):
        return f"{self.nom}"

    @property
    def stock_restant(self):
        try:
            total_ventes = sum(vente.quantite for vente in self.vente.all() if vente.quantite)
            quantite = self.quantite or 0
            return quantite - total_ventes
        except (InvalidOperation, TypeError, ValueError):
            return 0

class Vente(models.Model):
    marchandise=models.ForeignKey(Marchandise,on_delete=models.CASCADE, related_name='vente')
    user=models.ForeignKey(User, on_delete=models.CASCADE, related_name='vente', limit_choices_to={'typeUser': 'Caissier'})
    dateVente=models.DateTimeField(null=False)
    montant=models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    quantite=models.IntegerField()

    def __str__(self):
        return f"{self.quantite} x {self.marchandise.nom}"


from django.contrib.auth import get_user_model
from rest_framework import serializers
from rest_framework.serializers import ModelSerializer
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer, AuthUser
from rest_framework_simplejwt.tokens import Token
from .models import Pers, Categorie, Marchandise, Vente
from accounts.models import User




class MarchandiseSerializer(ModelSerializer):
    class Meta:
        model = Marchandise
        fields = ['id', 'nom', 'prixUnitaire', 'quantite', 'dateEntre', 'dateSortie', 'fournisseur', 'categorie', 'magasinier']


class VenteSerializer(ModelSerializer):

    class Meta:
        model = Vente
        fields = ['id', 'marchandise', 'user', 'dateVente', 'montant', 'quantite', ]



class PersSerializer(ModelSerializer):
    marchandise = MarchandiseSerializer(many=True, read_only=True)
    class Meta:
        model = Pers
        fields = ['id', 'nom', 'email', 'telephone', 'typePers', 'marchandise']


class CategorieSerializer(ModelSerializer):
    marchandise = MarchandiseSerializer(many=True, read_only=True)
    class Meta:
        model = Categorie
        fields = ['id', 'nom', 'marchandise']


class UserSerializer(ModelSerializer):
    vente = VenteSerializer(many=True, read_only=True)
    marchandise = MarchandiseSerializer(many=True, read_only=True)
    class Meta:
        model = Categorie
        fields = ['id', 'username', 'firstname', 'lastname', 'email', 'vente', 'marchandise']

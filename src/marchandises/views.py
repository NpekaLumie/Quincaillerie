from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from functools import wraps
import requests

from django.utils import timezone
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponseForbidden, HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from accounts.models import User
from django.views.decorators.http import require_POST
from rest_framework.viewsets import ModelViewSet
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import permission_classes

from .models import Pers, Categorie, Vente
from .forms import InscriptionForm
from .permissions import IsAdminAuthenticated, IsMagasinier, IsCaissier

from django.contrib import messages

from .models import Marchandise
from .serializers import MarchandiseSerializer, UserSerializer, PersSerializer, VenteSerializer, CategorieSerializer

'''def inscription(request):

    if request.method == 'POST':

        form = InscriptionForm(request.POST)
        if form.is_valid():
            nom = request.POST.get('nom')
            typeUser = request.POST.get('typeUser')
            email = request.POST.get('email')
            password = request.POST.get('pass')
            if User.objects.filter(username=nom).exists():
                messages.error(request, "Ce nom d'utilisateur est déjà utilisé.")
                return redirect('inscription')
            if User.objects.filter(email=email).exists():
                messages.error(request, "Cette adresse email existe deja.")
                return redirect('inscription')

            user = User.objects.create_user(username=nom, typeUser=typeUser, email=email, password=password)
            user.save()

            messages.success(request, "Inscription réussie.")
            login(request, user)
            return redirect('connexion')
        else:
            messages.error(request, "Veuillez corriger les erreurs ci-dessous.")
    else:
        form = InscriptionForm()

    return render(request, 'inscription.html', {'form': form})
'''
def admin_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('connexion')

        if not request.user.is_staff:
            return HttpResponse("""
                            <script>
                                alert("Accès réservé à l'administrateur !");
                                window.history.back();  // ou window.location.href = '/'; pour rediriger ailleurs
                            </script>
                        """)
        return view_func(request, *args, **kwargs)
    return _wrapped_view

def magasinier_ou_admin_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('connexion')

        # Autorise le personnel (admin) ou les magasiniers
        if not (request.user.is_staff or request.user.typeUser == 'Magasinier'):
             return HttpResponse("""
                                    <script>
                                        alert("Accès réservé à l'administrateur et au magasinier");
                                        window.history.back();  // ou window.location.href = '/'; pour rediriger ailleurs
                                    </script>
                                """)
        return view_func(request, *args, **kwargs)
    return _wrapped_view

def caissier_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            from django.shortcuts import redirect
            return redirect('connexion')
        if request.user.typeUser != 'Caissier':
            from django.http import HttpResponseForbidden
            return HttpResponseForbidden("Accès refusé.")
        return view_func(request, *args, **kwargs)
    return _wrapped_view


@admin_required
def inscription(request):
    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        recaptcha_response = request.POST.get('g-recaptcha-response')
        data = {
            'secret': '6Ld4LmkrAAAAAJ3Y5Uaxg32DVriMb9alULwuU10O',
            'response': recaptcha_response
        }
        r = requests.post('https://www.google.com/recaptcha/api/siteverify', data=data)
        result = r.json()

        if not result.get('success'):
            # reCAPTCHA échoué => ne pas recréer un formulaire vide mais garder les données saisies
            return render(request, 'inscription.html', {
                'erreur': "La vérification reCAPTCHA a échoué. Veuillez réessayer.",
                'form': form
            })

        if form.is_valid():
            nom = form.cleaned_data['nom']
            typeUser = form.cleaned_data['typeUser']
            email = form.cleaned_data['email']
            password = form.cleaned_data['pass_field']

            if User.objects.filter(username=nom).exists():
                messages.error(request, "Ce nom d'utilisateur est déjà utilisé.")
                return redirect('inscription')

            user = User.objects.create_user(username=nom, email=email, password=password)
            user.typeUser = typeUser  # si champ personnalisé
            user.save()

            login(request, user)
            return redirect('connexion')

    else:
        form = InscriptionForm()

    return render(request, 'inscription.html', {'form': form})

def connexion(request):

    if request.method == 'POST':
        nom=request.POST.get('nom')
        password = request.POST.get('pass')

        user = authenticate(request, username=nom, password=password)
        if user is not None:
            login(request, user)  # démarre la session
            return redirect('dashboard')  # ou autre page après connexion
        else:
            messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")
            return render(request, 'connexion.html', {'erreur': 'Email ou mot de passe incorrect.'})


    return render(request, 'connexion.html')

def Deconnexion (request):
    logout(request)
    return redirect('connexion')

@login_required(login_url='connexion')
def dashboard(request):
    utilisateur = request.user
    context = {
        'utilisateur': utilisateur
    }
    if utilisateur.is_staff:
        # Accès total
        context.update({
            'categories': Categorie.objects.all(),
            'utilisateurs': User.objects.all(),
            'perss': Pers.objects.all(),
            'marchandises': Marchandise.objects.all(),
            'ventes': Vente.objects.all()

        })
    elif utilisateur.typeUser == 'Magasinier':
        context.update({
            'categories': Categorie.objects.all(),
            'marchandises': Marchandise.objects.all(),
            'perss': Pers.objects.all(),
            'ventes': Vente.objects.all()
        })
    elif utilisateur.typeUser == 'Caissier':
        context.update({
            'ventes': Vente.objects.all(),
            'perss': Pers.objects.filter(typePers="Client"),
            'marchandises': Marchandise.objects.all(),
        })

    return render(request, 'dashboard.html', context)

@login_required(login_url='connexion')
def typePersonne(request):
    utilisateur = request.user
    if request.method == 'POST':
        recaptcha_response = request.POST.get('g-recaptcha-response')
        data = {
            'secret': '6Ld4LmkrAAAAAJ3Y5Uaxg32DVriMb9alULwuU10O',  # Ta clé secrète reCAPTCHA
            'response': recaptcha_response
        }
        r = requests.post('https://www.google.com/recaptcha/api/siteverify', data=data)
        result = r.json()

        if not result.get('success'):
            # reCAPTCHA échoué
            return render(request, 'pers.html',{
                'erreur': "La vérification reCAPTCHA a échoué. Veuillez réessayer.",'utilisateur':utilisateur})
        nom = request.POST.get('nom')
        email = request.POST.get('email')
        telephone = request.POST.get('telephone')
        typePers = request.POST.get('type')

        # Contrôle d'accès basé sur le type
        if typePers == 'Fournisseur':
            if not request.user.is_authenticated:
                return redirect('connexion')
            if not (request.user.is_staff or request.user.typeUser == 'Magasinier'):
                 return HttpResponse("""
                                            <script>
                                                alert("Seuls les magasiniers ou les admins peuvent ajouter des fournisseurs!");
                                                window.history.back();  // ou window.location.href = '/'; pour rediriger ailleurs
                                            </script>
                                        """)
        # Création autorisée
        pers = Pers.objects.create(nom=nom, email=email, telephone=telephone, typePers=typePers)
        pers.save()


    return render(request, 'pers.html')


@magasinier_ou_admin_required
def modifier_pers(request, pers_id):
    if not request.user.is_authenticated:
        return redirect('connexion')

    personne = get_object_or_404(Pers, id=pers_id)
    if request.method == "POST":
        personne.username = request.POST.get('nom')
        personne.email = request.POST.get('email')
        personne.telephone = request.POST.get('telephone')
        personne.typePers = request.POST.get('type')
        personne.save()
        return redirect('dashboard')

    return render(request, 'dashboard.html', {'personne': personne})

@admin_required
def supprimer_pers(request, pers_id):
    if not request.user.is_authenticated:
        return redirect('connexion')

    personne = get_object_or_404(Pers, id=pers_id)

    if request.method == "POST":
        personne.delete()
        return redirect('dashboard')

    return render(request, 'dashboard.html', {'personne': personne})

@admin_required
def categorie(request):

    if request.method == 'POST':
        recaptcha_response = request.POST.get('g-recaptcha-response')
        data = {
            'secret': '6Ld4LmkrAAAAAJ3Y5Uaxg32DVriMb9alULwuU10O',  # Ta clé secrète reCAPTCHA
            'response': recaptcha_response
        }
        r = requests.post('https://www.google.com/recaptcha/api/siteverify', data=data)
        result = r.json()

        if not result.get('success'):
            # reCAPTCHA échoué
            return render(request, 'categorie.html',{
                'erreur': "La vérification reCAPTCHA a échoué. Veuillez réessayer.",})
        nom = request.POST.get('nom')

        categorie = Categorie.objects.create(nom=nom)
        categorie.save()

    return render(request, 'categorie.html')

@admin_required
def modifier_categorie(request, categorie_id):
    if not request.user.is_authenticated:
        return redirect('connexion')

    categorie = get_object_or_404(Categorie, id=categorie_id)
    if request.method == "POST":
        categorie.nom = request.POST.get('nom')
        categorie.save()
        return redirect('dashboard')


    return render(request, 'categorie.html', {'categorie': categorie})

@admin_required
def modifier_profile(request, utilisateur_id):
    if not request.user.is_authenticated:
        return redirect('connexion')

    Utilisateur = get_object_or_404(User, id=utilisateur_id)
    if request.method == "POST":
        Utilisateur.username = request.POST.get('nom')
        Utilisateur.email = request.POST.get('email')
        Utilisateur.typeUser = request.POST.get('TypeUser')
        Utilisateur.save()
        return redirect('dashboard')

    return render(request, 'dashboard.html', {'user': Utilisateur})

@admin_required
def supprimer_categorie(request, categorie_id):
    if not request.user.is_authenticated:
        return redirect('connexion')

    categorie = get_object_or_404(Categorie, id=categorie_id)

    if request.method == "POST":
        categorie.delete()
        return redirect('dashboard')

    return render(request, 'dashboard.html', {'categorie': categorie})


@admin_required
def supprimer_utilisateur(request, utilisateur_id):
    if not request.user.is_authenticated:
        return redirect('connexion')

    utilisateur = get_object_or_404(User, id=utilisateur_id)

    if request.method == "POST":
        utilisateur.delete()
        return redirect('dashboard')

    return render(request, 'dashboard.html', {'utilisateur': utilisateur})

@magasinier_ou_admin_required
def marchandise(request):

    #fournisseur = Pers.objects.all()
    categories = Categorie.objects.all()
    #magasinier = User.objects.all()
    magasiniers = User.objects.filter(typeUser="Magasinier")
    fournisseurs = Pers.objects.filter(typePers="Fournisseur")

    if request.method == 'POST':
        recaptcha_response = request.POST.get('g-recaptcha-response')
        data = {
            'secret': '6Ld4LmkrAAAAAJ3Y5Uaxg32DVriMb9alULwuU10O',  # Ta clé secrète reCAPTCHA
            'response': recaptcha_response
        }
        r = requests.post('https://www.google.com/recaptcha/api/siteverify', data=data)
        result = r.json()

        if not result.get('success'):
            # reCAPTCHA échoué
            return render(request, 'AjoutMarchandise.html', {
                'erreur': "La vérification reCAPTCHA a échoué. Veuillez réessayer.",
                'fournisseurs': fournisseurs,
                'categories': categories,
                'magasiniers': magasiniers,
            })
        nom = request.POST.get('nom')
        fournisseur_id = request.POST.get('fournisseur')
        categorie_id = request.POST.get('categorie')
        magasinier_id = request.POST.get('magasinier')
        dateEntre = request.POST.get('entree')
        dateSortie = request.POST.get('sortie')
        quantite = request.POST.get('qte')
        prixUnitaire = request.POST.get('prix')
        try:
            fournisseur_instance = Pers.objects.get(id=int(fournisseur_id))
            categorie_instance = Categorie.objects.get(id=int(categorie_id))
            magasinier_instance = User.objects.get(id=int(magasinier_id))
        except (Pers.DoesNotExist, Categorie.DoesNotExist, User.DoesNotExist, ValueError, TypeError):
            return render(request, 'AjoutMarchandise.html', {
                'fournisseurs': fournisseurs,
                'categories': categories,
                'magasiniers': magasiniers,
                'erreur': "Erreur : sélection invalide."
            })
        marchandise = Marchandise.objects.create(
            nom=nom, fournisseur=fournisseur_instance,
            categorie=categorie_instance,
            magasinier=magasinier_instance,
            dateEntre=dateEntre,
            dateSortie=dateSortie,
            quantite=quantite,
            prixUnitaire=prixUnitaire)
        marchandise.save()
    return render(request, 'AjoutMarchandise.html', {
        'fournisseurs': fournisseurs,
        'categories': categories,
        'magasiniers': magasiniers
    })

@admin_required
def delete_marchandise(request, marchandise_id):
    if not request.user.is_authenticated:
        return redirect('connexion')

    marchandise = get_object_or_404(Marchandise, id=marchandise_id)

    if request.method == "POST":
        marchandise.delete()
        return redirect('dashboard')

    return render(request, 'dashboard.html', {'marchandise': marchandise})

@admin_required
def modifier_marchandise(request, marchandise_id):
    if not request.user.is_authenticated:
        return redirect('connexion')

    marchandise = get_object_or_404(Marchandise, id=marchandise_id)
    if request.method == "POST":
        marchandise.nom = request.POST.get('nom')
        marchandise.quantite = request.POST.get('qte')
        marchandise.prixUnitaire = request.POST.get('prix')
        marchandise.dateEntre = request.POST.get('entree')
        marchandise.dateSortie = request.POST.get('sortie')
        categorie_id = request.POST.get('categorie')
        magasinier_id = request.POST.get('magasinier')
        fournisseur_id= request.POST.get('fournisseur')
        marchandise.categorie = get_object_or_404(Categorie, id=categorie_id)
        marchandise.magasinier = get_object_or_404(User, id=magasinier_id)
        marchandise.fournisseur = get_object_or_404(Pers, id=fournisseur_id)
        marchandise.save()
        return redirect('dashboard')

    return render(request, 'dashboard.html', {'marchandise': marchandise})

@login_required
def ajouter_vente(request):
    marchandises = Marchandise.objects.all()
    utilisateur = request.user

    if request.method == 'POST':
        recaptcha_response = request.POST.get('g-recaptcha-response')
        data = {
            'secret': '6Ld4LmkrAAAAAJ3Y5Uaxg32DVriMb9alULwuU10O',  # Ta clé secrète reCAPTCHA
            'response': recaptcha_response
        }
        r = requests.post('https://www.google.com/recaptcha/api/siteverify', data=data)
        result = r.json()

        if not result.get('success'):
            # reCAPTCHA échoué
            return render(request, 'AjouterVente.html', {
                'erreur': "La vérification reCAPTCHA a échoué. Veuillez réessayer.",
                'marchandises': Marchandise.objects.all(),
                'utilisateur': request.user,
            })
        try:
            marchandise_id = int(request.POST.get('marchandise'))
            quantite = int(request.POST.get('quantite'))
            date_vente = request.POST.get('dateVente')

            # Récupération de l'objet marchandise
            marchandise = Marchandise.objects.get(id=marchandise_id)

            # Vérification du stock
            if quantite > marchandise.stock_restant:
                return render(request, 'AjouterVente.html', {
                    'erreur': "Stock insuffisant pour cette marchandise.",
                    'marchandises': marchandises,
                    'utilisateur': utilisateur
                })

            # Calcul du montant automatiquement
            try:
                prix_unitaire = Decimal(str(marchandise.prixUnitaire))
                montant = (prix_unitaire * Decimal(str(quantite))).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            except (InvalidOperation, ValueError) as e:
                return render(request, 'AjouterVente.html', {
                    'erreur': "Erreur dans le calcul du montant. Prix ou quantité invalide.",
                    'marchandises': marchandises,
                    'utilisateur': utilisateur
                })

            # Création de la vente
            Vente.objects.create(
                marchandise=marchandise,
                user=utilisateur,  # Celui connecté ajoute la vente
                dateVente=date_vente,
                montant=montant,
                quantite=quantite
            )

            return redirect('dashboard')

        except Exception as e:
            return render(request, 'AjouterVente.html', {
                'erreur': f"Erreur lors de l'ajout de la vente : {e}",
                'marchandises': marchandises,
                'utilisateur': utilisateur
            })

    return render(request, 'AjouterVente.html', {
        'marchandises': marchandises,
        'utilisateur': utilisateur
    })
@login_required(login_url='connexion')
def modifier_vente(request, vente_id):
    vente = get_object_or_404(Vente, id=vente_id)
    caissiers = User.objects.filter(typeUser="Caissier")
    marchandises = Marchandise.objects.all()

    if request.method == 'POST':
        marchandise_id = request.POST.get('marchandise')
        user_id = request.POST.get('user')
        quantite = request.POST.get('quantite')
        montant = request.POST.get('montant')
        date_vente = request.POST.get('dateVente')

        try:
            marchandise = Marchandise.objects.get(id=marchandise_id)
            user = User.objects.get(id=user_id)
            nouvelle_quantite = int(quantite)
            nouveau_montant = float(montant)

            # Vérification du stock restant réel
            quantite_disponible = marchandise.stock_restant   # Ajoute l'ancienne quantité à la réserve
            if nouvelle_quantite > quantite_disponible:
                return render(request, 'ModifierVente.html', {
                    'vente': vente,
                    'marchandises': marchandises,
                    'caissiers': caissiers,
                    'erreur': f"Stock insuffisant. Disponible : {quantite_disponible}"
                })

            # Mise à jour des données de la vente
            vente.marchandise = marchandise
            vente.user = user
            vente.quantite = nouvelle_quantite
            vente.montant = nouveau_montant
            vente.dateVente = date_vente or timezone.now()
            vente.save()

            return redirect('dashboard')

        except (Marchandise.DoesNotExist, User.DoesNotExist, ValueError):
            return render(request, 'ModifierVente.html', {
                'vente': vente,
                'marchandises': marchandises,
                'caissiers': caissiers,
                'erreur': "Erreur : données invalides."
            })

    return render(request, 'ModifierVente.html', {
        'vente': vente,
        'marchandises': marchandises,
        'caissiers': caissiers
    })
@login_required(login_url='connexion')
@require_POST
def supprimer_vente(request, vente_id):
    vente = get_object_or_404(Vente, id=vente_id)
    vente.delete()
    return redirect('dashboard')  # Ou vers une autre page si tu préfères

class MarchandiseViewSet(ModelViewSet):
    serializer_class = MarchandiseSerializer
    permission_classes = [IsAdminAuthenticated | IsMagasinier]

    def get_queryset(self):
        return Marchandise.objects.all()

class VenteViewSet(ModelViewSet):
    serializer_class = VenteSerializer
    permission_classes = [IsAdminAuthenticated | IsCaissier]

    def get_queryset(self):
        return Vente.objects.all()


class PersViewSet(ModelViewSet):
    serializer_class = PersSerializer
    permission_classes = [IsAdminAuthenticated | IsMagasinier]

    def get_queryset(self):
        return Pers.objects.all()


class CategorieViewSet(ModelViewSet):
    serializer_class = CategorieSerializer
    permission_classes = [IsAdminAuthenticated]

    def get_queryset(self):
        return Categorie.objects.all()


class UserViewSet(ModelViewSet):
    serializer_class = UserSerializer
    permission_classes = [IsAdminAuthenticated]

    def get_queryset(self):
        return User.objects.all()
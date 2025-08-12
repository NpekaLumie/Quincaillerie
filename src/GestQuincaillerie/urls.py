from rest_framework import routers
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.contrib import admin
from django.urls import path, include
from marchandises.views import modifier_vente,supprimer_vente,ajouter_vente, modifier_marchandise, delete_marchandise, modifier_pers, supprimer_pers,inscription, connexion,Deconnexion, dashboard, typePersonne, categorie, marchandise,supprimer_categorie,modifier_categorie, modifier_profile, supprimer_utilisateur, MarchandiseViewSet, CategorieViewSet, PersViewSet, VenteViewSet, UserViewSet


router = routers.SimpleRouter()
router.register('marchandise', MarchandiseViewSet, basename='marchandise')
router.register('categorie', CategorieViewSet, basename='categorie')
router.register('pers', PersViewSet, basename='pers')
router.register('vente', VenteViewSet, basename='vente')
router.register('user', UserViewSet, basename='user')


urlpatterns = [
    path('inscription/', inscription, name='inscription'),
    path('connexion/', connexion, name='connexion'),
    path('typePersonne/', typePersonne, name='typePersonne'),
    path('categorie/', categorie, name='categorie'),
    path('marchandise/', marchandise, name='add_marchandise'),
    path('dashboard/', dashboard, name='dashboard'),
    path('admin/', admin.site.urls),

    path('deconnexion/', Deconnexion, name='deconnexion'),
    path('deleteUtilisateur/<int:utilisateur_id>/', supprimer_utilisateur, name='deleteUtilisateur'),
    path('modifierProfil/<int:utilisateur_id>/', modifier_profile, name='modifierProfil'),

    path('deleteCategorie/<int:categorie_id>/', supprimer_categorie, name='deleteCategorie'),
    path('updateCategorie/<int:categorie_id>/', modifier_categorie, name='updateCategorie'),

    path('deletePers/<int:pers_id>/', supprimer_pers, name='delete_pers'),
    path('updatePers/<int:pers_id>/', modifier_pers, name='modifier_pers'),

    path('ajouterVente/', ajouter_vente, name='ajouter_vente'),
    path('deleteVente/<int:vente_id>/', supprimer_vente, name='supprimer_vente'),
    path('updateVente/<int:vente_id>/', modifier_vente, name='modifier_vente'),

    path('deleteMarchandise/<int:marchandise_id>/', delete_marchandise, name='deleteMarchandise'),
    path('updateMarchandise/<int:marchandise_id>/', modifier_marchandise, name='modifierMarchandise'),

    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/', include(router.urls)),
    path('api-auth/', include('rest_framework.urls')),

]

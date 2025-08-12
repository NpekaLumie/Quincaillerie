from rest_framework.permissions import BasePermission

class IsAdminAuthenticated(BasePermission):

    def has_permission(self, request, view):
        #Ne donnons l'acces qu'aux administrateurs connectes
        return bool(request.user and request.user.is_authenticated and request.user.is_superuser)

class IsMagasinier(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.typeUser == 'Magasinier'

class IsCaissier(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.typeUser == 'Caissier'

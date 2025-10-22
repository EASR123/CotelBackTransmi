from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.rol == "superadmin"

class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.rol in ["admin", "superadmin"]

class IsCliente(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.rol == "cliente"
    
class IsSelfOrAdmin(BasePermission):
    """
    Permite que un usuario edite solo su propio perfil,
    salvo que sea administrador o superadministrador.
    """
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return obj == request.user or request.user.is_staff or request.user.is_superuser
        return obj == request.user or request.user.is_staff or request.user.is_superuser

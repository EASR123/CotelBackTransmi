from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q

from .models import ClienteNuevo
from .serializers_admin import AdminUserSerializer
from .permissions import IsAdmin, IsSuperAdmin  # ya los tienes

class UserAdminViewSet(viewsets.ModelViewSet):
    queryset = ClienteNuevo.objects.all().order_by("-creado_en")
    serializer_class = AdminUserSerializer
    permission_classes = [IsAdmin]  # listar/editar: admin y superadmin
    lookup_field = "COD_CLIENTE"

    def get_queryset(self):
        qs = super().get_queryset()
        q = self.request.query_params.get("q")
        if q:
            qs = qs.filter(
                Q(COD_CLIENTE__icontains=q) |
                Q(EMAIL__icontains=q) |
                Q(NOMBRE_PILA__icontains=q) |
                Q(APE_PATERNO__icontains=q) |
                Q(APE_MATERNO__icontains=q) |
                Q(NOMBRES__icontains=q)
            )
        return qs

    def create(self, request, *args, **kwargs):
        # Solo SUPERADMIN crea cuentas
        if not IsSuperAdmin().has_permission(request, self):
            return Response({"detail": "Solo superadmin puede crear usuarios."}, status=403)
        return super().create(request, *args, **kwargs)

    @action(detail=True, methods=["post"])
    def toggle_active(self, request, COD_CLIENTE=None):
        user = self.get_object()
        user.is_active = not user.is_active
        user.save(update_fields=["is_active"])
        return Response({"COD_CLIENTE": user.COD_CLIENTE, "is_active": user.is_active})

    @action(detail=True, methods=["post"])
    def reset_password(self, request, COD_CLIENTE=None):
        user = self.get_object()
        new_password = request.data.get("new_password")
        if not new_password:
            return Response({"detail": "Debe enviar new_password"}, status=400)
        user.set_password(new_password)
        user.save(update_fields=["password"])
        return Response({"detail": "Contraseña reiniciada"})

    @action(detail=True, methods=["post"], permission_classes=[IsSuperAdmin])
    def set_role(self, request, COD_CLIENTE=None):
        user = self.get_object()
        role = request.data.get("rol")
        if role not in ["cliente", "admin", "superadmin"]:
            return Response({"detail": "Rol inválido"}, status=400)
        user.rol = role
        user.is_staff = role in ["admin", "superadmin"]
        user.is_superuser = role == "superadmin"
        user.save(update_fields=["rol", "is_staff", "is_superuser"])
        return Response({"detail": "Rol actualizado", "rol": user.rol})

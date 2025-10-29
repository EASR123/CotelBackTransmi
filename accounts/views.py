from rest_framework import generics, status, permissions, viewsets, serializers
from rest_framework.response import Response
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser

from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from django.contrib.auth import authenticate

from .permissions import IsAdmin, IsSuperAdmin

from .models import ClienteNuevo
from .serializers import (
    RegisterSerializer,
    UserSerializer,
    UpdateMeSerializer,
    ChangePasswordSerializer,
    AdminUserSerializer
)
from .permissions import IsSelfOrAdmin


# ============================================================
#  LOGIN PERSONALIZADO (permite COD_CLIENTE o EMAIL)
# ============================================================

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Permite iniciar sesión con COD_CLIENTE o EMAIL.
    Si el campo sincronizado == 0, el usuario debe actualizar sus credenciales.
    """
    username_field = "COD_CLIENTE"

    def validate(self, attrs):
        usuario = attrs.get("COD_CLIENTE") or attrs.get("usuario")
        password = attrs.get("password")

        if not usuario or not password:
            raise serializers.ValidationError("Debe proporcionar usuario (COD_CLIENTE o EMAIL) y contraseña.")

        user = None

        # 1️ Intentar autenticar por COD_CLIENTE
        user = authenticate(
            request=self.context.get("request"),
            username=usuario,
            password=password
        )

        # 2️ Si no se encontró, intentar autenticación por EMAIL
        if not user:
            try:
                cliente = ClienteNuevo.objects.get(EMAIL__iexact=usuario)
                user = authenticate(
                    request=self.context.get("request"),
                    username=cliente.COD_CLIENTE,
                    password=password
                )
            except ClienteNuevo.DoesNotExist:
                pass

        # 3️ Validaciones
        if not user:
            raise serializers.ValidationError("Credenciales inválidas o usuario no encontrado.")
        if not user.is_active:
            raise serializers.ValidationError("Cuenta desactivada.")

        # 4️ Revisar sincronizado
        if hasattr(user, "sincronizado") and user.sincronizado == 0:
            # 🚫 No se genera token todavía
            return {
                "user": {
                    "COD_CLIENTE": user.COD_CLIENTE,
                    "NOMBRE_PILA": user.NOMBRE_PILA,
                    "EMAIL": user.EMAIL,
                    "rol": user.rol,
                    "require_update": True,
                    "sincronizado": user.sincronizado,
                },
                "detail": "Debe actualizar sus credenciales antes de continuar.",
            }

        # 5️ Si ya está sincronizado, generar tokens JWT
        data = super().validate({
            "COD_CLIENTE": user.COD_CLIENTE,
            "password": password
        })

        # 6️ Agregar información del usuario
        data["user"] = {
            "COD_CLIENTE": user.COD_CLIENTE,
            "NOMBRE_PILA": user.NOMBRE_PILA,
            "EMAIL": user.EMAIL,
            "rol": user.rol,
            "is_staff": user.is_staff,
            "is_superuser": user.is_superuser,
            "sincronizado": user.sincronizado,
            "require_update": False,
        }

        return data



class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


# ============================================================
#  REGISTRO DE USUARIO
# ============================================================

class RegisterView(generics.CreateAPIView):
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer


# ============================================================
#  PERFIL DEL USUARIO LOGUEADO (/auth/me/)
# ============================================================

class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user

    def patch(self, request, *args, **kwargs):
        serializer = UpdateMeSerializer(instance=request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserSerializer(request.user).data)


# ===========================================================
# CAMBIO DE CONTRASEÑA
# ===========================================================

class ChangePasswordView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ChangePasswordSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"detail": "Contraseña actualizada correctamente."}, status=status.HTTP_200_OK)


# ============================================================
#  PRIMERA ACTUALIZACIÓN DE CREDENCIALES (correo + contraseña)
# ============================================================

class FirstUpdateView(generics.UpdateAPIView):
    permission_classes = [AllowAny]  # 👈 permitir acceso sin token

    def put(self, request, *args, **kwargs):
        usuario = request.data.get("usuario")
        password = request.data.get("password")
        new_email = request.data.get("new_email")
        new_password = request.data.get("new_password")

        if not (usuario and password and new_email and new_password):
            return Response(
                {"error": "Debe proporcionar usuario, contraseña actual, nuevo correo y nueva contraseña."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Buscar usuario por COD_CLIENTE o EMAIL
        try:
            user = ClienteNuevo.objects.get(COD_CLIENTE=usuario)
        except ClienteNuevo.DoesNotExist:
            try:
                user = ClienteNuevo.objects.get(EMAIL__iexact=usuario)
            except ClienteNuevo.DoesNotExist:
                return Response({"error": "Usuario no encontrado."}, status=status.HTTP_404_NOT_FOUND)

        # Verificar contraseña actual
        if not user.check_password(password):
            return Response({"error": "Contraseña actual incorrecta."}, status=status.HTTP_400_BAD_REQUEST)

        # Actualizar datos
        user.EMAIL = new_email
        user.set_password(new_password)
        user.sincronizado = 1
        user.save(update_fields=["EMAIL", "password", "sincronizado"])

        return Response({
            "detail": "✅ Credenciales actualizadas correctamente.",
            "new_email": new_email,
            "sincronizado": user.sincronizado
        })



# ============================================================
#  CREAR SUPERADMIN
# ============================================================

@api_view(["POST"])
@permission_classes([AllowAny])
def create_superadmin(request):
    data = request.data
    try:
        COD_CLIENTE = data["COD_CLIENTE"]
        password = data["password"]
        NOMBRE_PILA = data.get("NOMBRE_PILA", "Super Admin")
        DIRECCION = data.get("DIRECCION", "Oficina Central")
        COD_DOCUMENTO = data.get("COD_DOCUMENTO", "CI")
        EMAIL = data.get("EMAIL", "superadmin@test.com")

        user = ClienteNuevo.objects.create_user(
            COD_CLIENTE=COD_CLIENTE,
            NOMBRE_PILA=NOMBRE_PILA,
            DIRECCION=DIRECCION,
            COD_DOCUMENTO=COD_DOCUMENTO,
            EMAIL=EMAIL,
            rol="superadmin"
        )
        user.set_password(password)
        user.is_staff = True
        user.is_superuser = True
        user.save()

        return Response({
            "detail": " Superadmin creado correctamente.",
            "COD_CLIENTE": user.COD_CLIENTE,
            "rol": user.rol
        }, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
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

from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import ClienteNuevo
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

ClienteNuevo = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClienteNuevo
        fields = [
            "COD_CLIENTE","NOMBRE_PILA","APE_PATERNO","APE_MATERNO","NOMBRES",
            "DIRECCION","COD_DOCUMENTO","NRO_DOCUMENTO","TELEFONO_REF","SEXO",
            "EMAIL","sincronizado","activo","migrado","creado_en","actualizado_en",
            "is_staff","is_superuser"
        ]
        read_only_fields = ["sincronizado","migrado","creado_en","actualizado_en","is_staff","is_superuser"]

class RegisterSerializer(serializers.ModelSerializer):
    """
    Registro de nuevos usuarios (clientes).
    Incluye confirmación de contraseña y validaciones.
    """
    password = serializers.CharField(write_only=True, min_length=6)
    confirmar_password = serializers.CharField(write_only=True)

    class Meta:
        model = ClienteNuevo
        fields = [
            "COD_CLIENTE",
            "APE_PATERNO",
            "APE_MATERNO",
            "NOMBRES",
            "NOMBRE_PILA",
            "DIRECCION",
            "COD_DOCUMENTO",
            "NRO_DOCUMENTO",
            "TELEFONO_REF",
            "SEXO",
            "EMAIL",
            "password",
            "confirmar_password",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs["confirmar_password"]:
            raise serializers.ValidationError("Las contraseñas no coinciden.")
        if not attrs.get("COD_CLIENTE"):
            raise serializers.ValidationError("Debe ingresar un código de cliente.")
        if not attrs.get("NOMBRE_PILA"):
            raise serializers.ValidationError("Debe ingresar el nombre del cliente.")
        return attrs

    def create(self, validated_data):
        validated_data.pop("confirmar_password")
        password = validated_data.pop("password")

        user = ClienteNuevo.objects.create_user(**validated_data)
        user.set_password(password)
        user.rol = "cliente"
        user.save()
        return user

class UpdateMeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClienteNuevo
        fields = [
            "APE_PATERNO", "APE_MATERNO", "NOMBRES",
            "DIRECCION", "COD_DOCUMENTO", "NRO_DOCUMENTO",
            "TELEFONO_REF", "SEXO", "EMAIL"
        ]

    def validate(self, attrs):
        """
        Validar que los campos esenciales no estén vacíos.
        """
        campos_requeridos = ["APE_PATERNO", "APE_MATERNO", "NOMBRES", "DIRECCION", "COD_DOCUMENTO"]
        faltantes = [c for c in campos_requeridos if not attrs.get(c)]
        if faltantes:
            raise serializers.ValidationError({
                "detalle": f"Faltan campos obligatorios: {', '.join(faltantes)}"
            })
        return attrs

    def update(self, instance, validated_data):
        """
        Actualizar y regenerar automáticamente el NOMBRE_PILA.
        """
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        # Generar automáticamente el nombre completo
        instance.NOMBRE_PILA = f"{instance.APE_PATERNO or ''} {instance.APE_MATERNO or ''} {instance.NOMBRES or ''}".strip()

        instance.save()
        return instance


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True, trim_whitespace=False)
    new_password = serializers.CharField(write_only=True, trim_whitespace=False)
    confirm_new_password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        user = self.context["request"].user

        if not user.check_password(attrs["current_password"]):
            raise serializers.ValidationError({"current_password": "La contraseña actual no es correcta."})

        if attrs["new_password"] != attrs["confirm_new_password"]:
            raise serializers.ValidationError({"confirm_new_password": "La confirmación no coincide."})

        if attrs["new_password"] == attrs["current_password"]:
            raise serializers.ValidationError({"new_password": "La nueva contraseña no puede ser igual a la actual."})

        # ⬇️ Captura y reubica los errores de validadores en 'new_password'
        try:
            validate_password(attrs["new_password"], user=user)
        except serializers.ValidationError as e:
            # e.messages es una lista de strings
            raise serializers.ValidationError({"new_password": e.messages})

        return attrs

    def save(self, **kwargs):
        user = self.context["request"].user
        user.set_password(self.validated_data["new_password"])
        user.save(update_fields=["password"])
        return user

class LoginSerializer(serializers.Serializer):
    usuario = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        usuario = attrs.get("usuario")
        password = attrs.get("password")

        # Intentar autenticar por COD_CLIENTE (usuario normal)
        user = authenticate(
            request=self.context.get("request"),
            username=usuario,
            password=password
        )

        # Si no existe, intentar buscar por EMAIL
        if not user:
            try:
                cliente = ClienteNuevo.objects.get(EMAIL__iexact=usuario)
                # Autenticar usando el COD_CLIENTE asociado al correo
                user = authenticate(
                    request=self.context.get("request"),
                    username=cliente.COD_CLIENTE,
                    password=password
                )
            except ClienteNuevo.DoesNotExist:
                pass  # No existe tampoco por correo

        if not user:
            raise serializers.ValidationError("Credenciales inválidas.")
        if not user.is_active:
            raise serializers.ValidationError("Cuenta desactivada.")

        attrs["user"] = user
        return attrs

#Gestionar usuarios desde el admin
class AdminUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = ClienteNuevo
        fields = [
            "COD_CLIENTE","NOMBRE_PILA","APE_PATERNO","APE_MATERNO","NOMBRES",
            "DIRECCION","COD_DOCUMENTO","NRO_DOCUMENTO","TELEFONO_REF","SEXO",
            "EMAIL","rol","is_active","is_staff","is_superuser",
            "sincronizado","migrado","creado_en","actualizado_en",
            "password",
        ]
        read_only_fields = ["creado_en","actualizado_en","is_staff","is_superuser"]

    def create(self, validated_data):
        password = validated_data.pop("password", None)
        user = ClienteNuevo.objects.create_user(**validated_data)
        if password:
            user.set_password(password)
        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for k, v in validated_data.items():
            setattr(instance, k, v)
        if password:
            instance.set_password(password)
        instance.save()
        return instance
    

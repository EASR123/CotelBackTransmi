from rest_framework import serializers
from .models import ClienteNuevo  # <-- tu modelo de usuarios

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

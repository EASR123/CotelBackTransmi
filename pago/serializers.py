from rest_framework import serializers
from .models import Pago

class PagoSerializer(serializers.ModelSerializer):
    cliente_nombre = serializers.CharField(source="cliente.NOMBRES", read_only=True)

    class Meta:
        model = Pago
        fields = ["id", "cliente", "cliente_nombre", "fecha_pago", "monto", "metodo", "descripcion", "estado"]

from rest_framework import generics, permissions
from .models import Pago
from .serializers import PagoSerializer

class PagoListCreateView(generics.ListCreateAPIView):
    serializer_class = PagoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Devuelve solo los pagos del usuario autenticado
        return Pago.objects.filter(cliente=self.request.user)

    def perform_create(self, serializer):
        serializer.save(cliente=self.request.user)

from django.db import models
from django.conf import settings

class Pago(models.Model):
    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE,
        related_name="pagos"
    )
    fecha_pago = models.DateField(auto_now_add=True)
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    metodo = models.CharField(max_length=50, choices=[
        ('transferencia', 'Transferencia Bancaria'),
        ('tarjeta', 'Tarjeta de Crédito/Débito'),
        ('efectivo', 'Efectivo'),
    ])
    descripcion = models.TextField(blank=True, null=True)
    estado = models.CharField(max_length=20, default="completado")

    def __str__(self):
        return f"Pago {self.id} - {self.cliente.EMAIL} - {self.monto}"

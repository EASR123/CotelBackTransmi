from django.db import models

class LogMigracionUsuarios(models.Model):
    fecha = models.DateTimeField(auto_now_add=True)
    total_clientes = models.IntegerField()
    migrados = models.IntegerField()
    omitidos = models.IntegerField()
    errores = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "log_migracion_usuarios"

    def __str__(self):
        return f"Migración {self.fecha.strftime('%Y-%m-%d %H:%M:%S')} ({self.migrados} migrados)"

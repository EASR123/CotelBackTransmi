from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.utils import timezone
from .managers import ClienteNuevoManager

class ClienteNuevo(AbstractBaseUser, PermissionsMixin):
    ROLES = [
        ("superadmin", "Super Administrador"),
        ("admin", "Administrador"),
        ("cliente", "Cliente"),
    ]
    # Clave primaria y username
    COD_CLIENTE   = models.CharField(max_length=13, unique=True, primary_key=True)
    # Datos personales
    APE_PATERNO   = models.CharField(max_length=20, null=True, blank=True)
    APE_MATERNO   = models.CharField(max_length=20, null=True, blank=True)
    NOMBRES       = models.CharField(max_length=25, null=True, blank=True)
    NOMBRE_PILA   = models.CharField(max_length=70)
    DIRECCION     = models.CharField(max_length=36)
    COD_DOCUMENTO = models.CharField(max_length=3)
    NRO_DOCUMENTO = models.CharField(max_length=12, null=True, blank=True)
    TELEFONO_REF  = models.IntegerField(null=True, blank=True)
    SEXO          = models.CharField(max_length=1, null=True, blank=True)
    EMAIL         = models.EmailField(max_length=50, null=True, blank=True)

    # Mapear password del AbstractBaseUser al nombre de columna requerido
    password      = models.CharField("password", max_length=128, db_column="CONTRASENA", null=True, blank=True)
    rol           = models.CharField(max_length=20, choices=ROLES, default="cliente")
    # Flags de negocio
    sincronizado  = models.BooleanField(default=False)
    activo        = models.BooleanField(default=True)
    migrado       = models.BooleanField(default=False)

    # Requeridos por Django
    is_staff      = models.BooleanField(default=False)
    is_active     = models.BooleanField(default=True)  # DRF usa esto
    is_superuser  = models.BooleanField(default=False)
    last_login    = models.DateTimeField(blank=True, null=True)
    date_joined   = models.DateTimeField(default=timezone.now)

    creado_en     = models.DateTimeField(auto_now_add=True)
    actualizado_en= models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "COD_CLIENTE"
    REQUIRED_FIELDS = ["NOMBRE_PILA", "DIRECCION", "COD_DOCUMENTO"]

    objects = ClienteNuevoManager()

    class Meta:
        db_table = "clientes_nuevos"
        verbose_name = "Cliente nuevo"
        verbose_name_plural = "Clientes nuevos"

    def __str__(self):
        return f"{self.COD_CLIENTE} - {self.NOMBRE_PILA}"

    # coherencia con tu bandera de negocio
    def delete(self, using=None, keep_parents=False):
        self.activo = False
        self.is_active = False
        self.save(update_fields=["activo", "is_active"])

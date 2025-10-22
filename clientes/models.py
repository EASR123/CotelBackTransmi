from django.db import models

# Create your models here.
from django.db import models

# Tabla destino en tu DB local (MySQL/PostgreSQL)
class ClienteLocal(models.Model):
    cod_cliente = models.CharField(max_length=13, unique=True)
    ape_paterno = models.CharField(max_length=20, null=True, blank=True)
    ape_materno = models.CharField(max_length=20, null=True, blank=True)
    nombres = models.CharField(max_length=25, null=True, blank=True)
    nombre_pila = models.CharField(max_length=70)
    direccion = models.CharField(max_length=36)
    cod_documento = models.CharField(max_length=3)
    nro_documento = models.CharField(max_length=12, null=True, blank=True)
    tipo_personeria = models.CharField(max_length=1)
    telefono_ref = models.BigIntegerField(null=True, blank=True)
    abonado = models.CharField(max_length=1, null=True, blank=True)
    direccion_esp = models.CharField(max_length=36, null=True, blank=True)
    nro_ruc = models.BigIntegerField(null=True, blank=True)
    sexo = models.CharField(max_length=1, null=True, blank=True)
    estado_civil = models.CharField(max_length=1, null=True, blank=True)
    fax = models.BigIntegerField(null=True, blank=True)
    casilla = models.BigIntegerField(null=True, blank=True)
    email = models.CharField(max_length=50, null=True, blank=True)
    nombre_factura = models.CharField(max_length=70)
    ruc_factura = models.BigIntegerField(null=True, blank=True)
    dir_factura = models.CharField(max_length=36, null=True, blank=True)
    dir_esp_factura = models.CharField(max_length=36, null=True, blank=True)
    ingresos = models.BigIntegerField(null=True, blank=True)
    luem_cod_lugar_emision = models.CharField(max_length=3, null=True, blank=True)
    inmu_cod_inmueble = models.IntegerField(null=True, blank=True)
    inmu_cod_inmueble_facturar = models.IntegerField(null=True, blank=True)
    zona_cod_zona = models.CharField(max_length=4, null=True, blank=True)
    zona_ciud_cod_ciudad = models.CharField(max_length=3, null=True, blank=True)
    zona_cod_zona_facturar = models.CharField(max_length=4, null=True, blank=True)
    zona_ciud_cod_ciudad_facturar = models.CharField(max_length=3, null=True, blank=True)
    rubr_cod_rubro = models.CharField(max_length=3, null=True, blank=True)
    f_nacimiento = models.DateField(null=True, blank=True)
    acti_cod_actividad = models.CharField(max_length=3, null=True, blank=True)
    ape_casada = models.CharField(max_length=20, null=True, blank=True)
    complemento = models.CharField(max_length=4, null=True, blank=True)

    class Meta:
        db_table = "clientes_oracle_copy"

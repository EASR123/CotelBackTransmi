from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import ClienteNuevo

@admin.register(ClienteNuevo)
class ClienteNuevoAdmin(UserAdmin):
    model = ClienteNuevo
    list_display = ("COD_CLIENTE","NOMBRE_PILA","EMAIL","activo","is_staff","is_superuser","creado_en")
    list_filter  = ("activo","is_staff","is_superuser","sincronizado","migrado")
    search_fields= ("COD_CLIENTE","NOMBRE_PILA","EMAIL","NRO_DOCUMENTO")
    ordering     = ("-creado_en",)

    fieldsets = (
        ("Credenciales", {"fields": ("COD_CLIENTE","password")}),
        ("Información personal", {"fields": ("NOMBRE_PILA","APE_PATERNO","APE_MATERNO","NOMBRES","DIRECCION","COD_DOCUMENTO","NRO_DOCUMENTO","TELEFONO_REF","SEXO","EMAIL")}),
        ("Estados", {"fields": ("activo","sincronizado","migrado","is_active")}),
        ("Permisos", {"fields": ("is_staff","is_superuser","groups","user_permissions")}),
        ("Fechas", {"fields": ("last_login","date_joined","creado_en","actualizado_en")}),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("COD_CLIENTE","password","NOMBRE_PILA","DIRECCION","COD_DOCUMENTO","EMAIL","is_staff","is_superuser"),
        }),
    )

from django.urls import path
from .views import migrar_usuarios_oracle,test_oracle

urlpatterns = [
    path("migrar-usuarios-oracle/", migrar_usuarios_oracle, name="migrar_usuarios_oracle"),
    path("test-oracle/", test_oracle),
]

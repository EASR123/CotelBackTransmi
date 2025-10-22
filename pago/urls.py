from django.urls import path
from .views import PagoListCreateView

urlpatterns = [
    path("pagos/", PagoListCreateView.as_view(), name="pagos"),
]

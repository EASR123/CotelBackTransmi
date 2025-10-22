from django.urls import path
from .views import CustomTokenObtainPairView, RegisterView, MeView, ChangePasswordView, FirstUpdateView

urlpatterns = [
    path("auth/login/", CustomTokenObtainPairView.as_view(), name="login"),
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/me/", MeView.as_view(), name="me"),
    path("auth/change-password/", ChangePasswordView.as_view(), name="change-password"),
    path("auth/first-update/", FirstUpdateView.as_view(), name="first-update"),
]

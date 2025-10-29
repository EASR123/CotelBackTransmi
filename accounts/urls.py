# accounts/urls.py
from django.urls import path, include  # 👈 incluye 'include'
from .views import (
    CustomTokenObtainPairView, RegisterView, MeView,
    ChangePasswordView, FirstUpdateView, create_superadmin
)
from rest_framework.routers import DefaultRouter
from .views_admin import UserAdminViewSet

router = DefaultRouter()
router.register(r'admin/users', UserAdminViewSet, basename='users-admin')

urlpatterns = [
    path("auth/login/", CustomTokenObtainPairView.as_view(), name="login"),
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/me/", MeView.as_view(), name="me"),
    path("auth/change-password/", ChangePasswordView.as_view(), name="change-password"),
    path("auth/first-update/", FirstUpdateView.as_view(), name="first-update"),
    path("auth/create-superadmin/", create_superadmin, name="create-superadmin"),

    # 👇 Esto expone /admin/users/ y /admin/users/{pk}/
    path("", include(router.urls)),
]

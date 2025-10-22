from django.contrib.auth.base_user import BaseUserManager

class ClienteNuevoManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, COD_CLIENTE, password=None, **extra_fields):
        if not COD_CLIENTE:
            raise ValueError("El usuario debe tener COD_CLIENTE")
        user = self.model(COD_CLIENTE=COD_CLIENTE, **extra_fields)
        if password:
            user.set_password(password)  # se guarda hash en CONTRASENA
        else:
            user.set_unusable_password()
        user.is_active = extra_fields.get("activo", True)
        user.save(using=self._db)
        return user

    def create_superuser(self, COD_CLIENTE, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("activo", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser debe tener is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser debe tener is_superuser=True.")

        return self.create_user(COD_CLIENTE, password, **extra_fields)

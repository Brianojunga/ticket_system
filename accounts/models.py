"""CustomUser model with UUID PK, email-based auth, and role field."""
import uuid
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class Role(models.TextChoices):
    SUPER_ADMIN     = "super_admin",     "Super Admin"
    EVENT_ADMIN     = "event_admin",     "Event Admin"
    CHECKIN_OFFICER = "checkin_officer", "Check-in Officer"
    FINANCE_OFFICER = "finance_officer", "Finance Officer"
    NORMAL_USER     = "normal_user",     "Normal User"


class CustomUserManager(BaseUserManager):
    def create_user(self, email, display_name, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        extra_fields.setdefault("role", Role.NORMAL_USER)
        user = self.model(email=email, display_name=display_name, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, display_name, password=None, **extra_fields):
        extra_fields["is_staff"] = True
        extra_fields["is_superuser"] = True
        extra_fields["role"] = Role.SUPER_ADMIN
        return self.create_user(email, display_name, password, **extra_fields)


class CustomUser(AbstractBaseUser, PermissionsMixin):
    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email        = models.EmailField(max_length=254, unique=True)
    first_name   = models.CharField(max_length=100)
    last_name    = models.Charfield(max_length=100)
    role         = models.CharField(max_length=30, choices=Role.choices, default=Role.NORMAL_USER)
    is_active    = models.BooleanField(default=True)
    is_staff     = models.BooleanField(default=False)
    date_joined  = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD  = "email"
    REQUIRED_FIELDS = ["first_name, last_name"]

    objects = CustomUserManager()

    class Meta:
        ordering = ["email"]
        verbose_name = "User"
        verbose_name_plural = "Users"
        indexes = [
            models.Index(fields=["email"]),
            models.Index(fields=["role"]),
        ]

    def __str__(self):
        return f"{self.email} ({self.role})"

    @property
    def is_super_admin(self):
        return self.role == Role.SUPER_ADMIN

    @property
    def is_event_admin(self):
        return self.role == Role.EVENT_ADMIN

    @property
    def is_checkin_officer(self):
        return self.role == Role.CHECKIN_OFFICER

    @property
    def is_finance_officer(self):
        return self.role == Role.FINANCE_OFFICER

from django.contrib.auth.models import AbstractUser
from django.db import models

class Usuario(AbstractUser):
    ROLES = (
        ('cliente', 'Cliente'),
        ('recepcionista', 'Recepcionista'),
        ('admin', 'Administrador'),
    )

    rol = models.CharField(
        max_length=20,
        choices=ROLES,
        default='cliente',
        verbose_name='Rol'
    )
    telefono = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name='Teléfono'
    )

    def __str__(self):
        return f"{self.username} ({self.get_rol_display()})"

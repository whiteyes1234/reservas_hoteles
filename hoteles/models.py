# hoteles/models.py
from django.db import models
from django.core.exceptions import ValidationError
from datetime import date
from usuarios.models import Usuario


class Hotel(models.Model):
    nombre = models.CharField(max_length=150)
    direccion = models.CharField(max_length=250)
    ciudad = models.CharField(max_length=100)
    estrellas = models.PositiveSmallIntegerField(default=3)
    descripcion = models.TextField(blank=True, null=True)
    propietario = models.ForeignKey(
        Usuario,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='hoteles',
        help_text="Administrador o dueño del hotel"
    )

    def __str__(self):
        return f"{self.nombre} - {self.ciudad}"


class Habitacion(models.Model):
    hotel = models.ForeignKey(
        Hotel,
        on_delete=models.CASCADE,
        related_name='habitaciones'
    )
    numero = models.CharField(max_length=20)
    tipo = models.CharField(max_length=100)  # Ej: simple, doble, suite
    capacidad = models.PositiveIntegerField(default=1)
    precio_por_noche = models.DecimalField(max_digits=8, decimal_places=2)
    disponible = models.BooleanField(default=True)

    def __str__(self):
        return f"Habitación {self.numero} - {self.hotel.nombre}"


# 🆕 Modelo: Reserva (con validación segura de fechas)
class Reserva(models.Model):
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('confirmada', 'Confirmada'),
        ('cancelada', 'Cancelada'),
        ('finalizada', 'Finalizada'),
    ]

    cliente = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name='reservas',
        limit_choices_to={'rol': 'cliente'}
    )
    habitacion = models.ForeignKey(
        Habitacion,
        on_delete=models.CASCADE,
        related_name='reservas'
    )
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    fecha_reserva = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, default='pendiente')

    def clean(self):
        """Validaciones de coherencia y superposición de fechas"""

        # Evita validación si no hay habitación asignada aún
        if not self.habitacion_id:
            return

        # Validar coherencia de fechas
        if self.fecha_inicio and self.fecha_fin:
            if self.fecha_fin <= self.fecha_inicio:
                raise ValidationError("La fecha de fin debe ser posterior a la fecha de inicio.")

            if self.fecha_inicio < date.today():
                raise ValidationError("La fecha de inicio no puede ser anterior a hoy.")
        else:
            return  # Si falta alguna fecha, no validar más

        # Verificar conflictos de reservas existentes
        conflicto = Reserva.objects.filter(
            habitacion=self.habitacion,
            estado__in=['pendiente', 'confirmada']
        ).exclude(id=self.id).filter(
            fecha_inicio__lt=self.fecha_fin,
            fecha_fin__gt=self.fecha_inicio
        )

        if conflicto.exists():
            raise ValidationError("La habitación ya está reservada en ese rango de fechas.")

    def duracion_estadia(self):
        return (self.fecha_fin - self.fecha_inicio).days

    def total_a_pagar(self):
        return self.duracion_estadia() * self.habitacion.precio_por_noche

    def __str__(self):
        return f"Reserva de {self.cliente.username} - {self.habitacion} ({self.estado})"

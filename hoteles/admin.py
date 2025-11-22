from django.contrib import admin
from .models import Hotel, Habitacion

@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'ciudad', 'estrellas', 'propietario')
    search_fields = ('nombre', 'ciudad')


@admin.register(Habitacion)
class HabitacionAdmin(admin.ModelAdmin):
    list_display = ('numero', 'hotel', 'tipo', 'capacidad', 'precio_por_noche', 'disponible')
    list_filter = ('hotel', 'disponible')

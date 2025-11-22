# hoteles/forms.py
from django import forms
from .models import Hotel, Habitacion, Reserva


class HotelForm(forms.ModelForm):
    class Meta:
        model = Hotel
        fields = ['nombre', 'direccion', 'ciudad', 'estrellas', 'descripcion']
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Descripción breve del hotel'}),
        }

    def clean_estrellas(self):
        estrellas = self.cleaned_data.get('estrellas')
        if estrellas < 1 or estrellas > 5:
            raise forms.ValidationError('Las estrellas deben estar entre 1 y 5.')
        return estrellas

    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        if len(nombre) < 3:
            raise forms.ValidationError('El nombre del hotel debe tener al menos 3 caracteres.')
        return nombre


class HabitacionForm(forms.ModelForm):
    class Meta:
        model = Habitacion
        fields = ['numero', 'tipo', 'capacidad', 'precio_por_noche', 'disponible']
        widgets = {
            'tipo': forms.TextInput(attrs={'placeholder': 'Ej: Simple, Doble, Suite'}),
            'precio_por_noche': forms.NumberInput(attrs={'min': '0'}),
        }

    def clean_capacidad(self):
        capacidad = self.cleaned_data.get('capacidad')
        if capacidad < 1:
            raise forms.ValidationError('La capacidad debe ser al menos 1 persona.')
        return capacidad


# 🔹 NUEVO: Formulario de reserva
class ReservaForm(forms.ModelForm):
    class Meta:
        model = Reserva
        fields = ['fecha_inicio', 'fecha_fin']  # 👈 Eliminamos 'habitacion'
        widgets = {
            'fecha_inicio': forms.DateInput(attrs={'type': 'date'}),
            'fecha_fin': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        fecha_inicio = cleaned_data.get('fecha_inicio')
        fecha_fin = cleaned_data.get('fecha_fin')

        # Validación lógica básica
        if fecha_inicio and fecha_fin:
            if fecha_fin <= fecha_inicio:
                raise forms.ValidationError("La fecha de salida debe ser posterior a la fecha de entrada.")
        return cleaned_data


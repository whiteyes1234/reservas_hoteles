# usuarios/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Usuario


class RegistroUsuarioForm(UserCreationForm):
    class Meta:
        model = Usuario
        fields = ['username', 'email', 'rol', 'password1', 'password2']
        widgets = {
            'email': forms.EmailInput(attrs={'placeholder': 'ejemplo@correo.com'}),
            'username': forms.TextInput(attrs={'placeholder': 'Nombre de usuario'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if Usuario.objects.filter(email=email).exists():
            raise forms.ValidationError('Este correo ya está registrado.')
        return email


class LoginUsuarioForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'placeholder': 'Usuario o correo'}),
        label="Usuario"
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Contraseña'}),
        label="Contraseña"
    )


class EditarPerfilForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={'readonly': 'readonly'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        usuario_id = self.instance.id
        if Usuario.objects.exclude(id=usuario_id).filter(email=email).exists():
            raise forms.ValidationError('Este correo ya está en uso por otro usuario.')
        return email

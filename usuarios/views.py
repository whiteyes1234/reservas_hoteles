# usuarios/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from .forms import RegistroUsuarioForm, LoginUsuarioForm, EditarPerfilForm
from .models import Usuario
from hoteles.models import Hotel  # 👈 para mostrar hoteles disponibles
from django.core.mail import send_mail
from django.http import HttpResponse
from django.conf import settings


def registro_usuario(request):
    if request.method == 'POST':
        form = RegistroUsuarioForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = RegistroUsuarioForm()
    return render(request, 'usuarios/registro.html', {'form': form})


def login_usuario(request):
    if request.method == 'POST':
        form = LoginUsuarioForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user:
                login(request, user)
                return redirect('dashboard')
    else:
        form = LoginUsuarioForm()
    return render(request, 'usuarios/login.html', {'form': form})


@login_required
def logout_usuario(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    usuario = request.user
    if usuario.rol == 'admin':
        return render(request, 'usuarios/dashboard_admin.html')
    elif usuario.rol == 'recepcionista':
        return render(request, 'usuarios/dashboard_recepcionista.html')
    else:
        return render(request, 'usuarios/dashboard_cliente.html')


@login_required
def editar_perfil(request):
    usuario = request.user
    if request.method == 'POST':
        form = EditarPerfilForm(request.POST, instance=usuario)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = EditarPerfilForm(instance=usuario)
    return render(request, 'usuarios/editar_perfil.html', {'form': form})


@login_required
def lista_hoteles_clientes(request):
    """Muestra los hoteles disponibles al cliente."""
    hoteles = Hotel.objects.all()
    return render(request, 'usuarios/hoteles_disponibles.html', {'hoteles': hoteles})

def prueba_correo(request):
    send_mail(
        subject='Correo de prueba - Sistema de Reservas',
        message='Este es un correo de prueba enviado desde Django ✔',
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=['TU_CORREO@GMAIL.COM'],
        fail_silently=False,
    )
    return HttpResponse("Correo enviado exitosamente 🎉")
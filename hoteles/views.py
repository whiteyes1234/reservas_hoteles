from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from .models import Hotel, Habitacion, Reserva
from .forms import HotelForm, HabitacionForm, ReservaForm

# --- Hoteles ---
@login_required
def lista_hoteles(request):
    hoteles = Hotel.objects.all().select_related('propietario')
    return render(request, 'hoteles/lista_hoteles.html', {'hoteles': hoteles})


@login_required
def crear_hotel(request):
    if request.method == 'POST':
        form = HotelForm(request.POST)
        if form.is_valid():
            hotel = form.save(commit=False)
            hotel.propietario = request.user
            hotel.save()
            return redirect('lista_hoteles')
    else:
        form = HotelForm()
    return render(request, 'hoteles/form_hotel.html', {'form': form})


@login_required
def editar_hotel(request, pk):
    hotel = get_object_or_404(Hotel, pk=pk)
    if request.method == 'POST':
        form = HotelForm(request.POST, instance=hotel)
        if form.is_valid():
            form.save()
            return redirect('lista_hoteles')
    else:
        form = HotelForm(instance=hotel)
    return render(request, 'hoteles/form_hotel.html', {'form': form})


@login_required
def eliminar_hotel(request, pk):
    hotel = get_object_or_404(Hotel, pk=pk)
    hotel.delete()
    return redirect('lista_hoteles')


# --- Habitaciones ---
@login_required
def lista_habitaciones(request, hotel_id):
    hotel = get_object_or_404(Hotel, id=hotel_id)
    habitaciones = hotel.habitaciones.all()
    return render(request, 'hoteles/lista_habitaciones.html', {'hotel': hotel, 'habitaciones': habitaciones})


@login_required
def crear_habitacion(request, hotel_id):
    hotel = get_object_or_404(Hotel, id=hotel_id)
    if request.method == 'POST':
        form = HabitacionForm(request.POST)
        if form.is_valid():
            habitacion = form.save(commit=False)
            habitacion.hotel = hotel
            habitacion.save()
            return redirect('lista_habitaciones', hotel.id)
    else:
        form = HabitacionForm()
    return render(request, 'hoteles/form_habitacion.html', {'form': form, 'hotel': hotel})


@login_required
def editar_habitacion(request, pk):
    habitacion = get_object_or_404(Habitacion, pk=pk)
    if request.method == 'POST':
        form = HabitacionForm(request.POST, instance=habitacion)
        if form.is_valid():
            form.save()
            return redirect('lista_habitaciones', habitacion.hotel.id)
    else:
        form = HabitacionForm(instance=habitacion)
    return render(request, 'hoteles/form_habitacion.html', {'form': form, 'hotel': habitacion.hotel})


@login_required
def eliminar_habitacion(request, pk):
    habitacion = get_object_or_404(Habitacion, pk=pk)
    hotel_id = habitacion.hotel.id
    habitacion.delete()
    return redirect('lista_habitaciones', hotel_id)



# --- Reservas ---
@login_required
def registrar_reserva(request, habitacion_id):
    habitacion = get_object_or_404(Habitacion, id=habitacion_id)

    if request.method == 'POST':
        form = ReservaForm(request.POST)
        if form.is_valid():
            reserva = form.save(commit=False)
            reserva.cliente = request.user  # ✅ CORRECTO: el modelo usa 'cliente', no 'usuario'
            reserva.habitacion = habitacion  # ✅ Asignamos la habitación
            reserva.estado = 'pendiente'
            reserva.save()

            # 🔹 Actualizar disponibilidad
            habitacion.disponible = False
            habitacion.save()

            messages.success(request, "Reserva registrada correctamente.")
            return redirect('detalle_reserva', reserva_id=reserva.id)
    else:
        form = ReservaForm(initial={'habitacion': habitacion})

    return render(request, 'hoteles/form_reserva.html', {
        'form': form,
        'habitacion': habitacion
    })



@login_required
def detalle_reserva(request, reserva_id):
    reserva = get_object_or_404(Reserva, id=reserva_id)
    return render(request, 'hoteles/detalle_reserva.html', {'reserva': reserva})


@login_required
def mis_reservas(request):
    reservas = Reserva.objects.filter(cliente=request.user).select_related('habitacion__hotel')
    return render(request, 'hoteles/mis_reservas.html', {'reservas': reservas})


@login_required
def cancelar_reserva(request, reserva_id):
    """Permite al cliente cancelar una reserva pendiente o confirmada"""
    reserva = get_object_or_404(Reserva, id=reserva_id, cliente=request.user)

    if reserva.estado not in ['pendiente', 'confirmada']:
        messages.warning(request, "No puedes cancelar una reserva que ya está finalizada o cancelada.")
        return redirect('detalle_reserva', reserva.id)

    reserva.estado = 'cancelada'
    reserva.save()
    messages.success(request, "Tu reserva fue cancelada exitosamente.")
    return redirect('mis_reservas')

# --- Listado de Habitaciones (Cliente) ---
@login_required
def lista_habitaciones_cliente(request, hotel_id):
    """
    Vista para mostrar las habitaciones disponibles desde la perspectiva del cliente.
    Permite acceder al formulario de reserva.
    """
    hotel = get_object_or_404(Hotel, id=hotel_id)
    habitaciones = hotel.habitaciones.all()

    return render(request, 'hoteles/lista_habitaciones_cliente.html', {
        'hotel': hotel,
        'habitaciones': habitaciones
    })

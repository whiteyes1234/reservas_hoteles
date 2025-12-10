from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from .models import Hotel, Habitacion, Reserva
from .forms import HotelForm, HabitacionForm, ReservaForm
from datetime import date
from django.core.mail import send_mail
from django.conf import settings
import yagmail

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
def mis_reservas(request):
    reservas = Reserva.objects.filter(cliente=request.user).order_by('-fecha_reserva')
    return render(request, 'hoteles/mis_reservas.html', {'reservas': reservas})


@login_required
def detalle_reserva(request, reserva_id):
    reserva = get_object_or_404(Reserva, id=reserva_id, cliente=request.user)
    return render(request, 'hoteles/detalle_reserva.html', {'reserva': reserva})


@login_required
def cancelar_reserva(request, reserva_id):
    reserva = get_object_or_404(Reserva, id=reserva_id, cliente=request.user)

    reserva.estado = 'cancelada'
    reserva.habitacion.disponible = True
    reserva.habitacion.save()
    reserva.save()

    messages.success(request, "Reserva cancelada correctamente.")
    return redirect('mis_reservas')


@login_required
def editar_reserva(request, reserva_id):
    reserva = get_object_or_404(Reserva, id=reserva_id, cliente=request.user)

    if request.method == "POST":
        form = ReservaForm(request.POST, instance=reserva)
        if form.is_valid():
            form.save()
            messages.success(request, "Reserva modificada correctamente.")
            return redirect('detalle_reserva', reserva_id=reserva.id)
    else:
        form = ReservaForm(instance=reserva)

    return render(request, 'hoteles/editar_reserva.html', {'form': form, 'reserva': reserva})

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

@login_required
def reservas_dia(request):
    fecha = request.GET.get("fecha", date.today())
    reservas = Reserva.objects.filter(
        fecha_inicio=fecha,
        estado__in=['confirmada','en_estadia']
    ).order_by('fecha_inicio')

    return render(request, 'hoteles/reservas_dia.html', {
        'reservas': reservas,
        'fecha': fecha
    })

@login_required
def checkin_reserva(request, reserva_id):
    reserva = get_object_or_404(Reserva, id=reserva_id)

    if reserva.estado != "confirmada":
        messages.error(request, "Solo se puede hacer check-in de reservas confirmadas.")
        return redirect('reservas_dia')

    reserva.estado = "en_estadia"
    reserva.habitacion.disponible = False
    reserva.save()
    reserva.habitacion.save()

    messages.success(request, "Check-in realizado correctamente.")
    return redirect('detalle_reserva', reserva_id=reserva.id)


@login_required
def checkout_reserva(request, reserva_id):
    reserva = get_object_or_404(Reserva, id=reserva_id)

    if reserva.estado != "en_estadia":
        messages.error(request, "Solo se puede hacer check-out de huéspedes registrados.")
        return redirect('reservas_dia')

    reserva.estado = "finalizada"
    reserva.habitacion.disponible = True
    reserva.save()
    reserva.habitacion.save()

    messages.success(request, "Check-out realizado correctamente.")
    return redirect('detalle_reserva', reserva_id=reserva.id)


@login_required
def confirmar_reserva(request, reserva_id):
    reserva = get_object_or_404(Reserva, id=reserva_id)

    # Cambiar estado
    reserva.estado = "confirmada"
    reserva.save()

    messages.success(request, "Reserva confirmada exitosamente.")
    return redirect('detalle_reserva', reserva_id=reserva.id)

@login_required
def reservas_futuras(request):
    hoy = date.today()
    reservas = Reserva.objects.filter(
        fecha_inicio__gt=hoy,
        estado='confirmada'
    ).order_by('fecha_inicio')

    return render(request, 'hoteles/reservas_futuras.html', {'reservas': reservas})



@login_required
def pagar_reserva(request, reserva_id):
    reserva = get_object_or_404(Reserva, id=reserva_id, cliente=request.user)

    if reserva.estado != "pendiente":
        messages.error(request, "Solo puedes pagar reservas pendientes.")
        return redirect('detalle_reserva', reserva_id=reserva.id)

    reserva.estado = "confirmada"
    reserva.save()

    # 🔔 Enviar correo de confirmación
    enviar_correo_confirmacion(reserva)

    messages.success(request, "Pago realizado exitosamente. La reserva ha sido confirmada y se envió el correo.")
    return redirect('detalle_reserva', reserva_id=reserva.id)


def enviar_correo_confirmacion(reserva):
  yag = yagmail.SMTP("loscheches510@gmail.com","ocfc-ydnm-ckhl-wwkl")
  yag.send(
    to="iaosccoc@unac.edu.pe",
    subject="Hotel",
    contents="Informacion"
  )

  '''
    asunto = "Reserva Confirmada - Sistema de Reservas de Hoteles"
    mensaje = f"""
    Hola {reserva.cliente.username},

    Tu reserva en el hotel {reserva.habitacion.hotel.nombre} ha sido CONFIRMADA exitosamente.
    
    Detalles:
    - Habitación: {reserva.habitacion.numero}
    - Fechas: {reserva.fecha_inicio} → {reserva.fecha_fin}
    - Estado actual: {reserva.estado}

    ¡Gracias por reservar con nosotros!
    """
    destinatario = [reserva.cliente.email]

    send_mail(
        asunto,
        mensaje,
        settings.EMAIL_HOST_USER,
        destinatario,
        fail_silently=False,
    )

'''

@login_required
def comprobante_reserva(request, reserva_id):
    reserva = get_object_or_404(Reserva, id=reserva_id, cliente=request.user)
    return render(request, 'hoteles/comprobante_reserva.html', {'reserva': reserva})

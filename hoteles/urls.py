from django.urls import path
from . import views

urlpatterns = [
    # --- Hoteles ---
    path('', views.lista_hoteles, name='lista_hoteles'),
    path('crear/', views.crear_hotel, name='crear_hotel'),
    path('editar/<int:pk>/', views.editar_hotel, name='editar_hotel'),
    path('eliminar/<int:pk>/', views.eliminar_hotel, name='eliminar_hotel'),

    # --- Habitaciones (Administrador / Recepcionista) ---
    path('<int:hotel_id>/habitaciones/', views.lista_habitaciones, name='lista_habitaciones'),
    path('<int:hotel_id>/habitaciones/crear/', views.crear_habitacion, name='crear_habitacion'),
    path('habitaciones/<int:pk>/editar/', views.editar_habitacion, name='editar_habitacion'),
    path('habitaciones/<int:pk>/eliminar/', views.eliminar_habitacion, name='eliminar_habitacion'),

    # --- Habitaciones (Cliente) ---
    path('<int:hotel_id>/habitaciones_cliente/', views.lista_habitaciones_cliente, name='lista_habitaciones_cliente'),

    # --- Reservas ---
    path('habitacion/<int:habitacion_id>/reservar/', views.registrar_reserva, name='registrar_reserva'),
    path('reserva/<int:reserva_id>/', views.detalle_reserva, name='detalle_reserva'),
    path('mis-reservas/', views.mis_reservas, name='mis_reservas'),
    path('reserva/<int:reserva_id>/cancelar/', views.cancelar_reserva, name='cancelar_reserva'),

    # 🔧 🚨 Ruta faltante, recién agregada
    path('reserva/<int:reserva_id>/editar/', views.editar_reserva, name='editar_reserva'),


    path('reservas-dia/', views.reservas_dia, name='reservas_dia'),
    path('reserva/<int:reserva_id>/checkin/', views.checkin_reserva, name='checkin_reserva'),
    path('reserva/<int:reserva_id>/checkout/', views.checkout_reserva, name='checkout_reserva'),
    path('reserva/<int:reserva_id>/confirmar/', views.confirmar_reserva, name='confirmar_reserva'),

    path('reservas/futuras/', views.reservas_futuras, name='reservas_futuras'),

    path('reserva/<int:reserva_id>/pagar/', views.pagar_reserva, name='pagar_reserva'),
    path('reserva/<int:reserva_id>/comprobante/', views.comprobante_reserva, name='comprobante_reserva'),




]

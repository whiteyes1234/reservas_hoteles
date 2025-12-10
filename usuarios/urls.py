from django.urls import path
from . import views

urlpatterns = [
    path('registro/', views.registro_usuario, name='registro'),
    path('login/', views.login_usuario, name='login'),
    path('logout/', views.logout_usuario, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('hoteles-clientes/', views.lista_hoteles_clientes, name='lista_hoteles_clientes'),
    path('editar-perfil/', views.editar_perfil, name='editar_perfil'),
    # 🔹 Eliminamos o comentamos esta línea porque aún no existe la vista
    # path('hoteles-clientes/', views.lista_hoteles_clientes, name='lista_hoteles_clientes'),
    path('prueba-correo/', views.prueba_correo, name='prueba_correo'),

]

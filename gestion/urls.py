from django.urls import path, re_path
from django.contrib.auth import views as auth_views

from . import views, views_usuarios
urlpatterns = [
    path('', views.index, name='index'),
    path('festivales/', views.lista_festivales, name='lista_festivales'),
    path('festival/<int:id>/', views.detalle_festival, name='detalle_festival'),
    path('artistas/top/', views.top_artistas, name='top_artistas'),
    path('artistas/<str:genero>/', views.artistas_por_genero, name='artistas_por_genero'),
    path('festival/<int:id>/entradas/<str:tipo>/', views.entradas_festival, name='entradas_festival'),
    re_path(r'^festivales/anio/(?P<anio>[0-9]{4})/$', views.festivales_por_anio, name='festivales_por_anio'),
    path('estadisticas/entradas/', views.estadisticas_entradas, name='estadisticas_entradas'),
    path('actuaciones/sin-escenario/', views.actuaciones_sin_escenario, name='actuaciones_sin_escenario'),
    path('asistentes/', views.lista_asistentes, name='lista_asistentes'),
        # CRUD de festivales
    path('crud/festivales/', views.festival_listar, name='festival_listar'),
    path('crud/festivales/nuevo/', views.festival_crear, name='festival_crear'),
    path('crud/festivales/<int:id>/editar/', views.festival_editar, name='festival_editar'),
    path('crud/festivales/<int:id>/eliminar/', views.festival_eliminar, name='festival_eliminar'),
        # CRUD de artistas
    path('crud/artistas/', views.artista_listar, name='artista_listar'),
    path('crud/artistas/nuevo/', views.artista_crear, name='artista_crear'),
    path('crud/artistas/<int:id>/editar/', views.artista_editar, name='artista_editar'),
    path('crud/artistas/<int:id>/eliminar/', views.artista_eliminar, name='artista_eliminar'),
        # CRUD de patrocinadores
    path('crud/patrocinadores/', views.patrocinador_listar, name='patrocinador_listar'),
    path('crud/patrocinadores/nuevo/', views.patrocinador_crear, name='patrocinador_crear'),
    path('crud/patrocinadores/<int:id>/editar/', views.patrocinador_editar, name='patrocinador_editar'),
    path('crud/patrocinadores/<int:id>/eliminar/', views.patrocinador_eliminar, name='patrocinador_eliminar'),

        # CRUD de asistentes
    path('crud/asistentes/', views.asistente_listar, name='asistente_listar'),
    path('crud/asistentes/nuevo/', views.asistente_crear, name='asistente_crear'),
    path('crud/asistentes/<int:id>/editar/', views.asistente_editar, name='asistente_editar'),
    path('crud/asistentes/<int:id>/eliminar/', views.asistente_eliminar, name='asistente_eliminar'),
        # CRUD de escenarios
    path('crud/escenarios/', views.escenario_listar, name='escenario_listar'),
    path('crud/escenarios/nuevo/', views.escenario_crear, name='escenario_crear'),
    path('crud/escenarios/<int:id>/editar/', views.escenario_editar, name='escenario_editar'),
    path('crud/escenarios/<int:id>/eliminar/', views.escenario_eliminar, name='escenario_eliminar'),
        # CRUD de entradas
    path('crud/entradas/', views.entrada_listar, name='entrada_listar'),
    path('crud/entradas/nuevo/', views.entrada_crear, name='entrada_crear'),
    path('crud/entradas/<int:id>/editar/', views.entrada_editar, name='entrada_editar'),
    path('crud/entradas/<int:id>/eliminar/', views.entrada_eliminar, name='entrada_eliminar'),
        # Registro de usuarios
    path('registro/', views_usuarios.elegir_registro, name='registro'),
    path('registro/organizador/', views_usuarios.registro_organizador, name='registro_organizador'),
    path('registro/asistente/', views_usuarios.registro_asistente, name='registro_asistente'),
    path('login/', views_usuarios.login_usuario, name='login'),
    path('logout/', views_usuarios.logout_usuario, name='logout'),
    # Reinicio de contraseña (vistas que ya trae Django)
    path('password/reset/', auth_views.PasswordResetView.as_view(
        template_name='gestion/usuarios/password_reset_form.html',
        email_template_name='gestion/usuarios/password_reset_email.txt',
        subject_template_name='gestion/usuarios/password_reset_subject.txt',
    ), name='password_reset'),
    path('password/reset/enviado/', auth_views.PasswordResetDoneView.as_view(
        template_name='gestion/usuarios/password_reset_done.html',
    ), name='password_reset_done'),
    path('password/reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='gestion/usuarios/password_reset_confirm.html',
    ), name='password_reset_confirm'),
    path('password/reset/completado/', auth_views.PasswordResetCompleteView.as_view(
        template_name='gestion/usuarios/password_reset_complete.html',
    ), name='password_reset_complete'),
]

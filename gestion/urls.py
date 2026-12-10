from django.urls import path, re_path
from . import views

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
]
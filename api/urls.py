from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView
from . import views

urlpatterns = [
    path('festivales/', views.Festivales.as_view()),
    path('festivales/mejorado/', views.FestivalesMejorado.as_view()),
    path('artistas/', views.Artistas.as_view()),
    path('patrocinadores/', views.Patrocinadores.as_view()),
    path('jwt/', TokenObtainPairView.as_view()),
    path('entradas/', views.Entradas.as_view()),
]

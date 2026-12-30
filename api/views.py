from oauth2_provider.contrib.rest_framework import TokenHasReadWriteScope
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication

from gestion import permisos
from . import serializers as s

class ListaOAuth(ListAPIView):
    # Solo lectura, protegida con OAuth 2 (scope "read")
    permission_classes = [IsAuthenticated, TokenHasReadWriteScope]

class Festivales(ListaOAuth):
    serializer_class = s.FestivalSimple
    def get_queryset(self):
        return permisos.festivales_visibles(self.request.user).order_by('fecha_inicio')

class FestivalesMejorado(ListaOAuth):
    serializer_class = s.FestivalMejorado
    def get_queryset(self):
        qs = (permisos.festivales_visibles(self.request.user).select_related('recinto')
              .prefetch_related('patrocinadores', 'escenarios', 'artistas'))
        nombre = self.request.query_params.get('nombre')
        if nombre:
            qs = qs.filter(nombre__icontains=nombre)
        return qs.order_by('fecha_inicio')

class Artistas(ListaOAuth):
    serializer_class = s.ArtistaMejorado
    def get_queryset(self):
        qs = (permisos.artistas_visibles(self.request.user).select_related('perfil')
              .prefetch_related('festivales'))
        minimo = self.request.query_params.get('popularidad', '')
        if minimo.isdecimal():
            qs = qs.filter(popularidad__gte=int(minimo))
        return qs.order_by('-popularidad')

class Patrocinadores(ListaOAuth):
    serializer_class = s.PatrocinadorMejorado
    def get_queryset(self):
        qs = permisos.patrocinadores_visibles(self.request.user).prefetch_related('festivales')
        minimo = self.request.query_params.get('aportacion', '')
        if minimo.isdecimal():
            qs = qs.filter(aportacion__gte=int(minimo))
        return qs.order_by('-aportacion')

class Entradas(ListAPIView):
    # Segundo tipo de autenticación: JWT
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = s.EntradaMejorada
    def get_queryset(self):
        qs = permisos.entradas_visibles(self.request.user).select_related('festival', 'asistente')
        tipo = self.request.query_params.get('tipo')
        if tipo:
            qs = qs.filter(tipo=tipo)
        return qs.order_by('-precio')

from rest_framework import serializers as s
from gestion.models import Artista, Entrada, Festival, Patrocinador

class FestivalSimple(s.ModelSerializer):
    class Meta:
        model = Festival
        fields = ['id', 'nombre', 'fecha_inicio', 'fecha_fin', 'aforo', 'activo']

class FestivalMejorado(FestivalSimple):
    recinto = s.CharField(source='recinto.nombre')
    patrocinadores = s.StringRelatedField(many=True)
    escenarios = s.StringRelatedField(many=True)
    artistas = s.StringRelatedField(many=True)
    class Meta(FestivalSimple.Meta):
        fields = FestivalSimple.Meta.fields + ['descripcion', 'recinto', 'patrocinadores', 'escenarios', 'artistas']

class ArtistaMejorado(s.ModelSerializer):
    genero = s.CharField(source='get_genero_display')
    instagram = s.CharField(source='perfil.instagram', default='')
    festivales = s.StringRelatedField(many=True)
    class Meta:
        model = Artista
        fields = ['id', 'nombre_artistico', 'genero', 'popularidad', 'instagram', 'festivales']

class PatrocinadorMejorado(s.ModelSerializer):
    festivales = s.StringRelatedField(many=True)
    class Meta:
        model = Patrocinador
        fields = ['id', 'nombre', 'sector', 'aportacion', 'web', 'festivales']

class EntradaMejorada(s.ModelSerializer):
    festival = s.StringRelatedField()
    asistente = s.StringRelatedField()
    class Meta:
        model = Entrada
        fields = ['codigo', 'tipo', 'precio', 'usada', 'festival', 'asistente']

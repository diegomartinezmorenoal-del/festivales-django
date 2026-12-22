from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator, FileExtensionValidator
import uuid

from .validators import validar_tamano_5mb

class Recinto(models.Model):
    nombre = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Nombre del recinto",
    )
    direccion = models.CharField(max_length=200)
    capacidad = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        help_text="Número máximo de personas",
    )
    latitud = models.FloatField(null=True, blank=True)
    longitud = models.FloatField(null=True, blank=True)

    def __str__(self):
        return self.nombre

class Patrocinador(models.Model):
    nombre = models.CharField(max_length=100)
    cif = models.CharField(max_length=9, unique=True)
    aportacion = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    sector = models.CharField(max_length=50, blank=True)
    web = models.URLField(blank=True)
    logo = models.ImageField(
        upload_to="patrocinadores/logos/",
        blank=True,
        validators=[validar_tamano_5mb],
        help_text="Imagen del logotipo (máximo 5 MB).",
    )
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        editable=False,
        related_name="+",
    )

    def __str__(self):
        return self.nombre
    
class Festival(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    aforo = models.PositiveIntegerField(default=1000)
    activo = models.BooleanField(default=True)
    cartel = models.ImageField(
        upload_to="festivales/carteles/",
        blank=True,
        validators=[validar_tamano_5mb],
        help_text="Cartel del festival (máximo 5 MB).",
    )

    recinto = models.OneToOneField(
        Recinto,
        on_delete=models.CASCADE,
        related_name="festival",
    )
    patrocinadores = models.ManyToManyField(
        Patrocinador,
        related_name="festivales",
        blank=True,
    )
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        editable=False,
        related_name="+",
    )
    def __str__(self):
        return self.nombre

class Artista(models.Model):
    GENEROS = [
        ("rock", "Rock"),
        ("pop", "Pop"),
        ("electronica", "Electrónica"),
        ("hiphop", "Hip hop"),
        ("flamenco", "Flamenco"),
        ("otro", "Otro"),
    ]

    nombre_artistico = models.CharField(max_length=100, unique=True)
    genero = models.CharField(max_length=20, choices=GENEROS, default="otro")
    biografia = models.TextField(blank=True)
    email = models.EmailField(blank=True)
    popularidad = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0)],
    )
    fecha_formacion = models.DateField(null=True, blank=True)
    foto = models.ImageField(
        upload_to="artistas/fotos/",
        blank=True,
        validators=[validar_tamano_5mb],
        help_text="Foto del artista (máximo 5 MB).",
    )
    dossier = models.FileField(
        upload_to="artistas/dossiers/",
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=["pdf"]), validar_tamano_5mb],
        help_text="Dossier en PDF (máximo 5 MB).",
    )
    festivales = models.ManyToManyField(
        Festival,
        through="Actuacion",
        related_name="artistas",
    )
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        editable=False,
        related_name="+",
    )
    def __str__(self):
        return self.nombre_artistico
 
class PerfilArtista(models.Model):
    artista = models.OneToOneField(
        Artista,
        on_delete=models.CASCADE,
        related_name="perfil",
    )
    web = models.URLField(blank=True)
    instagram = models.CharField(max_length=50, blank=True)
    cache = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    contrato_exclusivo = models.BooleanField(default=False)
    fecha_alta = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Perfil de {self.artista.nombre_artistico}"
class Escenario(models.Model):
    TIPOS = [
        ("principal", "Principal"),
        ("secundario", "Secundario"),
        ("carpa", "Carpa"),
    ]

    nombre = models.CharField(max_length=100)
    tipo = models.CharField(max_length=20, choices=TIPOS, default="secundario")
    capacidad = models.PositiveIntegerField(default=500)
    techado = models.BooleanField(default=False)

    festival = models.ForeignKey(
        Festival,
        on_delete=models.CASCADE,
        related_name="escenarios",
    )
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        editable=False,
        related_name="+",
    )
    def __str__(self):
        return f"{self.nombre} ({self.festival.nombre})"

class Actuacion(models.Model):
    artista = models.ForeignKey(Artista, on_delete=models.CASCADE)
    festival = models.ForeignKey(Festival, on_delete=models.CASCADE)
    escenario = models.ForeignKey(
        Escenario,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="actuaciones",
    )

    fecha_hora = models.DateTimeField()
    duracion = models.DurationField(help_text="Formato: HH:MM:SS")
    cache_pactado = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    cancelada = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = "Actuaciones"

    def __str__(self):
        return f"{self.artista} en {self.festival}"

class Asistente(models.Model):
    nombre = models.CharField(max_length=50)
    apellidos = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    fecha_nacimiento = models.DateField()
    telefono = models.CharField(max_length=15, blank=True)

    artistas_favoritos = models.ManyToManyField(
        Artista,
        related_name="seguidores",
        blank=True,
    )
    
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="asistente",
    )
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        editable=False,
        related_name="+",
    )
    def __str__(self):
        return f"{self.nombre} {self.apellidos}"
    
class CarnetAsistente(models.Model):
    asistente = models.OneToOneField(
        Asistente,
        on_delete=models.CASCADE,
        related_name="carnet",
    )
    codigo = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    fecha_emision = models.DateTimeField(auto_now_add=True)
    puntos = models.PositiveIntegerField(default=0)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f"Carnet de {self.asistente}"
 
class Entrada(models.Model):
    TIPOS = [
        ("general", "General"),
        ("vip", "VIP"),
        ("abono", "Abono"),
    ]

    tipo = models.CharField(max_length=20, choices=TIPOS, default="general")
    precio = models.DecimalField(max_digits=8, decimal_places=2)
    codigo = models.CharField(max_length=20, unique=True)
    fecha_compra = models.DateTimeField(auto_now_add=True)
    usada = models.BooleanField(default=False)

    asistente = models.ForeignKey(
        Asistente,
        on_delete=models.CASCADE,
        related_name="entradas",
    )
    festival = models.ForeignKey(
        Festival,
        on_delete=models.CASCADE,
        related_name="entradas",
    )
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        editable=False,
        related_name="+",
    )
    def __str__(self):
        return f"Entrada {self.codigo} ({self.tipo})"                

class Organizador(models.Model):
    # Perfil de los usuarios de tipo organizador (los que gestionan festivales).
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="organizador",
    )
    empresa = models.CharField(max_length=100)
    cif = models.CharField(max_length=9, unique=True)
    telefono = models.CharField(max_length=15, blank=True)
    fecha_alta = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.empresa} ({self.usuario.username})"
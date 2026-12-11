import re
from datetime import date
from decimal import Decimal

from django import forms

from .models import Festival, Recinto, Artista, Patrocinador
class FestivalForm(forms.ModelForm):
    # Formulario para crear y editar un festival. Los widgets se indican en
    # la clase Meta y las validaciones en los métodos clean_...() y clean().

    class Meta:
        model = Festival
        fields = [
            'nombre', 'descripcion', 'fecha_inicio', 'fecha_fin',
            'aforo', 'activo', 'cartel', 'recinto', 'patrocinadores',
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={'placeholder': 'Ej.: Festival del Sur'}),
            'descripcion': forms.Textarea(attrs={'rows': 4}),
            'fecha_inicio': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'fecha_fin': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'aforo': forms.NumberInput(attrs={'min': 0, 'step': 100}),
            'activo': forms.CheckboxInput(),
            'cartel': forms.ClearableFileInput(attrs={'accept': 'image/*'}),
            'recinto': forms.Select(),
            'patrocinadores': forms.CheckboxSelectMultiple(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Un recinto solo puede tener un festival (OneToOne): se ofrecen los
        # recintos libres y, al editar, también el recinto del propio festival.
        libres = Recinto.objects.filter(festival__isnull=True)
        if self.instance.pk:
            libres = libres | Recinto.objects.filter(pk=self.instance.recinto_id)
        self.fields['recinto'].queryset = libres.order_by('nombre')

    def clean_nombre(self):
        # Validación 1: el nombre necesita al menos 3 caracteres y no puede
        # estar formado solo por números.
        nombre = self.cleaned_data['nombre'].strip()
        if len(nombre) < 3:
            raise forms.ValidationError('El nombre debe tener al menos 3 caracteres.')
        if nombre.isdigit():
            raise forms.ValidationError('El nombre no puede estar formado solo por números.')
        return nombre

    def clean_aforo(self):
        # Validación 2: el aforo mínimo de un festival es de 100 personas.
        aforo = self.cleaned_data['aforo']
        if aforo < 100:
            raise forms.ValidationError('El aforo debe ser de al menos 100 personas.')
        return aforo

    def clean_patrocinadores(self):
        # Validación 3: un festival no puede tener más de 5 patrocinadores.
        patrocinadores = self.cleaned_data['patrocinadores']
        if patrocinadores.count() > 5:
            raise forms.ValidationError('Un festival no puede tener más de 5 patrocinadores.')
        return patrocinadores

    def clean(self):
        # Validaciones 4 y 5 (entre varios campos): la fecha de fin no puede
        # ser anterior a la de inicio y el aforo no puede superar la
        # capacidad del recinto.
        datos = super().clean()
        inicio = datos.get('fecha_inicio')
        fin = datos.get('fecha_fin')
        aforo = datos.get('aforo')
        recinto = datos.get('recinto')
        if inicio and fin and fin < inicio:
            self.add_error('fecha_fin', 'La fecha de fin no puede ser anterior a la de inicio.')
        if aforo and recinto and aforo > recinto.capacidad:
            self.add_error(
                'aforo',
                f'El aforo no puede superar la capacidad del recinto ({recinto.capacidad}).',
            )
        return datos


class FestivalBuscarForm(forms.Form):
    # Formulario de búsqueda avanzada de festivales (3 campos).
    ESTADOS = [
        ('', 'Todos'),
        ('si', 'Solo activos'),
        ('no', 'Solo inactivos'),
    ]

    nombre = forms.CharField(
        label='Nombre contiene',
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Parte del nombre'}),
    )
    fecha_desde = forms.DateField(
        label='Empiezan desde',
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
    )
    estado = forms.ChoiceField(
        label='Estado',
        required=False,
        choices=ESTADOS,
        widget=forms.Select(),
    )

    def clean_nombre(self):
        # Validación 1: si se escribe algo, debe tener al menos 2 caracteres.
        nombre = self.cleaned_data['nombre'].strip()
        if nombre and len(nombre) < 2:
            raise forms.ValidationError('Escribe al menos 2 caracteres para buscar.')
        return nombre

    def clean_fecha_desde(self):
        # Validación 2: el año debe estar entre 2000 y 2100.
        fecha = self.cleaned_data['fecha_desde']
        if fecha and not 2000 <= fecha.year <= 2100:
            raise forms.ValidationError('Introduce una fecha entre los años 2000 y 2100.')
        return fecha
    


class ArtistaForm(forms.ModelForm):
    # Formulario para crear y editar un artista. Lleva dos archivos: la foto
    # (imagen) y el dossier (PDF). No incluye el perfil ni los festivales,
    # que se gestionan por separado.

    class Meta:
        model = Artista
        fields = [
            'nombre_artistico', 'genero', 'biografia', 'email',
            'popularidad', 'fecha_formacion', 'foto', 'dossier',
        ]
        widgets = {
            'nombre_artistico': forms.TextInput(attrs={'placeholder': 'Nombre artístico'}),
            'genero': forms.RadioSelect(),
            'biografia': forms.Textarea(attrs={'rows': 4}),
            'email': forms.EmailInput(attrs={'placeholder': 'artista@ejemplo.com'}),
            'popularidad': forms.NumberInput(attrs={'min': 0, 'max': 100}),
            'fecha_formacion': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'foto': forms.ClearableFileInput(attrs={'accept': 'image/*'}),
            'dossier': forms.ClearableFileInput(attrs={'accept': 'application/pdf'}),
        }

    def clean_nombre_artistico(self):
        # Validación 1: al menos 2 caracteres y no repetido (sin distinguir
        # mayúsculas de minúsculas) entre los demás artistas.
        nombre = self.cleaned_data['nombre_artistico'].strip()
        if len(nombre) < 2:
            raise forms.ValidationError('El nombre artístico debe tener al menos 2 caracteres.')
        repetidos = Artista.objects.filter(nombre_artistico__iexact=nombre)
        if self.instance.pk:
            repetidos = repetidos.exclude(pk=self.instance.pk)
        if repetidos.exists():
            raise forms.ValidationError('Ya existe un artista con ese nombre artístico.')
        return nombre

    def clean_popularidad(self):
        # Validación 2: la popularidad es un número entre 0 y 100.
        popularidad = self.cleaned_data['popularidad']
        if not 0 <= popularidad <= 100:
            raise forms.ValidationError('La popularidad debe estar entre 0 y 100.')
        return popularidad

    def clean_email(self):
        # Validación 3: el email, si se escribe, se guarda en minúsculas y no
        # puede estar ya asignado a otro artista.
        email = self.cleaned_data['email'].strip().lower()
        if email:
            repetidos = Artista.objects.filter(email__iexact=email)
            if self.instance.pk:
                repetidos = repetidos.exclude(pk=self.instance.pk)
            if repetidos.exists():
                raise forms.ValidationError('Ese email ya pertenece a otro artista.')
        return email

    def clean_fecha_formacion(self):
        # Validación 4: la fecha de formación no puede ser futura.
        fecha = self.cleaned_data['fecha_formacion']
        if fecha and fecha > date.today():
            raise forms.ValidationError('La fecha de formación no puede ser futura.')
        return fecha


class ArtistaBuscarForm(forms.Form):
    # Formulario de búsqueda avanzada de artistas (3 campos).
    GENEROS = [('', 'Todos los géneros')] + Artista.GENEROS

    nombre = forms.CharField(
        label='Nombre contiene',
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Parte del nombre'}),
    )
    genero = forms.ChoiceField(
        label='Género',
        required=False,
        choices=GENEROS,
        widget=forms.Select(),
    )
    popularidad_minima = forms.IntegerField(
        label='Popularidad mínima',
        required=False,
        widget=forms.NumberInput(attrs={'min': 0, 'max': 100, 'placeholder': '0 a 100'}),
    )

    def clean_nombre(self):
        # Validación 1: si se escribe algo, debe tener al menos 2 caracteres.
        nombre = self.cleaned_data['nombre'].strip()
        if nombre and len(nombre) < 2:
            raise forms.ValidationError('Escribe al menos 2 caracteres para buscar.')
        return nombre

    def clean_popularidad_minima(self):
        # Validación 2: la popularidad mínima debe estar entre 0 y 100.
        minima = self.cleaned_data['popularidad_minima']
        if minima is not None and not 0 <= minima <= 100:
            raise forms.ValidationError('La popularidad mínima debe estar entre 0 y 100.')
        return minima
    
    

class PatrocinadorForm(forms.ModelForm):
    # Formulario para crear y editar un patrocinador. Lleva el logotipo, que
    # es una imagen.

    class Meta:
        model = Patrocinador
        fields = ['nombre', 'cif', 'aportacion', 'sector', 'web', 'logo']
        widgets = {
            'nombre': forms.TextInput(attrs={'placeholder': 'Nombre de la empresa'}),
            'cif': forms.TextInput(attrs={'placeholder': 'A12345678', 'maxlength': 9}),
            'aportacion': forms.NumberInput(attrs={'min': 0, 'step': '0.01'}),
            'sector': forms.TextInput(attrs={'placeholder': 'Ej.: Bebidas'}),
            'web': forms.URLInput(attrs={'placeholder': 'https://www.ejemplo.com'}),
            'logo': forms.ClearableFileInput(attrs={'accept': 'image/*'}),
        }

    def clean_nombre(self):
        # Validación 1: el nombre necesita al menos 2 caracteres.
        nombre = self.cleaned_data['nombre'].strip()
        if len(nombre) < 2:
            raise forms.ValidationError('El nombre debe tener al menos 2 caracteres.')
        return nombre

    def clean_cif(self):
        # Validación 2: el CIF se pasa a mayúsculas, debe tener el formato
        # letra + 7 números + un número o letra de control, y no puede estar
        # repetido en otro patrocinador.
        cif = self.cleaned_data['cif'].strip().upper()
        if not re.fullmatch(r'[A-Z][0-9]{7}[0-9A-J]', cif):
            raise forms.ValidationError(
                'El CIF debe tener una letra, 7 números y un número o letra final (ej.: A1234567B).'
            )
        repetidos = Patrocinador.objects.filter(cif__iexact=cif)
        if self.instance.pk:
            repetidos = repetidos.exclude(pk=self.instance.pk)
        if repetidos.exists():
            raise forms.ValidationError('Ya existe un patrocinador con ese CIF.')
        return cif

    def clean_aportacion(self):
        # Validación 3: la aportación debe ser mayor que 0 y no superar
        # 1.000.000 de euros.
        aportacion = self.cleaned_data['aportacion']
        if aportacion <= 0:
            raise forms.ValidationError('La aportación debe ser mayor que 0.')
        if aportacion > Decimal('1000000'):
            raise forms.ValidationError('La aportación no puede superar 1.000.000 de euros.')
        return aportacion

    def clean_sector(self):
        # Validación 4: el sector es opcional, pero si se escribe necesita al
        # menos 3 caracteres.
        sector = self.cleaned_data['sector'].strip()
        if sector and len(sector) < 3:
            raise forms.ValidationError('El sector debe tener al menos 3 caracteres.')
        return sector


class PatrocinadorBuscarForm(forms.Form):
    # Formulario de búsqueda avanzada de patrocinadores (3 campos).
    nombre = forms.CharField(
        label='Nombre contiene',
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Parte del nombre'}),
    )
    sector = forms.CharField(
        label='Sector contiene',
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Parte del sector'}),
    )
    aportacion_minima = forms.DecimalField(
        label='Aportación mínima (€)',
        required=False,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'min': 0, 'step': '0.01', 'placeholder': 'Ej.: 5000'}),
    )

    def clean_nombre(self):
        # Validación 1: si se escribe algo, debe tener al menos 2 caracteres.
        nombre = self.cleaned_data['nombre'].strip()
        if nombre and len(nombre) < 2:
            raise forms.ValidationError('Escribe al menos 2 caracteres para buscar por nombre.')
        return nombre

    def clean_aportacion_minima(self):
        # Validación 2: la aportación mínima no puede ser negativa.
        minima = self.cleaned_data['aportacion_minima']
        if minima is not None and minima < 0:
            raise forms.ValidationError('La aportación mínima no puede ser negativa.')
        return minima
import re
from datetime import date
from decimal import Decimal

from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.models import User, Group
from django.contrib.auth.password_validation import validate_password
from django.core.management import call_command
from django.db import transaction

from .models import (
    Festival, Recinto, Artista, Patrocinador, Asistente, Escenario, Entrada, Organizador,
)
from .permisos import (
    es_asistente, festivales_visibles, patrocinadores_visibles, asistentes_para_entrada,
)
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

    def __init__(self, *args, usuario=None, **kwargs):
        super().__init__(*args, **kwargs)
        # Un recinto solo puede tener un festival (OneToOne): se ofrecen los
        # recintos libres y, al editar, también el recinto del propio festival.
        libres = Recinto.objects.filter(festival__isnull=True)
        if self.instance.pk:
            libres = libres | Recinto.objects.filter(pk=self.instance.recinto_id)
        self.fields['recinto'].queryset = libres.order_by('nombre')
        # Patrocinadores (ManyToMany): un organizador solo puede elegir los que
        # ha creado el (y, al editar, los que el festival ya tiene).
        patrocinadores = Patrocinador.objects.all()
        if usuario is not None:
            patrocinadores = patrocinadores_visibles(usuario)
        if self.instance.pk:
            ids = list(patrocinadores.values_list('pk', flat=True))
            ids += list(self.instance.patrocinadores.values_list('pk', flat=True))
            patrocinadores = Patrocinador.objects.filter(pk__in=ids)
        self.fields['patrocinadores'].queryset = patrocinadores.order_by('nombre')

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
    

class AsistenteForm(forms.ModelForm):
    # Formulario para crear y editar un asistente. La fecha de nacimiento se
    # elige con tres desplegables (día, mes y año). No incluye los artistas
    # favoritos ni el carnet.
    EDAD_MINIMA = 16
    SOLO_LETRAS = r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ' -]+"

    class Meta:
        model = Asistente
        fields = ['nombre', 'apellidos', 'email', 'fecha_nacimiento', 'telefono']
        widgets = {
            'nombre': forms.TextInput(attrs={'placeholder': 'Nombre'}),
            'apellidos': forms.TextInput(attrs={'placeholder': 'Apellidos'}),
            'email': forms.EmailInput(attrs={'placeholder': 'nombre@ejemplo.com'}),
            'fecha_nacimiento': forms.SelectDateWidget(
                years=range(date.today().year, date.today().year - 101, -1),
                empty_label=('Año', 'Mes', 'Día'),
            ),
            'telefono': forms.TextInput(attrs={'placeholder': '600123456'}),
        }

    def _validar_nombre_propio(self, valor, minimo, campo):
        # Comprobación común para nombre y apellidos: longitud mínima y solo
        # letras, espacios, guiones y apóstrofos.
        valor = valor.strip()
        if len(valor) < minimo:
            raise forms.ValidationError(f'El {campo} debe tener al menos {minimo} caracteres.')
        if not re.fullmatch(self.SOLO_LETRAS, valor):
            raise forms.ValidationError(f'El {campo} solo puede contener letras, espacios y guiones.')
        return valor

    def clean_nombre(self):
        # Validación 1: al menos 2 caracteres y solo letras.
        return self._validar_nombre_propio(self.cleaned_data['nombre'], 2, 'nombre')

    def clean_apellidos(self):
        # Validación 2: al menos 2 caracteres y solo letras.
        return self._validar_nombre_propio(self.cleaned_data['apellidos'], 2, 'apellido')

    def clean_email(self):
        # Validación 3: el email se guarda en minúsculas y no puede estar ya
        # registrado por otro asistente.
        email = self.cleaned_data['email'].strip().lower()
        repetidos = Asistente.objects.filter(email__iexact=email)
        if self.instance.pk:
            repetidos = repetidos.exclude(pk=self.instance.pk)
        if repetidos.exists():
            raise forms.ValidationError('Ya hay un asistente registrado con ese email.')
        return email

    def clean_fecha_nacimiento(self):
        # Validación 4: la fecha no puede ser futura y el asistente debe tener
        # al menos 16 años.
        nacimiento = self.cleaned_data['fecha_nacimiento']
        hoy = date.today()
        if nacimiento > hoy:
            raise forms.ValidationError('La fecha de nacimiento no puede ser futura.')
        edad = hoy.year - nacimiento.year - ((hoy.month, hoy.day) < (nacimiento.month, nacimiento.day))
        if edad < self.EDAD_MINIMA:
            raise forms.ValidationError(f'El asistente debe tener al menos {self.EDAD_MINIMA} años.')
        return nacimiento

    def clean_telefono(self):
        # Validación 5: el teléfono es opcional; si se escribe, se quitan los
        # espacios y debe tener de 9 a 14 números, con un + opcional delante.
        telefono = self.cleaned_data['telefono'].replace(' ', '')
        if telefono and not re.fullmatch(r'\+?[0-9]{9,14}', telefono):
            raise forms.ValidationError('El teléfono debe tener entre 9 y 14 números (puede empezar por +).')
        return telefono


class AsistenteBuscarForm(forms.Form):
    # Formulario de búsqueda avanzada de asistentes (3 campos).
    nombre = forms.CharField(
        label='Nombre o apellidos contienen',
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Parte del nombre o apellidos'}),
    )
    email = forms.CharField(
        label='Email contiene',
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Parte del email'}),
    )
    nacido_despues = forms.DateField(
        label='Nacidos después del',
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
    )

    def clean_nombre(self):
        # Validación 1: si se escribe algo, debe tener al menos 2 caracteres.
        nombre = self.cleaned_data['nombre'].strip()
        if nombre and len(nombre) < 2:
            raise forms.ValidationError('Escribe al menos 2 caracteres para buscar por nombre.')
        return nombre

    def clean_nacido_despues(self):
        # Validación 2: la fecha debe estar entre 1900 y hoy.
        fecha = self.cleaned_data['nacido_despues']
        if fecha and not date(1900, 1, 1) <= fecha <= date.today():
            raise forms.ValidationError('Introduce una fecha entre 1900 y hoy.')
        return fecha
    

class EscenarioForm(forms.ModelForm):
    # Formulario para crear y editar un escenario. Las reglas que dependen de
    # otros escenarios del mismo festival se comprueban en clean().
    MAX_ESCENARIOS = 6
    MAX_PRINCIPALES = 2

    class Meta:
        model = Escenario
        fields = ['nombre', 'tipo', 'capacidad', 'techado', 'festival']
        widgets = {
            'nombre': forms.TextInput(attrs={'placeholder': 'Ej.: Escenario Giralda'}),
            'tipo': forms.Select(),
            'capacidad': forms.NumberInput(attrs={'min': 50, 'step': 50}),
            'techado': forms.CheckboxInput(),
            'festival': forms.Select(),
        }

    def __init__(self, *args, usuario=None, **kwargs):
        super().__init__(*args, **kwargs)
        # Festival (ManyToOne): un organizador solo puede elegir sus festivales.
        festivales = Festival.objects.all()
        if usuario is not None:
            festivales = festivales_visibles(usuario)
        self.fields['festival'].queryset = festivales.order_by('nombre')

    def clean_nombre(self):
        # Validación 1: el nombre necesita al menos 3 caracteres.
        nombre = self.cleaned_data['nombre'].strip()
        if len(nombre) < 3:
            raise forms.ValidationError('El nombre debe tener al menos 3 caracteres.')
        return nombre

    def clean_capacidad(self):
        # Validación 2: la capacidad debe estar entre 50 y 100.000 personas.
        capacidad = self.cleaned_data['capacidad']
        if not 50 <= capacidad <= 100000:
            raise forms.ValidationError('La capacidad debe estar entre 50 y 100.000 personas.')
        return capacidad

    def clean(self):
        # Validaciones 3, 4 y 5 (comparan con los otros escenarios del mismo
        # festival, sin contar el propio escenario al editar):
        #   - el nombre no puede repetirse dentro del festival,
        #   - un festival no puede tener más de 6 escenarios,
        #   - un festival no puede tener más de 2 escenarios principales.
        datos = super().clean()
        festival = datos.get('festival')
        nombre = datos.get('nombre')
        tipo = datos.get('tipo')
        if not festival:
            return datos
        otros = Escenario.objects.filter(festival=festival)
        if self.instance.pk:
            otros = otros.exclude(pk=self.instance.pk)
        if nombre and otros.filter(nombre__iexact=nombre).exists():
            self.add_error('nombre', 'Ese festival ya tiene un escenario con ese nombre.')
        if otros.count() >= self.MAX_ESCENARIOS:
            self.add_error('festival', f'Un festival no puede tener más de {self.MAX_ESCENARIOS} escenarios.')
        if tipo == 'principal' and otros.filter(tipo='principal').count() >= self.MAX_PRINCIPALES:
            self.add_error('tipo', f'Un festival no puede tener más de {self.MAX_PRINCIPALES} escenarios principales.')
        return datos


class EscenarioBuscarForm(forms.Form):
    # Formulario de búsqueda avanzada de escenarios (3 campos). Los tipos se
    # eligen con una lista de selección múltiple.
    nombre = forms.CharField(
        label='Nombre contiene',
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Parte del nombre'}),
    )
    tipos = forms.MultipleChoiceField(
        label='Tipos (Ctrl + clic para elegir varios)',
        required=False,
        choices=Escenario.TIPOS,
        widget=forms.SelectMultiple(attrs={'size': 3}),
    )
    capacidad_minima = forms.IntegerField(
        label='Capacidad mínima',
        required=False,
        widget=forms.NumberInput(attrs={'min': 0, 'step': 100, 'placeholder': 'Ej.: 5000'}),
    )

    def clean_nombre(self):
        # Validación 1: si se escribe algo, debe tener al menos 2 caracteres.
        nombre = self.cleaned_data['nombre'].strip()
        if nombre and len(nombre) < 2:
            raise forms.ValidationError('Escribe al menos 2 caracteres para buscar por nombre.')
        return nombre

    def clean_capacidad_minima(self):
        # Validación 2: la capacidad mínima no puede ser negativa.
        minima = self.cleaned_data['capacidad_minima']
        if minima is not None and minima < 0:
            raise forms.ValidationError('La capacidad mínima no puede ser negativa.')
        return minima
    

class EntradaForm(forms.ModelForm):
    # Formulario para crear y editar una entrada. La fecha de compra no se
    # incluye porque el modelo la rellena sola (auto_now_add).
    PRECIO_MAXIMO = Decimal('1000')
    MAX_POR_ASISTENTE = 4

    class Meta:
        model = Entrada
        fields = ['codigo', 'tipo', 'precio', 'usada', 'asistente', 'festival']
        widgets = {
            'codigo': forms.TextInput(attrs={'placeholder': 'ENT-12345678', 'maxlength': 20}),
            'tipo': forms.Select(),
            'precio': forms.NumberInput(attrs={'min': 0, 'step': '0.01'}),
            'usada': forms.CheckboxInput(),
            'asistente': forms.Select(),
            'festival': forms.Select(),
        }

    def __init__(self, *args, usuario=None, **kwargs):
        super().__init__(*args, **kwargs)
        # Los desplegables dependen del usuario que ha iniciado sesion:
        #   - asistente: solo puede elegirse a si mismo (sin opcion vacia),
        #   - organizador: solo puede elegir sus festivales.
        asistentes = Asistente.objects.all()
        festivales = Festival.objects.all()
        if usuario is not None:
            asistentes = asistentes_para_entrada(usuario)
            festivales = festivales_visibles(usuario)
            if es_asistente(usuario):
                self.fields['asistente'].empty_label = None
        self.fields['asistente'].queryset = asistentes.order_by('apellidos', 'nombre')
        self.fields['festival'].queryset = festivales.order_by('nombre')

    def clean_codigo(self):
        # Validación 1: el código se pasa a mayúsculas, debe tener el formato
        # ENT- seguido de 4 a 8 números y no puede estar repetido.
        codigo = self.cleaned_data['codigo'].strip().upper()
        if not re.fullmatch(r'ENT-[0-9]{4,8}', codigo):
            raise forms.ValidationError(
                'El código debe ser ENT- seguido de 4 a 8 números (ej.: ENT-1234).'
            )
        repetidas = Entrada.objects.filter(codigo__iexact=codigo)
        if self.instance.pk:
            repetidas = repetidas.exclude(pk=self.instance.pk)
        if repetidas.exists():
            raise forms.ValidationError('Ya existe una entrada con ese código.')
        return codigo

    def clean_precio(self):
        # Validación 2: el precio debe ser mayor que 0 y no superar 1.000 euros.
        precio = self.cleaned_data['precio']
        if precio <= 0:
            raise forms.ValidationError('El precio debe ser mayor que 0.')
        if precio > self.PRECIO_MAXIMO:
            raise forms.ValidationError('El precio no puede superar 1.000 euros.')
        return precio

    def clean_festival(self):
        # Validación 3: no se venden entradas de un festival inactivo. Solo se
        # comprueba si el festival es nuevo o ha cambiado, para poder editar
        # las entradas que ya existían.
        festival = self.cleaned_data['festival']
        if 'festival' in self.changed_data and not festival.activo:
            raise forms.ValidationError('No se pueden vender entradas de un festival inactivo.')
        return festival

    def clean(self):
        # Validaciones 4 y 5 (entre varios campos):
        #   - no se puede marcar como usada si el festival no ha empezado,
        #   - un asistente no puede tener más de 4 entradas del mismo festival.
        datos = super().clean()
        usada = datos.get('usada')
        asistente = datos.get('asistente')
        festival = datos.get('festival')
        if not festival:
            return datos
        cambia = 'usada' in self.changed_data or 'festival' in self.changed_data
        if usada and cambia and festival.fecha_inicio > date.today():
            self.add_error('usada', 'No puede estar usada: el festival todavía no ha empezado.')
        if asistente:
            otras = Entrada.objects.filter(asistente=asistente, festival=festival)
            if self.instance.pk:
                otras = otras.exclude(pk=self.instance.pk)
            if otras.count() >= self.MAX_POR_ASISTENTE:
                self.add_error(
                    'asistente',
                    f'Un asistente no puede tener más de {self.MAX_POR_ASISTENTE} '
                    'entradas del mismo festival.',
                )
        return datos


class EntradaBuscarForm(forms.Form):
    # Formulario de búsqueda avanzada de entradas (3 campos).
    texto = forms.CharField(
        label='Código o asistente contiene',
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Código, nombre o apellidos'}),
    )
    precio_maximo = forms.DecimalField(
        label='Precio máximo (€)',
        required=False,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'min': 0, 'step': '0.01', 'placeholder': 'Ej.: 100'}),
    )
    usada = forms.NullBooleanField(
        label='Usada',
        required=False,
        widget=forms.NullBooleanSelect(),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # NullBooleanSelect muestra "Desconocido / Sí / No": se cambian los textos.
        self.fields['usada'].widget.choices = [
            ('unknown', 'Todas'),
            ('true', 'Solo usadas'),
            ('false', 'Solo sin usar'),
        ]

    def clean_texto(self):
        # Validación 1: si se escribe algo, debe tener al menos 2 caracteres.
        texto = self.cleaned_data['texto'].strip()
        if texto and len(texto) < 2:
            raise forms.ValidationError('Escribe al menos 2 caracteres para buscar.')
        return texto

    def clean_precio_maximo(self):
        # Validación 2: el precio máximo no puede ser negativo.
        maximo = self.cleaned_data['precio_maximo']
        if maximo is not None and maximo < 0:
            raise forms.ValidationError('El precio máximo no puede ser negativo.')
        return maximo
    
    

# ===================== REGISTRO DE USUARIOS =====================

def _grupo(nombre):
    # Devuelve el grupo de permisos con ese nombre. Si todavía no existe
    # (por ejemplo, si no se ha cargado el fixture), ejecuta el comando
    # crear_grupos, que lo crea con sus permisos.
    if not Group.objects.filter(name=nombre).exists():
        call_command('crear_grupos')
    return Group.objects.get(name=nombre)


def _validar_telefono(telefono):
    # Teléfono opcional: se quitan los espacios y debe tener de 9 a 14
    # números, con un + opcional delante.
    telefono = telefono.replace(' ', '')
    if telefono and not re.fullmatch(r'\+?[0-9]{9,14}', telefono):
        raise forms.ValidationError('El teléfono debe tener entre 9 y 14 números (puede empezar por +).')
    return telefono


class RegistroBaseForm(forms.Form):
    # Campos y validaciones comunes a los dos tipos de usuario. Cada tipo
    # añade sus propios campos y define en GRUPO el grupo de permisos que
    # recibirá el usuario.
    GRUPO = None

    username = forms.CharField(
        label='Nombre de usuario',
        max_length=30,
        widget=forms.TextInput(attrs={'placeholder': 'usuario123'}),
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'placeholder': 'nombre@ejemplo.com'}),
    )
    password1 = forms.CharField(
        label='Contraseña',
        widget=forms.PasswordInput(),
        help_text='Mínimo 8 caracteres; no puede ser demasiado común ni solo números.',
    )
    password2 = forms.CharField(
        label='Repite la contraseña',
        widget=forms.PasswordInput(),
    )

    def clean_username(self):
        # Validación 1: al menos 4 caracteres, solo letras, números y . _ -,
        # y no repetido (sin distinguir mayúsculas de minúsculas).
        username = self.cleaned_data['username'].strip()
        if len(username) < 4:
            raise forms.ValidationError('El nombre de usuario debe tener al menos 4 caracteres.')
        if not re.fullmatch(r'[A-Za-z0-9_.-]+', username):
            raise forms.ValidationError('Solo puede contener letras, números y los signos . _ -')
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('Ese nombre de usuario ya está en uso.')
        return username

    def clean_email(self):
        # Validación 2: el email se guarda en minúsculas y no puede estar ya
        # registrado, ni como usuario ni como asistente.
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Ya existe una cuenta con ese email.')
        if Asistente.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Ese email ya está registrado como asistente.')
        return email

    def clean(self):
        # Validación 3: las dos contraseñas coinciden y cumplen los
        # validadores de contraseñas de Django (AUTH_PASSWORD_VALIDATORS).
        datos = super().clean()
        password1 = datos.get('password1')
        password2 = datos.get('password2')
        if password1 and password2 and password1 != password2:
            self.add_error('password2', 'Las contraseñas no coinciden.')
        elif password1:
            usuario_temporal = User(username=datos.get('username', ''), email=datos.get('email', ''))
            try:
                validate_password(password1, usuario_temporal)
            except forms.ValidationError as error:
                self.add_error('password1', error)
        return datos

    def _crear_usuario(self, nombre='', apellidos=''):
        # Crea el usuario con la contraseña cifrada y lo mete en su grupo.
        datos = self.cleaned_data
        usuario = User.objects.create_user(
            username=datos['username'],
            email=datos['email'],
            password=datos['password1'],
            first_name=nombre,
            last_name=apellidos,
        )
        usuario.groups.add(_grupo(self.GRUPO))
        return usuario


class RegistroOrganizadorForm(RegistroBaseForm):
    # Registro de un organizador: además de los datos de acceso, pide los de
    # su empresa.
    GRUPO = 'Organizadores'
    field_order = ['username', 'email', 'empresa', 'cif', 'telefono', 'password1', 'password2']

    empresa = forms.CharField(
        label='Empresa',
        max_length=100,
        widget=forms.TextInput(attrs={'placeholder': 'Nombre de la empresa'}),
    )
    cif = forms.CharField(
        label='CIF',
        max_length=9,
        widget=forms.TextInput(attrs={'placeholder': 'A12345678', 'maxlength': 9}),
    )
    telefono = forms.CharField(
        label='Teléfono',
        required=False,
        widget=forms.TextInput(attrs={'placeholder': '600123456'}),
    )

    def clean_empresa(self):
        # Validación 4: el nombre de la empresa necesita al menos 3 caracteres.
        empresa = self.cleaned_data['empresa'].strip()
        if len(empresa) < 3:
            raise forms.ValidationError('El nombre de la empresa debe tener al menos 3 caracteres.')
        return empresa

    def clean_cif(self):
        # Validación 5: formato de CIF (letra, 7 números y un número o letra
        # final) y no repetido en otro organizador.
        cif = self.cleaned_data['cif'].strip().upper()
        if not re.fullmatch(r'[A-Z][0-9]{7}[0-9A-J]', cif):
            raise forms.ValidationError(
                'El CIF debe tener una letra, 7 números y un número o letra final (ej.: A1234567B).'
            )
        if Organizador.objects.filter(cif__iexact=cif).exists():
            raise forms.ValidationError('Ya hay un organizador registrado con ese CIF.')
        return cif

    def clean_telefono(self):
        # Validación 6: teléfono opcional con formato correcto.
        return _validar_telefono(self.cleaned_data['telefono'])

    @transaction.atomic
    def save(self):
        # Crea el usuario y su perfil de organizador. Con @transaction.atomic,
        # si algo falla no se guarda nada a medias.
        usuario = self._crear_usuario()
        Organizador.objects.create(
            usuario=usuario,
            empresa=self.cleaned_data['empresa'],
            cif=self.cleaned_data['cif'],
            telefono=self.cleaned_data['telefono'],
        )
        return usuario


class RegistroAsistenteForm(RegistroBaseForm):
    # Registro de un asistente: además de los datos de acceso, pide sus datos
    # personales.
    GRUPO = 'Asistentes'
    EDAD_MINIMA = 16
    SOLO_LETRAS = r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ' -]+"
    field_order = [
        'username', 'email', 'nombre', 'apellidos', 'fecha_nacimiento',
        'telefono', 'password1', 'password2',
    ]

    nombre = forms.CharField(
        label='Nombre',
        max_length=50,
        widget=forms.TextInput(attrs={'placeholder': 'Nombre'}),
    )
    apellidos = forms.CharField(
        label='Apellidos',
        max_length=100,
        widget=forms.TextInput(attrs={'placeholder': 'Apellidos'}),
    )
    fecha_nacimiento = forms.DateField(
        label='Fecha de nacimiento',
        widget=forms.SelectDateWidget(
            years=range(date.today().year, date.today().year - 101, -1),
            empty_label=('Año', 'Mes', 'Día'),
        ),
    )
    telefono = forms.CharField(
        label='Teléfono',
        required=False,
        widget=forms.TextInput(attrs={'placeholder': '600123456'}),
    )

    def _validar_nombre_propio(self, valor, campo):
        valor = valor.strip()
        if len(valor) < 2:
            raise forms.ValidationError(f'El {campo} debe tener al menos 2 caracteres.')
        if not re.fullmatch(self.SOLO_LETRAS, valor):
            raise forms.ValidationError(f'El {campo} solo puede contener letras, espacios y guiones.')
        return valor

    def clean_nombre(self):
        # Validación 4: al menos 2 caracteres y solo letras.
        return self._validar_nombre_propio(self.cleaned_data['nombre'], 'nombre')

    def clean_apellidos(self):
        # Validación 5: al menos 2 caracteres y solo letras.
        return self._validar_nombre_propio(self.cleaned_data['apellidos'], 'apellido')

    def clean_fecha_nacimiento(self):
        # Validación 6: no puede ser futura y debe tener al menos 16 años.
        nacimiento = self.cleaned_data['fecha_nacimiento']
        hoy = date.today()
        if nacimiento > hoy:
            raise forms.ValidationError('La fecha de nacimiento no puede ser futura.')
        edad = hoy.year - nacimiento.year - ((hoy.month, hoy.day) < (nacimiento.month, nacimiento.day))
        if edad < self.EDAD_MINIMA:
            raise forms.ValidationError(f'Debes tener al menos {self.EDAD_MINIMA} años para registrarte.')
        return nacimiento

    def clean_telefono(self):
        # Validación 7: teléfono opcional con formato correcto.
        return _validar_telefono(self.cleaned_data['telefono'])

    @transaction.atomic
    def save(self):
        # Crea el usuario y su registro de asistente, enlazados entre sí.
        usuario = self._crear_usuario(
            nombre=self.cleaned_data['nombre'],
            apellidos=self.cleaned_data['apellidos'],
        )
        Asistente.objects.create(
            usuario=usuario,
            creado_por=usuario,
            nombre=self.cleaned_data['nombre'],
            apellidos=self.cleaned_data['apellidos'],
            email=self.cleaned_data['email'],
            fecha_nacimiento=self.cleaned_data['fecha_nacimiento'],
            telefono=self.cleaned_data['telefono'],
        )
        return usuario
    

class LoginForm(forms.Form):
    # Formulario de inicio de sesión. La comprobación de usuario y contraseña
    # se hace en clean(), con authenticate().
    username = forms.CharField(
        label='Nombre de usuario',
        widget=forms.TextInput(attrs={'autofocus': True}),
    )
    password = forms.CharField(
        label='Contraseña',
        widget=forms.PasswordInput(),
    )

    def clean_username(self):
        # Validación 1: el nombre de usuario no puede tener espacios.
        username = self.cleaned_data['username'].strip()
        if ' ' in username:
            raise forms.ValidationError('El nombre de usuario no puede contener espacios.')
        return username

    def clean(self):
        # Validación 2: el usuario existe, está activo y la contraseña es
        # correcta. authenticate() devuelve el usuario o None. El mensaje es
        # el mismo en todos los casos para no revelar si el usuario existe.
        datos = super().clean()
        username = datos.get('username')
        password = datos.get('password')
        if username and password:
            self.usuario = authenticate(username=username, password=password)
            if self.usuario is None:
                raise forms.ValidationError('Usuario o contraseña incorrectos.')
        return datos
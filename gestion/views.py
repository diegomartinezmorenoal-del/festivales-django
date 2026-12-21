from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.http import Http404
from django.db.models import Prefetch, Q, Count, Sum, Avg, Max, Min
from django.shortcuts import render, redirect, get_object_or_404
from .permisos import (
    comprobar_propietario, festivales_visibles, artistas_visibles, patrocinadores_visibles,
    escenarios_visibles, entradas_visibles, asistentes_visibles,
)
from .models import Festival, Actuacion, Entrada, Artista, Asistente, Patrocinador, Escenario
from .forms import (
    FestivalForm, FestivalBuscarForm,
    ArtistaForm, ArtistaBuscarForm,
    PatrocinadorForm, PatrocinadorBuscarForm,
    AsistenteForm, AsistenteBuscarForm,
    EscenarioForm, EscenarioBuscarForm,
    EntradaForm, EntradaBuscarForm,
)

def guardar_con_creador(formulario, usuario):
    # Guarda el formulario anotando en el registro el usuario que lo crea.
    # commit=False devuelve el objeto sin guardarlo para poder rellenar
    # creado_por; después se guarda y se guardan las relaciones ManyToMany.
    objeto = formulario.save(commit=False)
    objeto.creado_por = usuario
    objeto.save()
    formulario.save_m2m()
    return objeto
def index(request):
    # Vista principal
    return render(request, 'gestion/index.html')

@login_required
@permission_required('gestion.view_festival', raise_exception=True)
def lista_festivales(request):
     # SQL equivalente (Django lanza 3 consultas en total):
    #   -- 1) Festivales con su recinto (JOIN por la OneToOne)
    #   SELECT f.*, r.*
    #   FROM gestion_festival f
    #   INNER JOIN gestion_recinto r ON f.recinto_id = r.id
    #   ORDER BY f.fecha_inicio ASC;
    #
    #   -- 2) Patrocinadores de esos festivales (tabla intermedia automática)
    #   SELECT p.*, fp.festival_id
    #   FROM gestion_patrocinador p
    #   INNER JOIN gestion_festival_patrocinadores fp ON p.id = fp.patrocinador_id
    #   WHERE fp.festival_id IN (1, 2, 3, ...);
    #
    #   -- 3) Escenarios de esos festivales (relación reversa)
    #   SELECT e.*
    #   FROM gestion_escenario e
    #   WHERE e.festival_id IN (1, 2, 3, ...);
    festivales = (
        Festival.objects
        .select_related('recinto')
        .prefetch_related('patrocinadores', 'escenarios')
        .order_by('fecha_inicio')
    )
    return render(request, 'gestion/lista_festivales.html', {'festivales': festivales})

@login_required
@permission_required('gestion.view_festival', raise_exception=True)
def detalle_festival(request, id):
    # Muestra un festival concreto (id entero recibido por la URL) con todos
    # sus datos relacionados: recinto (OneToOne), patrocinadores (ManyToMany),
    # escenarios (ManyToOne reversa), actuaciones con su artista y escenario
    # (ManyToMany con tabla intermedia Actuacion) y entradas con su asistente
    # (ManyToOne). Si el festival no existe, devuelve un error 404.
  
    #  -- 1) El festival con su recinto
    #   SELECT f.*, r.*
    #   FROM gestion_festival f
    #   INNER JOIN gestion_recinto r ON f.recinto_id = r.id
    #   WHERE f.id = <id>;
    #
    #   -- 2) Patrocinadores y 3) escenarios del festival (prefetch_related)
    #   SELECT p.* FROM gestion_patrocinador p
    #   INNER JOIN gestion_festival_patrocinadores fp ON p.id = fp.patrocinador_id
    #   WHERE fp.festival_id = <id>;
    #   SELECT e.* FROM gestion_escenario e WHERE e.festival_id = <id>;
    #
    #   -- 4) Actuaciones del festival con su artista y su escenario
    #   SELECT a.*, ar.*, e.*
    #   FROM gestion_actuacion a
    #   INNER JOIN gestion_artista ar ON a.artista_id = ar.id
    #   LEFT JOIN gestion_escenario e ON a.escenario_id = e.id
    #   WHERE a.festival_id = <id>
    #   ORDER BY a.fecha_hora ASC;
    #
    #   -- 5) Entradas del festival con su asistente
    #   SELECT en.*, asi.*
    #   FROM gestion_entrada en
    #   INNER JOIN gestion_asistente asi ON en.asistente_id = asi.id
    #   WHERE en.festival_id = <id>
    #   ORDER BY en.fecha_compra ASC;
    festival = get_object_or_404(
        Festival.objects
        .select_related('recinto')
        .prefetch_related('patrocinadores', 'escenarios'),
        id=id,
    )
    actuaciones = (
        Actuacion.objects
        .select_related('artista', 'escenario')
        .filter(festival=festival)
        .order_by('fecha_hora')
    )
    entradas = (
        entradas_visibles(request.user)
        .select_related('asistente')
        .filter(festival=festival)
        .order_by('fecha_compra')
    )
    contexto = {
        'festival': festival,
        'actuaciones': actuaciones,
        'entradas': entradas,
    }
    return render(request, 'gestion/detalle_festival.html', contexto)

@login_required
@permission_required('gestion.view_artista', raise_exception=True)
def artistas_por_genero(request, genero):
    # Lista los artistas de un género musical (parámetro str de la URL) cuya
    # popularidad sea al menos 40 (filtro con AND), ordenados de más a menos
    # populares. Muestra su perfil (OneToOne), sus actuaciones con festival y
    # escenario (ManyToMany con tabla intermedia Actuacion) y los asistentes
    # que lo tienen como favorito (ManyToMany reversa). Si el género no
    # existe, devuelve un error 404.
    #
# SQL equivalente (3 consultas):
    #   -- 1) Artistas del género con popularidad >= 40 y su perfil
    #   SELECT a.*, p.*
    #   FROM gestion_artista a
    #   LEFT JOIN gestion_perfilartista p ON p.artista_id = a.id
    #   WHERE a.genero = '<genero>' AND a.popularidad >= 40
    #   ORDER BY a.popularidad DESC;
    #
    #   -- 2) Actuaciones de esos artistas con su festival y su escenario
    #   SELECT ac.*, f.*, e.*
    #   FROM gestion_actuacion ac
    #   INNER JOIN gestion_festival f ON ac.festival_id = f.id
    #   LEFT JOIN gestion_escenario e ON ac.escenario_id = e.id
    #   WHERE ac.artista_id IN (1, 2, 3, ...)
    #   ORDER BY ac.fecha_hora ASC;
    #
    #   -- 3) Asistentes que tienen a esos artistas como favoritos
    #   SELECT asi.*, af.artista_id
    #   FROM gestion_asistente asi
    #   INNER JOIN gestion_asistente_artistas_favoritos af ON asi.id = af.asistente_id
    #   WHERE af.artista_id IN (1, 2, 3, ...);

    generos_validos = dict(Artista.GENEROS)
    if genero not in generos_validos:
        raise Http404("Género no válido")

    artistas = (
        Artista.objects
        .select_related('perfil')
        .prefetch_related(
            Prefetch(
                'actuacion_set',
                queryset=Actuacion.objects
                .select_related('festival', 'escenario')
                .order_by('fecha_hora'),
            ),
            'seguidores',
        )
        .filter(genero=genero, popularidad__gte=40)
        .order_by('-popularidad')
    )
    contexto = {
        'artistas': artistas,
        'genero': generos_validos[genero],
    }
    return render(request, 'gestion/artistas_por_genero.html', contexto)


@login_required
@permission_required('gestion.view_entrada', raise_exception=True)
def entradas_festival(request, id, tipo):
    # Lista las entradas de un tipo concreto (general, vip o abono) vendidas
    # para un festival. Recibe dos parámetros por la URL: el id del festival
    # (entero) y el tipo de entrada (texto). Filtra con AND por festival y
    # tipo, y las ordena de más a menos caras. Para cada entrada muestra al
    # asistente (ManyToOne), su carnet (OneToOne reversa) y sus artistas
    # favoritos (ManyToMany). Si el festival o el tipo no existen, devuelve
    # un error 404.
    #
    # SQL equivalente (3 consultas):
    #   -- 1) El festival con su recinto
    #   SELECT f.*, r.*
    #   FROM gestion_festival f
    #   INNER JOIN gestion_recinto r ON f.recinto_id = r.id
    #   WHERE f.id = <id>;
    #
    #   -- 2) Entradas del tipo pedido con su asistente y el carnet
    #   SELECT en.*, asi.*, ca.*
    #   FROM gestion_entrada en
    #   INNER JOIN gestion_asistente asi ON en.asistente_id = asi.id
    #   LEFT JOIN gestion_carnetasistente ca ON ca.asistente_id = asi.id
    #   WHERE en.festival_id = <id> AND en.tipo = '<tipo>'
    #   ORDER BY en.precio DESC;
    #
    #   -- 3) Artistas favoritos de esos asistentes
    #   SELECT ar.*, af.asistente_id
    #   FROM gestion_artista ar
    #   INNER JOIN gestion_asistente_artistas_favoritos af ON ar.id = af.artista_id
    #   WHERE af.asistente_id IN (1, 2, 3, ...);
    
    tipos_validos = dict(Entrada.TIPOS)
    if tipo not in tipos_validos:
        raise Http404("Tipo de entrada no válido")

    festival = get_object_or_404(
        Festival.objects.select_related('recinto'),
        id=id,
    )
    entradas = (
        entradas_visibles(request.user)
        .select_related('asistente', 'asistente__carnet')
        .prefetch_related('asistente__artistas_favoritos')
        .filter(festival=festival, tipo=tipo)
        .order_by('-precio')
    )
    contexto = {
        'festival': festival,
        'tipo': tipos_validos[tipo],
        'entradas': entradas,
    }
    return render(request, 'gestion/entradas_festival.html', contexto)

@login_required
@permission_required('gestion.view_festival', raise_exception=True)
def festivales_por_anio(request, anio):
    # Lista los festivales que empiezan O terminan en el año indicado por la
    # URL (4 dígitos, validados con una expresión regular en re_path).
    # Usa un filtro con OR mediante Q y ordena por fecha de inicio. Muestra
    # el recinto (OneToOne), los patrocinadores (ManyToMany), los escenarios
    # (ManyToOne reversa) y las actuaciones con su artista y escenario
    # (ManyToMany con tabla intermedia Actuacion).
    #
    # SQL equivalente (4 consultas):
    #   -- 1) Festivales del año con su recinto (filtro OR)
    #   SELECT f.*, r.*
    #   FROM gestion_festival f
    #   INNER JOIN gestion_recinto r ON f.recinto_id = r.id
    #   WHERE f.fecha_inicio BETWEEN '<anio>-01-01' AND '<anio>-12-31'
    #      OR f.fecha_fin BETWEEN '<anio>-01-01' AND '<anio>-12-31'
    #   ORDER BY f.fecha_inicio ASC;
   #   -- 2) Patrocinadores de esos festivales
    #   SELECT p.*, fp.festival_id
    #   FROM gestion_patrocinador p
    #   INNER JOIN gestion_festival_patrocinadores fp ON p.id = fp.patrocinador_id
    #   WHERE fp.festival_id IN (1, 2, 3, ...);
    #
    #   -- 3) Escenarios de esos festivales
    #   SELECT e.* FROM gestion_escenario e WHERE e.festival_id IN (1, 2, 3, ...);
    #
    #   -- 4) Actuaciones con su artista y su escenario
    #   SELECT ac.*, ar.*, e.*
    #   FROM gestion_actuacion ac
    #   INNER JOIN gestion_artista ar ON ac.artista_id = ar.id
    #   LEFT JOIN gestion_escenario e ON ac.escenario_id = e.id
    #   WHERE ac.festival_id IN (1, 2, 3, ...)
    #   ORDER BY ac.fecha_hora ASC;
    anio = int(anio)
    festivales = (
        Festival.objects
        .select_related('recinto')
        .prefetch_related(
            'patrocinadores',
            'escenarios',
            Prefetch(
                'actuacion_set',
                queryset=Actuacion.objects
                .select_related('artista', 'escenario')
                .order_by('fecha_hora'),
            ),
        )
        .filter(Q(fecha_inicio__year=anio) | Q(fecha_fin__year=anio))
        .order_by('fecha_inicio')
    )
    contexto = {
        'festivales': festivales,
        'anio': anio,
    }
    return render(request, 'gestion/festivales_por_anio.html', contexto)

@login_required
@permission_required('gestion.view_artista', raise_exception=True)
def top_artistas(request):
    # Muestra los 5 artistas más populares. Los ordena de mayor a menor
    # popularidad (desempatando por nombre) y limita el resultado a 5.
    # Para cada uno muestra su perfil (OneToOne), sus actuaciones con
    # festival y escenario (ManyToMany con tabla intermedia Actuacion) y
    # los asistentes que lo siguen (ManyToMany reversa).
    #
     #   -- 1) Top 5 artistas con su perfil (ORDER BY + LIMIT)
    #   SELECT a.*, p.*
    #   FROM gestion_artista a
    #   LEFT JOIN gestion_perfilartista p ON p.artista_id = a.id
    #   ORDER BY a.popularidad DESC, a.nombre_artistico ASC
    #   LIMIT 5;
    #
    #   -- 2) Actuaciones de esos artistas con su festival y su escenario
    #   SELECT ac.*, f.*, e.*
    #   FROM gestion_actuacion ac
    #   INNER JOIN gestion_festival f ON ac.festival_id = f.id
    #   LEFT JOIN gestion_escenario e ON ac.escenario_id = e.id
    #   WHERE ac.artista_id IN (1, 2, 3, 4, 5)
    #   ORDER BY ac.fecha_hora ASC;
    #
    #   -- 3) Asistentes que siguen a esos artistas
    #   SELECT asi.*, af.artista_id
    #   FROM gestion_asistente asi
    #   INNER JOIN gestion_asistente_artistas_favoritos af ON asi.id = af.asistente_id
    #   WHERE af.artista_id IN (1, 2, 3, 4, 5);
    artistas = (
        Artista.objects
        .select_related('perfil')
        .prefetch_related(
            Prefetch(
                'actuacion_set',
                queryset=Actuacion.objects
                .select_related('festival', 'escenario')
                .order_by('fecha_hora'),
            ),
            'seguidores',
        )
        .order_by('-popularidad', 'nombre_artistico')[:5]
    )
    return render(request, 'gestion/top_artistas.html', {'artistas': artistas})

@login_required
@permission_required('gestion.view_entrada', raise_exception=True)
def estadisticas_entradas(request):
    # Muestra estadísticas globales de las entradas vendidas calculadas con
    # aggregate: número total, número de entradas usadas, recaudación, precio
    # medio, máximo y mínimo. Además lista las 5 entradas más caras con su
    # asistente y su carnet (ManyToOne y OneToOne reversa) y su festival con
    # el recinto (ManyToOne y OneToOne).
    #
   # SQL equivalente (2 consultas):
    #   -- 1) Cálculos agregados sobre toda la tabla
    #   SELECT COUNT(id)             AS total_entradas,
    #          COUNT(CASE WHEN usada = 1 THEN id END) AS entradas_usadas,
    #          SUM(precio)           AS recaudacion,
    #          AVG(precio)           AS precio_medio,
    #          MAX(precio)           AS precio_maximo,
    #          MIN(precio)           AS precio_minimo
    #   FROM gestion_entrada;
    #
    #   -- 2) Las 5 entradas más caras con asistente, carnet, festival y recinto
    #   SELECT en.*, asi.*, ca.*, f.*, r.*
    #   FROM gestion_entrada en
    #   INNER JOIN gestion_asistente asi ON en.asistente_id = asi.id
    #   LEFT JOIN gestion_carnetasistente ca ON ca.asistente_id = asi.id
    #   INNER JOIN gestion_festival f ON en.festival_id = f.id
    #   INNER JOIN gestion_recinto r ON f.recinto_id = r.id
    #   ORDER BY en.precio DESC
    #   LIMIT 5;
    estadisticas = entradas_visibles(request.user).aggregate(
        total_entradas=Count('id'),
        entradas_usadas=Count('id', filter=Q(usada=True)),
        recaudacion=Sum('precio'),
        precio_medio=Avg('precio'),
        precio_maximo=Max('precio'),
        precio_minimo=Min('precio'),
    )
    mas_caras = (
        entradas_visibles(request.user)
        .select_related('asistente', 'asistente__carnet', 'festival', 'festival__recinto')
        .order_by('-precio')[:5]
    )
    contexto = {
        'estadisticas': estadisticas,
        'mas_caras': mas_caras,
    }
    return render(request, 'gestion/estadisticas_entradas.html', contexto)
@login_required
@permission_required('gestion.view_escenario', raise_exception=True)
def actuaciones_sin_escenario(request):
    # Lista las actuaciones que todavía no tienen escenario asignado, es decir,
    # las filas de la tabla intermedia Actuacion cuyo campo escenario es NULL.
    # Las ordena por fecha. Para cada una muestra el artista con su perfil
    # (OneToOne), los asistentes que siguen al artista (ManyToMany), y el
    # festival con su recinto (OneToOne) y los escenarios que tiene
    # disponibles (relación reversa de Escenario -> Festival).
    #
 # SQL equivalente (3 consultas):
    #   -- 1) Actuaciones sin escenario con artista, perfil, festival y recinto
    #   SELECT ac.*, ar.*, p.*, f.*, r.*
    #   FROM gestion_actuacion ac
    #   INNER JOIN gestion_artista ar ON ac.artista_id = ar.id
    #   LEFT JOIN gestion_perfilartista p ON p.artista_id = ar.id
    #   INNER JOIN gestion_festival f ON ac.festival_id = f.id
    #   INNER JOIN gestion_recinto r ON f.recinto_id = r.id
    #   WHERE ac.escenario_id IS NULL
    #   ORDER BY ac.fecha_hora ASC;
    #
    #   -- 2) Asistentes que siguen a esos artistas
    #   SELECT asi.*, af.artista_id
    #   FROM gestion_asistente asi
    #   INNER JOIN gestion_asistente_artistas_favoritos af ON asi.id = af.asistente_id
    #   WHERE af.artista_id IN (1, 2, 3, ...);
    #
    #   -- 3) Escenarios de los festivales implicados
    #   SELECT e.* FROM gestion_escenario e WHERE e.festival_id IN (1, 2, 3, ...);
    actuaciones = (
        Actuacion.objects
        .select_related('artista', 'artista__perfil', 'festival', 'festival__recinto')
        .prefetch_related('artista__seguidores', 'festival__escenarios')
        .filter(escenario__isnull=True)
        .order_by('fecha_hora')
    )
    return render(request, 'gestion/actuaciones_sin_escenario.html', {'actuaciones': actuaciones})

@login_required
@permission_required('gestion.view_asistente', raise_exception=True)
def lista_asistentes(request):
    # Lista todos los asistentes ordenados por apellidos y nombre. Para cada
    # uno muestra su carnet (OneToOne), sus artistas favoritos (ManyToMany)
    # y las entradas que ha comprado con el festival de cada una (ManyToOne
    # reversa: Entrada -> Asistente).
    #
   # SQL equivalente (3 consultas):
    #   -- 1) Asistentes con su carnet
    #   SELECT a.*, c.*
    #   FROM gestion_asistente a
    #   LEFT JOIN gestion_carnetasistente c ON c.asistente_id = a.id
    #   ORDER BY a.apellidos ASC, a.nombre ASC;
    #
    #   -- 2) Artistas favoritos de esos asistentes (tabla intermedia automática)
    #   SELECT ar.*, af.asistente_id
    #   FROM gestion_artista ar
    #   INNER JOIN gestion_asistente_artistas_favoritos af ON ar.id = af.artista_id
    #   WHERE af.asistente_id IN (1, 2, 3, ...);
    #
    #   -- 3) Entradas de esos asistentes con su festival
    #   SELECT en.*, f.*
    #   FROM gestion_entrada en
    #   INNER JOIN gestion_festival f ON en.festival_id = f.id
    #   WHERE en.asistente_id IN (1, 2, 3, ...)
    #   ORDER BY en.fecha_compra ASC;
    asistentes = (
        asistentes_visibles(request.user)
        .select_related('carnet')
        .prefetch_related(
            'artistas_favoritos',
            Prefetch(
                'entradas',
                queryset=entradas_visibles(request.user)
                .select_related('festival')
                .order_by('fecha_compra'),
            ),
        )
        .order_by('apellidos', 'nombre')
    )
    return render(request, 'gestion/lista_asistentes.html', {'asistentes': asistentes})

def error_400(request, exception):
    # Vista de error 400 (petición incorrecta): muestra la plantilla
    # personalizada devolviendo el código de estado 400
    return render(request, 'gestion/errores/400.html', status=400)


def error_403(request, exception):
    # Vista de error 403 (acceso prohibido): muestra la plantilla
    # personalizada devolviendo el código de estado 403
    return render(request, 'gestion/errores/403.html', status=403)


def error_404(request, exception):
    # Vista de error 404 (página no encontrada): muestra la plantilla
    # personalizada devolviendo el código de estado 404
    return render(request, 'gestion/errores/404.html', status=404)


def error_500(request):
    # Vista de error 500 (error interno del servidor): muestra la plantilla
    # personalizada devolviendo el código de estado 500
    return render(request, 'gestion/errores/500.html', status=500)

from django.core.exceptions import PermissionDenied, SuspiciousOperation




# ===================== CRUD DE FESTIVALES =====================

@login_required
@permission_required('gestion.view_festival', raise_exception=True)
def festival_listar(request):
    # Lista los festivales con búsqueda avanzada por tres campos: nombre
    # (contiene), fecha de inicio (desde) y estado (activo o no). Los filtros
    # se combinan con AND y solo se aplican los que se rellenan. Muestra el
    # recinto (OneToOne) y los patrocinadores (ManyToMany).
    #
    # SQL equivalente (2 consultas):
    #   -- 1) Festivales filtrados con su recinto
    #   SELECT f.*, r.*
    #   FROM gestion_festival f
    #   INNER JOIN gestion_recinto r ON f.recinto_id = r.id
    #   WHERE f.nombre LIKE '%<nombre>%'
    #     AND f.fecha_inicio >= '<fecha_desde>'
    #     AND f.activo = <1 o 0>
    #   ORDER BY f.fecha_inicio DESC;
    #
    #   -- 2) Patrocinadores de esos festivales (prefetch_related)
    #   SELECT fp.festival_id, p.*
    #   FROM gestion_patrocinador p
    #   INNER JOIN gestion_festival_patrocinadores fp ON p.id = fp.patrocinador_id
    #   WHERE fp.festival_id IN (<ids de los festivales>);
    formulario = FestivalBuscarForm(request.GET or None)
    festivales = (
        festivales_visibles(request.user)
        .select_related('recinto')
        .prefetch_related('patrocinadores')
        .order_by('-fecha_inicio')
    )
    if formulario.is_valid():
        nombre = formulario.cleaned_data['nombre']
        fecha_desde = formulario.cleaned_data['fecha_desde']
        estado = formulario.cleaned_data['estado']
        if nombre:
            festivales = festivales.filter(nombre__icontains=nombre)
        if fecha_desde:
            festivales = festivales.filter(fecha_inicio__gte=fecha_desde)
        if estado:
            festivales = festivales.filter(activo=(estado == 'si'))
    contexto = {'formulario': formulario, 'festivales': festivales}
    return render(request, 'gestion/crud/festival_lista.html', contexto)


@login_required
@permission_required('gestion.add_festival', raise_exception=True)
def festival_crear(request):
    # Crea un festival. En GET muestra el formulario vacío; en POST valida los
    # datos (y el cartel, que llega en request.FILES), guarda y redirige a la
    # lista con un mensaje. Si hay errores, vuelve a mostrar el formulario con
    # los errores de validación.
    if request.method == 'POST':
        formulario = FestivalForm(request.POST, request.FILES, usuario=request.user)
        if formulario.is_valid():
            festival = guardar_con_creador(formulario, request.user)
            messages.success(request, f'Festival "{festival.nombre}" creado correctamente.')
            return redirect('festival_listar')
    else:
        formulario = FestivalForm(usuario=request.user)
    contexto = {
        'formulario': formulario,
        'titulo': 'Nuevo festival',
        'volver': 'festival_listar',
    }
    return render(request, 'gestion/crud/form.html', contexto)


@login_required
@permission_required('gestion.change_festival', raise_exception=True)
def festival_editar(request, id):
    # Edita un festival existente (id entero recibido por la URL). Funciona
    # igual que crear, pero el formulario se rellena con los datos del
    # festival (instance). Si el festival no existe, devuelve un error 404.
    #
    # SQL equivalente: SELECT * FROM gestion_festival WHERE id = <id>;
    festival = get_object_or_404(Festival, id=id)
    comprobar_propietario(request.user, festival)
    if request.method == 'POST':
        formulario = FestivalForm(request.POST, request.FILES, instance=festival, usuario=request.user)
        if formulario.is_valid():
            formulario.save()
            messages.success(request, f'Festival "{festival.nombre}" actualizado correctamente.')
            return redirect('festival_listar')
    else:
        formulario = FestivalForm(instance=festival, usuario=request.user)
    contexto = {
        'formulario': formulario,
        'titulo': f'Editar festival: {festival.nombre}',
        'volver': 'festival_listar',
    }
    return render(request, 'gestion/crud/form.html', contexto)


@login_required
@permission_required('gestion.delete_festival', raise_exception=True)
def festival_eliminar(request, id):
    # Elimina un festival (id entero recibido por la URL). En GET pide
    # confirmación y avisa de lo que se borrará en cascada (escenarios,
    # actuaciones y entradas del festival); en POST lo elimina y redirige a la
    # lista. Si el festival no existe, devuelve un error 404.
    #
    # SQL equivalente:
    #   SELECT * FROM gestion_festival WHERE id = <id>;
    #   DELETE FROM gestion_festival WHERE id = <id>;
    festival = get_object_or_404(Festival, id=id)
    comprobar_propietario(request.user, festival)
    if request.method == 'POST':
        nombre = festival.nombre
        festival.delete()
        messages.success(request, f'Festival "{nombre}" eliminado correctamente.')
        return redirect('festival_listar')
    aviso = (
        f'Se eliminarán también sus {festival.escenarios.count()} escenario(s), '
        f'{festival.actuacion_set.count()} actuación(es) y '
        f'{festival.entradas.count()} entrada(s).'
    )
    contexto = {
        'objeto': festival,
        'tipo': 'el festival',
        'aviso': aviso,
        'volver': 'festival_listar',
    }
    return render(request, 'gestion/crud/confirmar_eliminar.html', contexto)


# ===================== CRUD DE ARTISTAS =====================

@login_required
@permission_required('gestion.view_artista', raise_exception=True)
def artista_listar(request):
    # Lista los artistas con búsqueda avanzada por tres campos: nombre
    # (contiene), género y popularidad mínima. Los filtros se combinan con AND
    # y solo se aplican los que se rellenan. Para cada artista muestra los
    # festivales en los que actúa (ManyToMany con tabla intermedia Actuacion).
    #
    # SQL equivalente (2 consultas):
    #   -- 1) Artistas filtrados
    #   SELECT ar.*
    #   FROM gestion_artista ar
    #   WHERE ar.nombre_artistico LIKE '%<nombre>%'
    #     AND ar.genero = '<genero>'
    #     AND ar.popularidad >= <popularidad_minima>
    #   ORDER BY ar.popularidad DESC, ar.nombre_artistico ASC;
    #
    #   -- 2) Festivales de esos artistas (prefetch_related)
    #   SELECT ac.artista_id, f.*
    #   FROM gestion_festival f
    #   INNER JOIN gestion_actuacion ac ON f.id = ac.festival_id
    #   WHERE ac.artista_id IN (<ids de los artistas>);
    formulario = ArtistaBuscarForm(request.GET or None)
    artistas = (
        artistas_visibles(request.user)
        .prefetch_related('festivales')
        .order_by('-popularidad', 'nombre_artistico')
    )
    if formulario.is_valid():
        nombre = formulario.cleaned_data['nombre']
        genero = formulario.cleaned_data['genero']
        minima = formulario.cleaned_data['popularidad_minima']
        if nombre:
            artistas = artistas.filter(nombre_artistico__icontains=nombre)
        if genero:
            artistas = artistas.filter(genero=genero)
        if minima is not None:
            artistas = artistas.filter(popularidad__gte=minima)
    contexto = {'formulario': formulario, 'artistas': artistas}
    return render(request, 'gestion/crud/artista_lista.html', contexto)


@login_required
@permission_required('gestion.add_artista', raise_exception=True)
def artista_crear(request):
    # Crea un artista. En GET muestra el formulario vacío; en POST valida los
    # datos y los archivos (foto y dossier llegan en request.FILES), guarda y
    # redirige a la lista con un mensaje. Si hay errores, vuelve a mostrar el
    # formulario con los errores de validación.
    if request.method == 'POST':
        formulario = ArtistaForm(request.POST, request.FILES)
        if formulario.is_valid():
            artista = guardar_con_creador(formulario, request.user)
            messages.success(request, f'Artista "{artista.nombre_artistico}" creado correctamente.')
            return redirect('artista_listar')
    else:
        formulario = ArtistaForm()
    contexto = {
        'formulario': formulario,
        'titulo': 'Nuevo artista',
        'volver': 'artista_listar',
    }
    return render(request, 'gestion/crud/form.html', contexto)


@login_required
@permission_required('gestion.change_artista', raise_exception=True)
def artista_editar(request, id):
    # Edita un artista existente (id entero recibido por la URL). El
    # formulario se rellena con sus datos (instance). Si el artista no existe,
    # devuelve un error 404.
    #
    # SQL equivalente: SELECT * FROM gestion_artista WHERE id = <id>;
    artista = get_object_or_404(Artista, id=id)
    comprobar_propietario(request.user, artista)
    if request.method == 'POST':
        formulario = ArtistaForm(request.POST, request.FILES, instance=artista)
        if formulario.is_valid():
            formulario.save()
            messages.success(request, f'Artista "{artista.nombre_artistico}" actualizado correctamente.')
            return redirect('artista_listar')
    else:
        formulario = ArtistaForm(instance=artista)
    contexto = {
        'formulario': formulario,
        'titulo': f'Editar artista: {artista.nombre_artistico}',
        'volver': 'artista_listar',
    }
    return render(request, 'gestion/crud/form.html', contexto)


@login_required
@permission_required('gestion.delete_artista', raise_exception=True)
def artista_eliminar(request, id):
    # Elimina un artista (id entero recibido por la URL). En GET pide
    # confirmación y avisa de lo que se borrará en cascada (sus actuaciones y
    # su perfil); en POST lo elimina y redirige a la lista. Si el artista no
    # existe, devuelve un error 404.
    #
    # SQL equivalente:
    #   SELECT * FROM gestion_artista WHERE id = <id>;
    #   DELETE FROM gestion_artista WHERE id = <id>;
    artista = get_object_or_404(Artista, id=id)
    comprobar_propietario(request.user, artista)
    if request.method == 'POST':
        nombre = artista.nombre_artistico
        artista.delete()
        messages.success(request, f'Artista "{nombre}" eliminado correctamente.')
        return redirect('artista_listar')
    aviso = (
        f'Se eliminarán también sus {artista.actuacion_set.count()} actuación(es)'
        f'{" y su perfil" if hasattr(artista, "perfil") else ""}.'
    )
    contexto = {
        'objeto': artista,
        'tipo': 'el artista',
        'aviso': aviso,
        'volver': 'artista_listar',
    }
    return render(request, 'gestion/crud/confirmar_eliminar.html', contexto)



# ===================== CRUD DE PATROCINADORES =====================

@login_required
@permission_required('gestion.view_patrocinador', raise_exception=True)
def patrocinador_listar(request):
    # Lista los patrocinadores con búsqueda avanzada por tres campos: nombre
    # (contiene), sector (contiene) y aportación mínima. Los filtros se
    # combinan con AND y solo se aplican los que se rellenan. Para cada
    # patrocinador muestra los festivales que patrocina (ManyToMany).
    #
    # SQL equivalente (2 consultas):
    #   -- 1) Patrocinadores filtrados
    #   SELECT p.*
    #   FROM gestion_patrocinador p
    #   WHERE p.nombre LIKE '%<nombre>%'
    #     AND p.sector LIKE '%<sector>%'
    #     AND p.aportacion >= <aportacion_minima>
    #   ORDER BY p.aportacion DESC, p.nombre ASC;
    #
    #   -- 2) Festivales de esos patrocinadores (prefetch_related)
    #   SELECT fp.patrocinador_id, f.*
    #   FROM gestion_festival f
    #   INNER JOIN gestion_festival_patrocinadores fp ON f.id = fp.festival_id
    #   WHERE fp.patrocinador_id IN (<ids de los patrocinadores>);
    formulario = PatrocinadorBuscarForm(request.GET or None)
    patrocinadores = (
        patrocinadores_visibles(request.user)
        .prefetch_related('festivales')
        .order_by('-aportacion', 'nombre')
    )
    if formulario.is_valid():
        nombre = formulario.cleaned_data['nombre']
        sector = formulario.cleaned_data['sector']
        minima = formulario.cleaned_data['aportacion_minima']
        if nombre:
            patrocinadores = patrocinadores.filter(nombre__icontains=nombre)
        if sector:
            patrocinadores = patrocinadores.filter(sector__icontains=sector)
        if minima is not None:
            patrocinadores = patrocinadores.filter(aportacion__gte=minima)
    contexto = {'formulario': formulario, 'patrocinadores': patrocinadores}
    return render(request, 'gestion/crud/patrocinador_lista.html', contexto)


@login_required
@permission_required('gestion.add_patrocinador', raise_exception=True)
def patrocinador_crear(request):
    # Crea un patrocinador. En GET muestra el formulario vacío; en POST valida
    # los datos y el logotipo (que llega en request.FILES), guarda y redirige
    # a la lista con un mensaje. Si hay errores, vuelve a mostrar el
    # formulario con los errores de validación.
    if request.method == 'POST':
        formulario = PatrocinadorForm(request.POST, request.FILES)
        if formulario.is_valid():
            patrocinador = guardar_con_creador(formulario, request.user)
            messages.success(request, f'Patrocinador "{patrocinador.nombre}" creado correctamente.')
            return redirect('patrocinador_listar')
    else:
        formulario = PatrocinadorForm()
    contexto = {
        'formulario': formulario,
        'titulo': 'Nuevo patrocinador',
        'volver': 'patrocinador_listar',
    }
    return render(request, 'gestion/crud/form.html', contexto)


@login_required
@permission_required('gestion.change_patrocinador', raise_exception=True)
def patrocinador_editar(request, id):
    # Edita un patrocinador existente (id entero recibido por la URL). El
    # formulario se rellena con sus datos (instance). Si el patrocinador no
    # existe, devuelve un error 404.
    #
    # SQL equivalente: SELECT * FROM gestion_patrocinador WHERE id = <id>;
    patrocinador = get_object_or_404(Patrocinador, id=id)
    comprobar_propietario(request.user, patrocinador)
    if request.method == 'POST':
        formulario = PatrocinadorForm(request.POST, request.FILES, instance=patrocinador)
        if formulario.is_valid():
            formulario.save()
            messages.success(request, f'Patrocinador "{patrocinador.nombre}" actualizado correctamente.')
            return redirect('patrocinador_listar')
    else:
        formulario = PatrocinadorForm(instance=patrocinador)
    contexto = {
        'formulario': formulario,
        'titulo': f'Editar patrocinador: {patrocinador.nombre}',
        'volver': 'patrocinador_listar',
    }
    return render(request, 'gestion/crud/form.html', contexto)


@login_required
@permission_required('gestion.delete_patrocinador', raise_exception=True)
def patrocinador_eliminar(request, id):
    # Elimina un patrocinador (id entero recibido por la URL). En GET pide
    # confirmación y avisa de que dejará de patrocinar sus festivales (los
    # festivales no se borran); en POST lo elimina y redirige a la lista. Si
    # el patrocinador no existe, devuelve un error 404.
    #
    # SQL equivalente:
    #   SELECT * FROM gestion_patrocinador WHERE id = <id>;
    #   DELETE FROM gestion_festival_patrocinadores WHERE patrocinador_id = <id>;
    #   DELETE FROM gestion_patrocinador WHERE id = <id>;
    patrocinador = get_object_or_404(Patrocinador, id=id)
    comprobar_propietario(request.user, patrocinador)
    if request.method == 'POST':
        nombre = patrocinador.nombre
        patrocinador.delete()
        messages.success(request, f'Patrocinador "{nombre}" eliminado correctamente.')
        return redirect('patrocinador_listar')
    aviso = (
        f'Dejará de patrocinar {patrocinador.festivales.count()} festival(es). '
        'Los festivales no se eliminan.'
    )
    contexto = {
        'objeto': patrocinador,
        'tipo': 'el patrocinador',
        'aviso': aviso,
        'volver': 'patrocinador_listar',
    }
    return render(request, 'gestion/crud/confirmar_eliminar.html', contexto)


# ===================== CRUD DE ASISTENTES =====================

@login_required
@permission_required('gestion.view_asistente', raise_exception=True)
def asistente_listar(request):
    # Lista los asistentes con búsqueda avanzada por tres campos: nombre o
    # apellidos (contienen, con OR), email (contiene) y fecha de nacimiento
    # (nacidos después de). Los tres filtros se combinan con AND y solo se
    # aplican los que se rellenan. Muestra el carnet (OneToOne), el número de
    # entradas (relación reversa con Count) y los artistas favoritos
    # (ManyToMany).
    #
    # SQL equivalente (2 consultas):
    #   -- 1) Asistentes filtrados con su carnet y su número de entradas
    #   SELECT asi.*, ca.*, COUNT(en.id) AS num_entradas
    #   FROM gestion_asistente asi
    #   LEFT JOIN gestion_carnetasistente ca ON ca.asistente_id = asi.id
    #   LEFT JOIN gestion_entrada en ON en.asistente_id = asi.id
    #   WHERE (asi.nombre LIKE '%<nombre>%' OR asi.apellidos LIKE '%<nombre>%')
    #     AND asi.email LIKE '%<email>%'
    #     AND asi.fecha_nacimiento > '<nacido_despues>'
    #   GROUP BY asi.id, ca.id
    #   ORDER BY asi.apellidos ASC, asi.nombre ASC;
    #
    #   -- 2) Artistas favoritos de esos asistentes (prefetch_related)
    #   SELECT fav.asistente_id, ar.*
    #   FROM gestion_artista ar
    #   INNER JOIN gestion_asistente_artistas_favoritos fav ON ar.id = fav.artista_id
    #   WHERE fav.asistente_id IN (<ids de los asistentes>);
    formulario = AsistenteBuscarForm(request.GET or None)
    asistentes = (
        asistentes_visibles(request.user)
        .select_related('carnet')
        .prefetch_related('artistas_favoritos')
        .annotate(num_entradas=Count('entradas'))
        .order_by('apellidos', 'nombre')
    )
    if formulario.is_valid():
        nombre = formulario.cleaned_data['nombre']
        email = formulario.cleaned_data['email'].strip()
        nacido_despues = formulario.cleaned_data['nacido_despues']
        if nombre:
            asistentes = asistentes.filter(
                Q(nombre__icontains=nombre) | Q(apellidos__icontains=nombre)
            )
        if email:
            asistentes = asistentes.filter(email__icontains=email)
        if nacido_despues:
            asistentes = asistentes.filter(fecha_nacimiento__gt=nacido_despues)
    contexto = {'formulario': formulario, 'asistentes': asistentes}
    return render(request, 'gestion/crud/asistente_lista.html', contexto)


@login_required
@permission_required('gestion.add_asistente', raise_exception=True)
def asistente_crear(request):
    # Crea un asistente. En GET muestra el formulario vacío; en POST valida
    # los datos, guarda y redirige a la lista con un mensaje. Si hay errores,
    # vuelve a mostrar el formulario con los errores de validación.
    if request.method == 'POST':
        formulario = AsistenteForm(request.POST)
        if formulario.is_valid():
            asistente = guardar_con_creador(formulario, request.user)
            messages.success(
                request, f'Asistente "{asistente.nombre} {asistente.apellidos}" creado correctamente.'
            )
            return redirect('asistente_listar')
    else:
        formulario = AsistenteForm()
    contexto = {
        'formulario': formulario,
        'titulo': 'Nuevo asistente',
        'volver': 'asistente_listar',
    }
    return render(request, 'gestion/crud/form.html', contexto)


@login_required
@permission_required('gestion.change_asistente', raise_exception=True)
def asistente_editar(request, id):
    # Edita un asistente existente (id entero recibido por la URL). El
    # formulario se rellena con sus datos (instance). Si el asistente no
    # existe, devuelve un error 404.
    #
    # SQL equivalente: SELECT * FROM gestion_asistente WHERE id = <id>;
    asistente = get_object_or_404(Asistente, id=id)
    comprobar_propietario(request.user, asistente)
    if request.method == 'POST':
        formulario = AsistenteForm(request.POST, instance=asistente)
        if formulario.is_valid():
            formulario.save()
            messages.success(
                request, f'Asistente "{asistente.nombre} {asistente.apellidos}" actualizado correctamente.'
            )
            return redirect('asistente_listar')
    else:
        formulario = AsistenteForm(instance=asistente)
    contexto = {
        'formulario': formulario,
        'titulo': f'Editar asistente: {asistente.nombre} {asistente.apellidos}',
        'volver': 'asistente_listar',
    }
    return render(request, 'gestion/crud/form.html', contexto)


@login_required
@permission_required('gestion.delete_asistente', raise_exception=True)
def asistente_eliminar(request, id):
    # Elimina un asistente (id entero recibido por la URL). En GET pide
    # confirmación y avisa de lo que se borrará en cascada (su carnet y sus
    # entradas); en POST lo elimina y redirige a la lista. Si el asistente no
    # existe, devuelve un error 404.
    #
    # SQL equivalente:
    #   SELECT * FROM gestion_asistente WHERE id = <id>;
    #   DELETE FROM gestion_asistente WHERE id = <id>;
    asistente = get_object_or_404(Asistente, id=id)
    comprobar_propietario(request.user, asistente)
    if request.method == 'POST':
        nombre = f'{asistente.nombre} {asistente.apellidos}'
        asistente.delete()
        messages.success(request, f'Asistente "{nombre}" eliminado correctamente.')
        return redirect('asistente_listar')
    aviso = (
        f'Se eliminarán también sus {asistente.entradas.count()} entrada(s)'
        f'{" y su carnet" if hasattr(asistente, "carnet") else ""}.'
    )
    contexto = {
        'objeto': asistente,
        'tipo': 'al asistente',
        'aviso': aviso,
        'volver': 'asistente_listar',
    }
    return render(request, 'gestion/crud/confirmar_eliminar.html', contexto)


# ===================== CRUD DE ESCENARIOS =====================

@login_required
@permission_required('gestion.view_escenario', raise_exception=True)
def escenario_listar(request):
    # Lista los escenarios con búsqueda avanzada por tres campos: nombre
    # (contiene), tipos (uno o varios, con IN) y capacidad mínima. Los filtros
    # se combinan con AND y solo se aplican los que se rellenan. Muestra el
    # festival de cada escenario (ManyToOne) y cuántas actuaciones tiene
    # (relación reversa con Count).
    #
    # SQL equivalente (1 consulta):
    #   SELECT e.*, f.*, COUNT(ac.id) AS num_actuaciones
    #   FROM gestion_escenario e
    #   INNER JOIN gestion_festival f ON e.festival_id = f.id
    #   LEFT JOIN gestion_actuacion ac ON ac.escenario_id = e.id
    #   WHERE e.nombre LIKE '%<nombre>%'
    #     AND e.tipo IN ('<tipo1>', '<tipo2>')
    #     AND e.capacidad >= <capacidad_minima>
    #   GROUP BY e.id, f.id
    #   ORDER BY f.nombre ASC, e.nombre ASC;
    formulario = EscenarioBuscarForm(request.GET or None)
    escenarios = (
        escenarios_visibles(request.user)
        .select_related('festival')
        .annotate(num_actuaciones=Count('actuaciones'))
        .order_by('festival__nombre', 'nombre')
    )
    if formulario.is_valid():
        nombre = formulario.cleaned_data['nombre']
        tipos = formulario.cleaned_data['tipos']
        minima = formulario.cleaned_data['capacidad_minima']
        if nombre:
            escenarios = escenarios.filter(nombre__icontains=nombre)
        if tipos:
            escenarios = escenarios.filter(tipo__in=tipos)
        if minima is not None:
            escenarios = escenarios.filter(capacidad__gte=minima)
    contexto = {'formulario': formulario, 'escenarios': escenarios}
    return render(request, 'gestion/crud/escenario_lista.html', contexto)


@login_required
@permission_required('gestion.add_escenario', raise_exception=True)
def escenario_crear(request):
    # Crea un escenario. En GET muestra el formulario vacío; en POST valida
    # los datos, guarda y redirige a la lista con un mensaje. Si hay errores,
    # vuelve a mostrar el formulario con los errores de validación.
    if request.method == 'POST':
        formulario = EscenarioForm(request.POST, usuario=request.user)
        if formulario.is_valid():
            escenario = guardar_con_creador(formulario, request.user)
            messages.success(request, f'Escenario "{escenario.nombre}" creado correctamente.')
            return redirect('escenario_listar')
    else:
        formulario = EscenarioForm(usuario=request.user)
    contexto = {
        'formulario': formulario,
        'titulo': 'Nuevo escenario',
        'volver': 'escenario_listar',
    }
    return render(request, 'gestion/crud/form.html', contexto)


@login_required
@permission_required('gestion.change_escenario', raise_exception=True)
def escenario_editar(request, id):
    # Edita un escenario existente (id entero recibido por la URL). El
    # formulario se rellena con sus datos (instance). Si el escenario no
    # existe, devuelve un error 404.
    #
    # SQL equivalente: SELECT * FROM gestion_escenario WHERE id = <id>;
    escenario = get_object_or_404(Escenario, id=id)
    comprobar_propietario(request.user, escenario)
    if request.method == 'POST':
        formulario = EscenarioForm(request.POST, instance=escenario, usuario=request.user)
        if formulario.is_valid():
            formulario.save()
            messages.success(request, f'Escenario "{escenario.nombre}" actualizado correctamente.')
            return redirect('escenario_listar')
    else:
        formulario = EscenarioForm(instance=escenario, usuario=request.user)
    contexto = {
        'formulario': formulario,
        'titulo': f'Editar escenario: {escenario.nombre}',
        'volver': 'escenario_listar',
    }
    return render(request, 'gestion/crud/form.html', contexto)


@login_required
@permission_required('gestion.delete_escenario', raise_exception=True)
def escenario_eliminar(request, id):
    # Elimina un escenario (id entero recibido por la URL). En GET pide
    # confirmación y avisa de que sus actuaciones se quedarán sin escenario
    # (no se borran); en POST lo elimina y redirige a la lista. Si el
    # escenario no existe, devuelve un error 404.
    #
    # SQL equivalente:
    #   SELECT * FROM gestion_escenario WHERE id = <id>;
    #   UPDATE gestion_actuacion SET escenario_id = NULL WHERE escenario_id = <id>;
    #   DELETE FROM gestion_escenario WHERE id = <id>;
    escenario = get_object_or_404(Escenario, id=id)
    comprobar_propietario(request.user, escenario)
    if request.method == 'POST':
        nombre = escenario.nombre
        escenario.delete()
        messages.success(request, f'Escenario "{nombre}" eliminado correctamente.')
        return redirect('escenario_listar')
    aviso = (
        f'Sus {escenario.actuaciones.count()} actuación(es) se quedarán sin escenario. '
        'Las actuaciones no se eliminan.'
    )
    contexto = {
        'objeto': escenario,
        'tipo': 'el escenario',
        'aviso': aviso,
        'volver': 'escenario_listar',
    }
    return render(request, 'gestion/crud/confirmar_eliminar.html', contexto)

# ===================== CRUD DE ENTRADAS =====================

@login_required
@permission_required('gestion.view_entrada', raise_exception=True)
def entrada_listar(request):
    # Lista las entradas con búsqueda avanzada por tres campos: texto (código,
    # nombre o apellidos del asistente, con OR), precio máximo y si está
    # usada. Los filtros se combinan con AND y solo se aplican los que se
    # rellenan. Muestra el asistente y el festival (ManyToOne).
    #
    # SQL equivalente (1 consulta):
    #   SELECT en.*, asi.*, f.*
    #   FROM gestion_entrada en
    #   INNER JOIN gestion_asistente asi ON en.asistente_id = asi.id
    #   INNER JOIN gestion_festival f ON en.festival_id = f.id
    #   WHERE (en.codigo LIKE '%<texto>%' OR asi.nombre LIKE '%<texto>%'
    #          OR asi.apellidos LIKE '%<texto>%')
    #     AND en.precio <= <precio_maximo>
    #     AND en.usada = <1 o 0>
    #   ORDER BY en.fecha_compra DESC;
    formulario = EntradaBuscarForm(request.GET or None)
    entradas = (
        entradas_visibles(request.user)
        .select_related('asistente', 'festival')
        .order_by('-fecha_compra')
    )
    if formulario.is_valid():
        texto = formulario.cleaned_data['texto']
        maximo = formulario.cleaned_data['precio_maximo']
        usada = formulario.cleaned_data['usada']
        if texto:
            entradas = entradas.filter(
                Q(codigo__icontains=texto)
                | Q(asistente__nombre__icontains=texto)
                | Q(asistente__apellidos__icontains=texto)
            )
        if maximo is not None:
            entradas = entradas.filter(precio__lte=maximo)
        if usada is not None:
            entradas = entradas.filter(usada=usada)
    contexto = {'formulario': formulario, 'entradas': entradas}
    return render(request, 'gestion/crud/entrada_lista.html', contexto)


@login_required
@permission_required('gestion.add_entrada', raise_exception=True)
def entrada_crear(request):
    # Crea una entrada. En GET muestra el formulario vacío; en POST valida los
    # datos, guarda y redirige a la lista con un mensaje. Si hay errores,
    # vuelve a mostrar el formulario con los errores de validación.
    if request.method == 'POST':
        formulario = EntradaForm(request.POST, usuario=request.user)
        if formulario.is_valid():
            entrada = guardar_con_creador(formulario, request.user)
            messages.success(request, f'Entrada "{entrada.codigo}" creada correctamente.')
            return redirect('entrada_listar')
    else:
        formulario = EntradaForm(usuario=request.user)
    contexto = {
        'formulario': formulario,
        'titulo': 'Nueva entrada',
        'volver': 'entrada_listar',
    }
    return render(request, 'gestion/crud/form.html', contexto)


@login_required
@permission_required('gestion.change_entrada', raise_exception=True)
def entrada_editar(request, id):
    # Edita una entrada existente (id entero recibido por la URL). El
    # formulario se rellena con sus datos (instance). Si la entrada no existe,
    # devuelve un error 404.
    #
    # SQL equivalente: SELECT * FROM gestion_entrada WHERE id = <id>;
    entrada = get_object_or_404(Entrada, id=id)
    comprobar_propietario(request.user, entrada)
    if request.method == 'POST':
        formulario = EntradaForm(request.POST, instance=entrada, usuario=request.user)
        if formulario.is_valid():
            formulario.save()
            messages.success(request, f'Entrada "{entrada.codigo}" actualizada correctamente.')
            return redirect('entrada_listar')
    else:
        formulario = EntradaForm(instance=entrada, usuario=request.user)
    contexto = {
        'formulario': formulario,
        'titulo': f'Editar entrada: {entrada.codigo}',
        'volver': 'entrada_listar',
    }
    return render(request, 'gestion/crud/form.html', contexto)


@login_required
@permission_required('gestion.delete_entrada', raise_exception=True)
def entrada_eliminar(request, id):
    # Elimina una entrada (id entero recibido por la URL). En GET pide
    # confirmación; en POST la elimina y redirige a la lista. El asistente y
    # el festival no se borran. Si la entrada no existe, devuelve un error 404.
    #
    # SQL equivalente:
    #   SELECT * FROM gestion_entrada WHERE id = <id>;
    #   DELETE FROM gestion_entrada WHERE id = <id>;
    entrada = get_object_or_404(Entrada, id=id)
    comprobar_propietario(request.user, entrada)
    if request.method == 'POST':
        codigo = entrada.codigo
        entrada.delete()
        messages.success(request, f'Entrada "{codigo}" eliminada correctamente.')
        return redirect('entrada_listar')
    contexto = {
        'objeto': entrada,
        'tipo': 'la entrada',
        'aviso': 'El asistente y el festival no se eliminan.',
        'volver': 'entrada_listar',
    }
    return render(request, 'gestion/crud/confirmar_eliminar.html', contexto)




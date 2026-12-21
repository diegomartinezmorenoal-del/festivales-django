# Funciones de ayuda para saber de qué tipo es un usuario. El tipo se
# determina por el grupo de permisos al que pertenece.
# Funciones de ayuda para saber de qué tipo es un usuario. El tipo se
# determina por el grupo de permisos al que pertenece.

from django.core.exceptions import PermissionDenied

from django.db.models import Q

from .models import Artista, Asistente, Entrada, Escenario, Festival, Patrocinador

GRUPO_ORGANIZADORES = 'Organizadores'
GRUPO_ASISTENTES = 'Asistentes'
GRUPO_ORGANIZADORES = 'Organizadores'
GRUPO_ASISTENTES = 'Asistentes'


def es_organizador(usuario):
    # True si el usuario pertenece al grupo Organizadores.
    return usuario.is_authenticated and usuario.groups.filter(name=GRUPO_ORGANIZADORES).exists()


def es_asistente(usuario):
    # True si el usuario pertenece al grupo Asistentes.
    return usuario.is_authenticated and usuario.groups.filter(name=GRUPO_ASISTENTES).exists()


def rol_de(usuario):
    # Nombre del tipo de usuario, para mostrarlo en pantalla.
    if usuario.is_superuser:
        return 'Administrador'
    if es_organizador(usuario):
        return 'Organizador'
    if es_asistente(usuario):
        return 'Asistente'
    return 'Usuario'


def nombre_para_mostrar(usuario):
    # Nombre con el que se identifica al usuario: la empresa si es organizador,
    # el nombre completo si es asistente y, si no, su nombre de usuario.
    if hasattr(usuario, 'organizador'):
        return usuario.organizador.empresa
    return usuario.get_full_name() or usuario.username


def puede_modificar(usuario, objeto):
    # True si el usuario puede editar o eliminar ese registro:
    #   - el administrador puede con todo,
    #   - una entrada: el organizador de su festival o el asistente que la compró,
    #   - un asistente: solo el propio usuario (su perfil),
    #   - el resto de registros: solo el usuario que los creó.
    if usuario.is_superuser:
        return True
    if isinstance(objeto, Entrada):
        if es_organizador(usuario):
            return objeto.festival.creado_por_id == usuario.id
        return objeto.asistente.usuario_id == usuario.id
    if isinstance(objeto, Asistente):
        return objeto.usuario_id == usuario.id
    return objeto.creado_por_id == usuario.id


def comprobar_propietario(usuario, objeto):
    # Si el usuario no puede modificar el registro, lanza PermissionDenied
    # (Django devuelve el error 403 con la plantilla personalizada).
    if not puede_modificar(usuario, objeto):
        raise PermissionDenied('No puedes modificar un registro que no es tuyo.')



# ===== Contenido que ve cada usuario =====
# Cada funcion devuelve un QuerySet ya filtrado por el usuario que ha iniciado
# sesion. Se usan en las busquedas (vistas) y en los desplegables (formularios).

def festivales_visibles(usuario):
    # Un organizador solo ve los festivales que ha creado; los demas, todos.
    if es_organizador(usuario):
        return Festival.objects.filter(creado_por=usuario)
    return Festival.objects.all()


def artistas_visibles(usuario):
    # Un organizador solo ve los artistas que ha creado; los demas, todos.
    if es_organizador(usuario):
        return Artista.objects.filter(creado_por=usuario)
    return Artista.objects.all()


def patrocinadores_visibles(usuario):
    # Un organizador solo ve los patrocinadores que ha creado; los demas, todos.
    if es_organizador(usuario):
        return Patrocinador.objects.filter(creado_por=usuario)
    return Patrocinador.objects.all()


def escenarios_visibles(usuario):
    # Un organizador solo ve los escenarios que ha creado; los demas, todos.
    if es_organizador(usuario):
        return Escenario.objects.filter(creado_por=usuario)
    return Escenario.objects.all()


def entradas_visibles(usuario):
    # Administrador: todas. Organizador: las de sus festivales.
    # Asistente: solo las que ha comprado el.
    if usuario.is_superuser:
        return Entrada.objects.all()
    if es_organizador(usuario):
        return Entrada.objects.filter(festival__creado_por=usuario)
    if es_asistente(usuario):
        return Entrada.objects.filter(asistente__usuario=usuario)
    return Entrada.objects.none()


def asistentes_visibles(usuario):
    # Administrador: todos. Organizador: los que ha creado y los que tienen
    # entradas de sus festivales. Asistente: solo su propio perfil.
    if usuario.is_superuser:
        return Asistente.objects.all()
    if es_organizador(usuario):
        compradores = Entrada.objects.filter(festival__creado_por=usuario).values('asistente_id')
        return Asistente.objects.filter(Q(creado_por=usuario) | Q(pk__in=compradores))
    if es_asistente(usuario):
        return Asistente.objects.filter(usuario=usuario)
    return Asistente.objects.none()


def asistentes_para_entrada(usuario):
    # Desplegable de asistentes al crear una entrada: un asistente solo puede
    # comprarla para si mismo; el organizador y el administrador, para cualquiera.
    if es_asistente(usuario):
        return Asistente.objects.filter(usuario=usuario)
    return Asistente.objects.all()
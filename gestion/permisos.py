# Funciones de ayuda para saber de qué tipo es un usuario. El tipo se
# determina por el grupo de permisos al que pertenece.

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
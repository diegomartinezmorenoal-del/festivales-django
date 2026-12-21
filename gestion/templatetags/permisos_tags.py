from django import template

from gestion import permisos

register = template.Library()


@register.filter
def puede_modificar(usuario, objeto):
    # Filtro para las plantillas: True si el usuario puede editar o eliminar
    # ese registro (es el creador, el administrador, etc.).
    # Uso: {% if user|puede_modificar:festival %}
    return permisos.puede_modificar(usuario, objeto)
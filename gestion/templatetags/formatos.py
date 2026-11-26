from django import template

register = template.Library()


@register.filter
def duracion_hm(duracion):
    # Convierte una duración (timedelta) en un texto legible.
    # Ejemplos: 1:30:00 -> "1 h 30 min", 2:00:00 -> "2 h", 0:45:00 -> "45 min".
    if duracion is None:
        return ''
    minutos_totales = int(duracion.total_seconds() // 60)
    horas, minutos = divmod(minutos_totales, 60)
    if horas and minutos:
        return f'{horas} h {minutos} min'
    if horas:
        return f'{horas} h'
    return f'{minutos} min'
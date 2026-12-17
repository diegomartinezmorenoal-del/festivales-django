from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

# Permisos de cada grupo: para cada modelo, las acciones permitidas.
# Django crea 4 permisos por modelo: add_, change_, delete_ y view_.
PERMISOS = {
    'Organizadores': {
        'festival': ['add', 'change', 'delete', 'view'],
        'escenario': ['add', 'change', 'delete', 'view'],
        'artista': ['add', 'change', 'delete', 'view'],
        'patrocinador': ['add', 'change', 'delete', 'view'],
        'entrada': ['add', 'change', 'delete', 'view'],
        'asistente': ['add', 'view'],
    },
    'Asistentes': {
        'festival': ['view'],
        'escenario': ['view'],
        'artista': ['view'],
        'patrocinador': ['view'],
        'entrada': ['add', 'delete', 'view'],
        'asistente': ['change', 'view'],
    },
}


class Command(BaseCommand):
    help = 'Crea los grupos Organizadores y Asistentes con sus permisos.'

    def handle(self, *args, **options):
        # Se puede ejecutar varias veces: get_or_create no duplica el grupo y
        # permissions.set() reemplaza los permisos por los indicados.
        for nombre_grupo, modelos in PERMISOS.items():
            grupo, creado = Group.objects.get_or_create(name=nombre_grupo)
            permisos = []
            for modelo, acciones in modelos.items():
                for accion in acciones:
                    permisos.append(Permission.objects.get(
                        content_type__app_label='gestion',
                        codename=f'{accion}_{modelo}',
                    ))
            grupo.permissions.set(permisos)
            estado = 'creado' if creado else 'actualizado'
            self.stdout.write(f'Grupo {nombre_grupo} {estado} con {len(permisos)} permisos.')
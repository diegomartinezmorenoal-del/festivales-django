import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone
from oauth2_provider.models import AccessToken, Application

USUARIOS = {'TOKEN_ADMIN': 'admin', 'TOKEN_ORGANIZADOR': 'organizador1', 'TOKEN_ASISTENTE': 'asistente1'}

class Command(BaseCommand):
    help = 'Registra en OAuth 2 las claves del archivo .env (las genera si faltan)'

    def handle(self, *args, **options):
        ruta = settings.BASE_DIR / '.env'
        lineas = ruta.read_text().splitlines() if ruta.exists() else []
        claves = dict(l.split('=', 1) for l in lineas if '=' in l)
        app, _ = Application.objects.get_or_create(name='cliente', defaults={
            'client_type': 'confidential', 'authorization_grant_type': 'password'})
        for variable, nombre in USUARIOS.items():
            claves.setdefault(variable, secrets.token_urlsafe(30))
            usuario = User.objects.get(username=nombre)
            AccessToken.objects.filter(user=usuario, application=app).delete()
            AccessToken.objects.create(user=usuario, application=app, token=claves[variable],
                                       scope='read', expires=timezone.now() + timedelta(days=365))
        ruta.write_text(''.join(f'{k}={v}\n' for k, v in claves.items()))
        self.stdout.write('Claves registradas (.env)')

#!/bin/bash
# Despliegue de festivales-django en PythonAnywhere.
# Antes: pestaña Web > Add a new web app > Manual configuration > Python 3.13
# Después, en una consola Bash:  bash desplegar.sh
set -e
PY="${PY:-python3.13}"
DIR="$HOME/festivales-django"
VENV="$HOME/venv-festivales"
WSGI="${WSGI:-$(ls /var/www/*_wsgi.py 2>/dev/null | head -1)}"
[ -n "$WSGI" ] || { echo "Primero crea la web app en la pestaña Web."; exit 1; }

[ -d "$DIR" ] || git clone https://github.com/diegomartinezmorenoal-del/festivales-django.git "$DIR"
cd "$DIR"
[ -d "$VENV" ] || "$PY" -m venv "$VENV"
source "$VENV/bin/activate"
pip install -q --no-cache-dir -r requirements.txt

# Configuración solo del servidor (no toca tu settings.py)
if [ ! -f festivales/settings_pa.py ]; then
  CLAVE=$(python -c "import secrets; print(secrets.token_urlsafe(50))")
  cat > festivales/settings_pa.py << FIN
from .settings import *

SECRET_KEY = '$CLAVE'
DEBUG = False
ALLOWED_HOSTS = ['.pythonanywhere.com']
STATIC_ROOT = BASE_DIR / 'staticfiles'
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
FIN
fi
export DJANGO_SETTINGS_MODULE=festivales.settings_pa

python manage.py migrate
python manage.py collectstatic --noinput

# Datos de prueba solo la primera vez, cambiando la contraseña pública del README
if [ "$(python manage.py shell -v 0 -c 'from django.contrib.auth.models import User; print(User.objects.count())')" = "0" ]; then
  while true; do
    read -rsp "Contraseña nueva para los usuarios de prueba (mín. 8): " CLAVE_USUARIOS; echo
    [ ${#CLAVE_USUARIOS} -ge 8 ] && break
  done
  python manage.py loaddata gestion/fixtures/datos_pruebas.json
  CLAVE_USUARIOS="$CLAVE_USUARIOS" python manage.py shell -v 0 -c '
import os
from django.contrib.auth.models import User
for u in User.objects.all():
    u.set_password(os.environ["CLAVE_USUARIOS"]); u.save()
'
fi

python manage.py crear_tokens

cat > "$WSGI" << FIN
import os, sys

sys.path.insert(0, '$DIR')
os.environ['DJANGO_SETTINGS_MODULE'] = 'festivales.settings_pa'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
FIN

echo
echo "LISTO. En la pestaña Web pon:"
echo "  Virtualenv:      $VENV"
echo "  Static files:    URL /static/   Directory $DIR/staticfiles"
echo "  Force HTTPS:     activado"
echo "y pulsa el botón Reload."

# Autenticación de la API

## OAuth 2 (django-oauth-toolkit)
1. `pip install django-oauth-toolkit`
2. En `settings.py`: añadir `oauth2_provider` a `INSTALLED_APPS`, `OAuth2Authentication` en `REST_FRAMEWORK` y el scope `read`.
3. En `urls.py`: `path('o/', include('oauth2_provider.urls', namespace='oauth2_provider'))`.
4. `python manage.py migrate` y `python manage.py crear_tokens`: crea la aplicación OAuth `cliente` y registra una clave por tipo de usuario (guardadas en `.env`, caducan en un año).
5. Cada petición lleva la cabecera `Authorization: Bearer <clave>`.

## JWT (djangorestframework-simplejwt), segundo método
1. `pip install djangorestframework-simplejwt`
2. `path('api/jwt/', TokenObtainPairView.as_view())`.
3. La vista `Entradas` usa `authentication_classes = [JWTAuthentication]`.
4. El cliente envía usuario y contraseña por POST a `/api/jwt/` y recibe `access` (dura 5 minutos).
5. Con `Authorization: Bearer <access>` pide `/api/entradas/`. Cada usuario ve solo sus entradas permitidas.

## Diferencia
La clave OAuth 2 se guarda en la base de datos y se puede revocar. El JWT va firmado con `SECRET_KEY`, no se guarda y caduca pronto.

Nota: subir `.env` y contraseñas a Git solo se hace porque es un ejercicio de clase.

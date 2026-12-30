# Festivales Django

Plataforma web para la **gestión de festivales de música**. Permite administrar festivales, recintos, artistas, escenarios, actuaciones, patrocinadores, asistentes, carnets y entradas.

## Índice

1. [Instalación y puesta en marcha](#1-instalación-y-puesta-en-marcha)
2. [Estructura de ramas de Git](#2-estructura-de-ramas-de-git)
3. [Archivos que no se suben a Git](#3-archivos-que-no-se-suben-a-git)
4. [Modelos, atributos y parámetros](#4-modelos-atributos-y-parámetros)
5. [Relaciones entre modelos](#5-relaciones-entre-modelos)
6. [Tipos de campo usados](#6-tipos-de-campo-usados)
7. [Parámetros usados](#7-parámetros-usados)
8. [Esquema entidad-relación](#8-esquema-entidad-relación)
9. [Seeders](#9-seeders)
10. [Comando con Faker](#10-comando-con-faker)
11. [Backup y fixtures](#11-backup-y-fixtures)
12. [Código no visto en clase (modelos, comandos y fixtures)](#12-código-no-visto-en-clase-modelos-comandos-y-fixtures)
13. [URLs y vistas](#13-urls-y-vistas)
14. [Páginas de error y modo producción](#14-páginas-de-error-y-modo-producción)
15. [Cómo probar el proyecto](#15-cómo-probar-el-proyecto)
16. [Código no visto en clase (URLs y vistas)](#16-código-no-visto-en-clase-urls-y-vistas)
17. [Plantillas, herencia y archivos estáticos](#17-plantillas-herencia-y-archivos-estáticos)
18. [Usuarios, login y permisos](#18-usuarios-login-y-permisos)
19. [Código no visto en clase (usuarios, login y permisos)](#19-código-no-visto-en-clase-usuarios-login-y-permisos)

---

## 1. Instalación y puesta en marcha

```bash
git clone <URL-del-repositorio>
cd festivales-django
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 manage.py migrate
python3 manage.py loaddata gestion/fixtures/datos_pruebas.json
python3 manage.py runserver
```

Los pasos para probar el proyecto, con más detalle, están en la [sección 15](#15-cómo-probar-el-proyecto).

- `python3 -m venv venv`: crea un entorno virtual aislado para las librerías del proyecto.
- `source venv/bin/activate`: activa ese entorno.
- `pip install -r requirements.txt`: instala las dependencias guardadas con sus versiones.
- `pip freeze > requirements.txt`: guarda las dependencias instaladas (se usó para generar el archivo).
- `django-admin startproject festivales .`: crea el proyecto en la carpeta actual. El punto final evita una carpeta duplicada `festivales/festivales/`.
- `python3 manage.py startapp gestion`: crea la aplicación `gestion`, donde están los modelos y las vistas.
- `python3 manage.py makemigrations`: genera los archivos de migración con las instrucciones para crear o modificar las tablas.
- `python3 manage.py migrate`: ejecuta las migraciones sobre la base de datos (`db.sqlite3`).
- `python3 manage.py check`: revisa el proyecto y avisa de errores sin ejecutarlo.
- `python3 manage.py runserver`: arranca el servidor de desarrollo en `http://127.0.0.1:8000/`.

La aplicación `gestion` está registrada en `INSTALLED_APPS` dentro de `festivales/settings.py`.

### Comandos propios del proyecto

| Comando | Qué hace |
|---|---|
| `python3 manage.py seeders` | Rellena la base de datos con datos fijos de ejemplo. |
| `python3 manage.py poblar` | Genera 10 registros aleatorios de cada modelo con Faker. |
| `python3 manage.py poblar --cantidad N` | Igual, pero con `N` registros por modelo. |
| `python3 manage.py dumpdata gestion --indent 2 --output gestion/fixtures/backup.json` | Crea el backup de los datos. |
| `python3 manage.py loaddata gestion/fixtures/datos_pruebas.json` | Carga los datos de pruebas. |

---

## 2. Estructura de ramas de Git

| Rama | Contenido |
|---|---|
| `main` | Rama principal. Contiene el proyecto completo, resultado de fusionar todas las demás. |
| `Configuracion_inicial` | Proyecto Django, entorno y `requirements.txt`. |
| `Modelos` | Modelos, migraciones, esquema E-R, seeders y comando Faker. |
| `Backups` | Todo lo anterior más la copia de seguridad de los datos (fixture). |
| `Vistas` | Rama de la tarea de URLs y vistas. Reúne todas las ramas de URL. |
| `url_festivales` | URL 2: lista de festivales. |
| `url_detalle_festival` | URL 3: detalle de un festival. |
| `url_artistas_genero` | URL 4: artistas por género. |
| `url_entradas_festival` | URL 5: entradas de un festival. |
| `url_festivales_anio` | URL 6: festivales por año. |
| `url_top_artistas` | URL 7: artistas más populares. |
| `url_estadisticas_entradas` | URL 8: estadísticas de entradas. |
| `url_actuaciones_sin_escenario` | URL 9: actuaciones sin escenario. |
| `url_asistentes` | URL 10: lista de asistentes. |
| `errores_personalizados` | Páginas de error 400, 403, 404 y 500. |
| `produccion_fixtures` | Modo producción y fixture de pruebas. |
| `CRUD` | Tarea de los CRUD. Reúne las ramas `crud_festival`, `crud_artista`, `crud_patrocinador`, `crud_asistente`, `crud_escenario` y `crud_entrada`. |
| `Usuarios` | Tarea de usuarios, login y permisos. Reúne las ramas de abajo. |
| `usuarios_base` | Modelo `Organizador`, campo `creado_por`, grupos de permisos. |
| `usuarios_registro` | Registro de organizadores y asistentes con validaciones. |
| `usuarios_login` | Login, logout y variables de sesión en la cabecera. |
| `usuarios_permisos` | Permisos y login en cada vista, y usuario creador. |
| `usuarios_plantillas` | Permisos en cada plantilla. |
| `usuarios_filtros` | Desplegables y búsquedas que dependen del usuario. |
| `usuarios_password` | Reinicio de contraseña. |
| `usuarios_fixture` | Fixture con grupos, permisos y usuarios, y README. |

Cada rama de URL se fusionó en `Vistas`, y `Vistas` se fusionó en `main` al terminar.

---

## 3. Archivos que no se suben a Git

Se excluyen con `.gitignore`:

| Entrada | Motivo |
|---|---|
| `venv/`, `.venv/`, `env/` | El entorno virtual pesa mucho y se recrea con `requirements.txt`. |
| `__pycache__/`, `*.pyc`, `*.pyo` | Archivos compilados que genera Python solos. |
| `db.sqlite3` | Base de datos local, que cada uno genera con `migrate`. |
| `.env` | Variables de entorno y datos sensibles. |
| `.idea/`, `.vscode/` | Configuración personal del editor. |
| `.DS_Store`, `Thumbs.db` | Archivos basura del sistema operativo. |

La carpeta `gestion/migrations/` **sí** se sube, porque define la estructura de la base de datos.

---

## 4. Modelos, atributos y parámetros

El proyecto tiene **10 modelos**, definidos en `gestion/models.py`. En cada tabla, la columna *Parámetros* indica qué opciones se han usado en el campo.

### 4.1 Recinto

Lugar físico donde se celebra un festival.

| Atributo | Tipo | Parámetros | Descripción |
|---|---|---|---|
| `nombre` | CharField | `max_length=100`, `unique=True`, `verbose_name` | Nombre del recinto, sin repetirse. |
| `direccion` | CharField | `max_length=200` | Dirección postal. |
| `capacidad` | PositiveIntegerField | `validators=[MinValueValidator(1)]`, `help_text` | Número máximo de personas. |
| `latitud` | FloatField | `null=True`, `blank=True` | Coordenada geográfica opcional. |
| `longitud` | FloatField | `null=True`, `blank=True` | Coordenada geográfica opcional. |

### 4.2 Patrocinador

Empresa que financia festivales.

| Atributo | Tipo | Parámetros | Descripción |
|---|---|---|---|
| `nombre` | CharField | `max_length=100` | Nombre de la empresa. |
| `cif` | CharField | `max_length=9`, `unique=True` | Identificación fiscal única. |
| `aportacion` | DecimalField | `max_digits=10`, `decimal_places=2`, `default=0` | Dinero aportado. |
| `sector` | CharField | `max_length=50`, `blank=True` | Sector de la empresa. |
| `web` | URLField | `blank=True` | Página web. |

### 4.3 Festival

Evento principal del proyecto.

| Atributo | Tipo | Parámetros | Descripción |
|---|---|---|---|
| `nombre` | CharField | `max_length=100` | Nombre del festival. |
| `descripcion` | TextField | `blank=True` | Texto largo descriptivo. |
| `fecha_inicio` | DateField | — | Primer día. |
| `fecha_fin` | DateField | — | Último día. |
| `aforo` | PositiveIntegerField | `default=1000` | Aforo total. |
| `activo` | BooleanField | `default=True` | Si el festival está vigente. |
| `recinto` | OneToOneField | `on_delete=CASCADE`, `related_name="festival"` | Recinto donde se celebra. |
| `patrocinadores` | ManyToManyField | `related_name="festivales"`, `blank=True` | Empresas que lo patrocinan. |

### 4.4 Artista

Músico o grupo que actúa en los festivales.

| Atributo | Tipo | Parámetros | Descripción |
|---|---|---|---|
| `nombre_artistico` | CharField | `max_length=100`, `unique=True` | Nombre artístico único. |
| `genero` | CharField | `max_length=20`, `choices=GENEROS`, `default="otro"` | Género musical (rock, pop, electrónica, hip hop, flamenco, otro). |
| `biografia` | TextField | `blank=True` | Biografía. |
| `email` | EmailField | `blank=True` | Correo de contacto. |
| `popularidad` | PositiveIntegerField | `default=0`, `validators=[MinValueValidator(0)]` | Puntuación de popularidad. |
| `fecha_formacion` | DateField | `null=True`, `blank=True` | Fecha de formación del artista o grupo. |
| `festivales` | ManyToManyField | `through="Actuacion"`, `related_name="artistas"` | Festivales en los que actúa. |

### 4.5 PerfilArtista

Datos profesionales ampliados de cada artista.

| Atributo | Tipo | Parámetros | Descripción |
|---|---|---|---|
| `artista` | OneToOneField | `on_delete=CASCADE`, `related_name="perfil"` | Artista al que pertenece. |
| `web` | URLField | `blank=True` | Web oficial. |
| `instagram` | CharField | `max_length=50`, `blank=True` | Usuario de Instagram. |
| `cache` | DecimalField | `max_digits=10`, `decimal_places=2`, `default=0` | Caché habitual. |
| `contrato_exclusivo` | BooleanField | `default=False` | Si tiene contrato de exclusividad. |
| `fecha_alta` | DateTimeField | `auto_now_add=True` | Fecha y hora de creación del perfil. |

### 4.6 Escenario

Escenario dentro de un festival.

| Atributo | Tipo | Parámetros | Descripción |
|---|---|---|---|
| `nombre` | CharField | `max_length=100` | Nombre del escenario. |
| `tipo` | CharField | `max_length=20`, `choices=TIPOS`, `default="secundario"` | Principal, secundario o carpa. |
| `capacidad` | PositiveIntegerField | `default=500` | Personas que caben. |
| `techado` | BooleanField | `default=False` | Si está cubierto. |
| `festival` | ForeignKey | `on_delete=CASCADE`, `related_name="escenarios"` | Festival al que pertenece. |

### 4.7 Actuacion (tabla intermedia)

Participación de un artista en un festival. Es la tabla intermedia (`through`) de la relación ManyToMany entre `Artista` y `Festival`.

| Atributo | Tipo | Parámetros | Descripción |
|---|---|---|---|
| `artista` | ForeignKey | `on_delete=CASCADE` | Artista que actúa. |
| `festival` | ForeignKey | `on_delete=CASCADE` | Festival donde actúa. |
| `escenario` | ForeignKey | `on_delete=SET_NULL`, `null=True`, `blank=True`, `related_name="actuaciones"` | Escenario asignado. |
| `fecha_hora` | DateTimeField | — | Cuándo actúa. |
| `duracion` | DurationField | `help_text="Formato: HH:MM:SS"` | Duración de la actuación. |
| `cache_pactado` | DecimalField | `max_digits=10`, `decimal_places=2`, `default=0` | Lo que cobra en ese festival. |
| `cancelada` | BooleanField | `default=False` | Si se ha cancelado. |

`class Meta` con `verbose_name_plural = "Actuaciones"`.

### 4.8 Asistente

Persona que compra entradas.

| Atributo | Tipo | Parámetros | Descripción |
|---|---|---|---|
| `nombre` | CharField | `max_length=50` | Nombre. |
| `apellidos` | CharField | `max_length=100` | Apellidos. |
| `email` | EmailField | `unique=True` | Correo único. |
| `fecha_nacimiento` | DateField | — | Fecha de nacimiento. |
| `telefono` | CharField | `max_length=15`, `blank=True` | Teléfono. |
| `artistas_favoritos` | ManyToManyField | `related_name="seguidores"`, `blank=True` | Artistas que sigue. |

### 4.9 CarnetAsistente

Carnet de fidelización de cada asistente.

| Atributo | Tipo | Parámetros | Descripción |
|---|---|---|---|
| `asistente` | OneToOneField | `on_delete=CASCADE`, `related_name="carnet"` | Dueño del carnet. |
| `codigo` | UUIDField | `default=uuid.uuid4`, `unique=True`, `editable=False` | Identificador único generado automáticamente. |
| `fecha_emision` | DateTimeField | `auto_now_add=True` | Fecha de emisión. |
| `puntos` | PositiveIntegerField | `default=0` | Puntos acumulados. |
| `activo` | BooleanField | `default=True` | Si el carnet está vigente. |

### 4.10 Entrada

Entrada comprada por un asistente para un festival.

| Atributo | Tipo | Parámetros | Descripción |
|---|---|---|---|
| `tipo` | CharField | `max_length=20`, `choices=TIPOS`, `default="general"` | General, VIP o abono. |
| `precio` | DecimalField | `max_digits=8`, `decimal_places=2` | Precio pagado. |
| `codigo` | CharField | `max_length=20`, `unique=True` | Código único de la entrada. |
| `fecha_compra` | DateTimeField | `auto_now_add=True` | Fecha y hora de compra. |
| `usada` | BooleanField | `default=False` | Si ya se ha usado. |
| `asistente` | ForeignKey | `on_delete=CASCADE`, `related_name="entradas"` | Quién la compró. |
| `festival` | ForeignKey | `on_delete=CASCADE`, `related_name="entradas"` | Festival al que da acceso. |

> Todos los métodos `__str__` devuelven un texto legible del objeto (por ejemplo el nombre) para que se vea bien en el admin y en el shell.

---

## 5. Relaciones entre modelos

El proyecto cumple los requisitos de relaciones. Todas están definidas en `gestion/models.py`.

### Relaciones OneToOne (3)

Enlazan un registro con **un único** registro de otro modelo, con `OneToOneField`.

| Modelo origen | Modelo destino | Campo | Descripción |
|---|---|---|---|
| `Festival` | `Recinto` | `recinto` | Cada festival se celebra en un único recinto, y cada recinto tiene un único festival asociado. |
| `PerfilArtista` | `Artista` | `artista` | Cada artista tiene un único perfil profesional. |
| `CarnetAsistente` | `Asistente` | `asistente` | Cada asistente tiene un único carnet. |

### Relaciones ManyToOne (4)

Muchos registros apuntan a **un** registro de otro modelo, con `ForeignKey`.

| Modelo origen (muchos) | Modelo destino (uno) | Campo | Descripción |
|---|---|---|---|
| `Escenario` | `Festival` | `festival` | Un festival tiene varios escenarios. |
| `Entrada` | `Asistente` | `asistente` | Un asistente puede comprar varias entradas. |
| `Entrada` | `Festival` | `festival` | Un festival vende muchas entradas. |
| `Actuacion` | `Escenario` | `escenario` | Un escenario acoge muchas actuaciones. |

### Relaciones ManyToMany (3)

Muchos registros se relacionan con muchos, con `ManyToManyField`.

| Modelo origen | Modelo destino | Campo | Tabla intermedia |
|---|---|---|---|
| `Artista` | `Festival` | `festivales` | **Manual**: `Actuacion`, con atributos extra. |
| `Festival` | `Patrocinador` | `patrocinadores` | Automática, creada por Django. |
| `Asistente` | `Artista` | `artistas_favoritos` | Automática, creada por Django. |

### ManyToMany con tabla intermedia y atributos extra

La relación entre `Artista` y `Festival` usa `through="Actuacion"`. Esa tabla no solo une los dos modelos con sus `ForeignKey` (`artista` y `festival`), sino que guarda información propia de cada participación:

- `fecha_hora`: cuándo actúa el artista.
- `duracion`: cuánto dura la actuación.
- `cache_pactado`: lo que cobra en ese festival concreto.
- `cancelada`: si la actuación se ha cancelado.

Estos datos no pertenecen ni al artista ni al festival por separado, sino a la combinación de ambos. `Actuacion` tiene además una `ForeignKey` a `Escenario`, que es la cuarta relación ManyToOne y es independiente de la ManyToMany.

### Resumen

| Requisito | Mínimo | Cumplido | Dónde |
|---|---|---|---|
| OneToOne | 3 | 3 | `Festival`, `PerfilArtista`, `CarnetAsistente` |
| ManyToOne | 3 | 4 | `Escenario`, `Entrada` (x2), `Actuacion` |
| ManyToMany | 3 | 3 | `Artista`, `Festival`, `Asistente` |
| ManyToMany con tabla intermedia y atributos extra | 1 | 1 | `Actuacion` |

---

## 6. Tipos de campo usados

Se usan **12 tipos distintos** (el mínimo era 10), sin contar los campos de relación.

| Tipo | Qué guarda | Usado en |
|---|---|---|
| `CharField` | Texto corto con longitud máxima. | `Recinto.nombre`, `Patrocinador.cif`... |
| `TextField` | Texto largo sin límite. | `Festival.descripcion`, `Artista.biografia` |
| `DateField` | Una fecha. | `Festival.fecha_inicio`, `Asistente.fecha_nacimiento` |
| `DateTimeField` | Fecha y hora. | `Actuacion.fecha_hora`, `Entrada.fecha_compra` |
| `BooleanField` | Verdadero o falso. | `Festival.activo`, `Escenario.techado` |
| `PositiveIntegerField` | Entero mayor o igual a 0. | `Recinto.capacidad`, `Festival.aforo` |
| `DecimalField` | Número decimal exacto (dinero). | `Entrada.precio`, `Patrocinador.aportacion` |
| `EmailField` | Texto que valida el formato de email. | `Artista.email`, `Asistente.email` |
| `URLField` | Texto que valida el formato de URL. | `Patrocinador.web`, `PerfilArtista.web` |
| `UUIDField` | Identificador único universal de 128 bits. | `CarnetAsistente.codigo` |
| `DurationField` | Una duración (`timedelta`). | `Actuacion.duracion` |
| `FloatField` | Número con decimales (coma flotante). | `Recinto.latitud`, `Recinto.longitud` |

---

## 7. Parámetros usados

Se usan **13 parámetros distintos** en los campos (el mínimo era 10).

| Parámetro | Qué hace | Ejemplo |
|---|---|---|
| `max_length` | Longitud máxima del texto. | `CharField(max_length=100)` |
| `unique` | No permite valores repetidos en esa columna. | `Patrocinador.cif` |
| `null` | Permite `NULL` en la base de datos. | `Recinto.latitud` |
| `blank` | Permite dejar el campo vacío en formularios. | `Festival.descripcion` |
| `default` | Valor por defecto si no se indica otro. | `Festival.aforo` (1000) |
| `choices` | Lista de pares `(valor_guardado, texto_visible)` que limita las opciones. | `Artista.genero` |
| `help_text` | Texto de ayuda que se muestra en formularios y admin. | `Actuacion.duracion` |
| `verbose_name` | Nombre legible del campo en el admin. | `Recinto.nombre` |
| `validators` | Lista de reglas que debe cumplir el valor. | `MinValueValidator(1)` |
| `max_digits` | Total de dígitos de un `DecimalField`. | `Entrada.precio` (8) |
| `decimal_places` | Cuántos de esos dígitos son decimales. | `Entrada.precio` (2) |
| `auto_now_add` | Rellena la fecha y hora actual solo al crear el registro. | `Entrada.fecha_compra` |
| `editable` | Si es `False`, el campo no aparece en formularios ni se modifica a mano. | `CarnetAsistente.codigo` |

Parámetros de relaciones:

| Parámetro | Qué hace |
|---|---|
| `on_delete=CASCADE` | Si se borra el objeto relacionado, también se borra este. |
| `on_delete=SET_NULL` | Si se borra el objeto relacionado, este campo pasa a `NULL` (requiere `null=True`). |
| `related_name` | Nombre para acceder a la relación en sentido inverso (por ejemplo `recinto.festival`). |
| `through` | Indica la tabla intermedia propia que gestiona una ManyToMany. |

---

## 8. Esquema entidad-relación

![Esquema entidad-relación](docs/esquema_er.png)

- Las tablas `Festival_Patrocinador` y `Asistente_Artista` las crea Django automáticamente para las ManyToMany sin `through`. En el esquema aparecen dibujadas explícitamente para que se vean.
- `Actuacion` es la tabla intermedia manual (`through`) con atributos extra.
- El esquema se ha hecho con [dbdiagram.io](https://dbdiagram.io).

---

## 9. Seeders

Los seeders rellenan la base de datos con **datos fijos y conocidos**. Se ejecutan con:

```bash
python3 manage.py seeders
```

Crean 2 recintos, 2 patrocinadores, 2 festivales, 3 artistas con sus perfiles, 3 escenarios, 3 actuaciones, 2 asistentes con sus carnets y 3 entradas. Se pueden ejecutar varias veces sin duplicar datos.

Archivo: `gestion/management/commands/seeders.py`.

---

## 10. Comando con Faker

Genera 10 registros aleatorios de cada uno de los 10 modelos:

```bash
python3 manage.py poblar
python3 manage.py poblar --cantidad 5
```

Archivo: `gestion/management/commands/poblar.py`.

El comando respeta el orden de dependencias: primero `Recinto` y `Patrocinador`, después `Festival`, `Artista`, `PerfilArtista`, `Escenario`, `Actuacion`, `Asistente`, `CarnetAsistente` y por último `Entrada`.

---

## 11. Backup y fixtures

Hay dos fixtures en `gestion/fixtures/`:

| Archivo | Para qué sirve |
|---|---|
| `backup.json` | Copia de seguridad de los datos de la app `gestion` (rama `Backups`). |
| `datos_pruebas.json` | Datos para probar las URLs. Incluye actuaciones sin escenario, para que la URL 9 muestre resultados. |

Crear un fixture:

```bash
python3 manage.py dumpdata gestion --indent 2 --output gestion/fixtures/backup.json
```

Restaurarlo (con las migraciones ya aplicadas y la base de datos vacía):

```bash
python3 manage.py migrate
python3 manage.py loaddata gestion/fixtures/datos_pruebas.json
```

---

## 12. Código no visto en clase (modelos, comandos y fixtures)

### Comandos propios y seeders

| Elemento | Explicación |
|---|---|
| `management/commands/` | Carpeta donde Django busca comandos propios. El nombre del archivo (`seeders.py`, `poblar.py`) es el nombre del comando. |
| `__init__.py` | Archivo vacío que convierte una carpeta en paquete de Python. Sin él, Django no encuentra el comando. |
| `BaseCommand` | Clase base de la que heredan todos los comandos de Django. |
| `help` | Atributo de la clase `Command`. Texto que se muestra con `python3 manage.py help seeders`. |
| `handle(self, *args, **options)` | Método que se ejecuta al lanzar el comando. |
| `get_or_create(campo=valor, defaults={...})` | Busca un registro con esos campos. Si no existe, lo crea usando también `defaults`. Devuelve una tupla `(objeto, creado)`. Evita duplicados al repetir el seeder. |
| `_` en `recinto, _ = ...` | Nombre convencional para ignorar el segundo valor de la tupla (`creado`). |
| `.add(...)` | Añade objetos a una relación ManyToMany. |
| `timedelta` | Representa una duración o diferencia de tiempo (módulo `datetime`). |
| `date.today()` | Devuelve la fecha de hoy. |
| `timezone.now()` | Fecha y hora actuales teniendo en cuenta la zona horaria de Django. |
| `self.stdout.write(...)` | Escribe un mensaje en la terminal. |
| `self.style.SUCCESS(...)` | Da color verde al mensaje. |

### Modelos

| Elemento | Explicación |
|---|---|
| `uuid.uuid4` | Función que genera un UUID aleatorio. Se pasa **sin paréntesis** para que se ejecute en cada registro nuevo. |
| `MinValueValidator` | Validador de Django que impide valores menores a un mínimo. |
| `class Meta` | Clase interna con configuración extra del modelo. |
| `verbose_name_plural` | Plural que se muestra en el admin (si no, saldría "Actuacions"). |
| `__str__` | Método que define cómo se muestra un objeto como texto. |
| `ManyToManyField` sin `through` | Django crea automáticamente la tabla intermedia. |

### Faker y datos aleatorios

| Elemento | Explicación |
|---|---|
| `Faker("es_ES")` | Crea un generador de datos falsos. `"es_ES"` hace que los nombres, direcciones y teléfonos sean españoles. |
| `fake.unique` | Garantiza que Faker no repita un valor dentro de la misma ejecución. Se usa en campos `unique` como `email`. |
| `fake.numerify('###')` | Sustituye cada `#` por un dígito aleatorio. |
| `fake.bothify('?########')` | Sustituye `?` por una letra y `#` por un dígito. El parámetro `letters` limita qué letras usa. |
| `fake.date_between(start_date, end_date)` | Fecha aleatoria entre dos límites. Admite textos como `"+10d"` (dentro de 10 días) o `"-30y"` (hace 30 años). |
| `fake.date_time_between(..., tzinfo=zona)` | Fecha y hora aleatorias. `tzinfo` evita el aviso de fechas sin zona horaria. |
| `timezone.get_current_timezone()` | Devuelve la zona horaria configurada en Django. |
| `fake.date_of_birth(minimum_age, maximum_age)` | Fecha de nacimiento aleatoria dentro de un rango de edades. |
| `add_arguments(self, parser)` | Método donde se declaran los parámetros opcionales del comando. |
| `parser.add_argument("--cantidad", type=int, default=10)` | Define el parámetro `--cantidad`: de tipo entero y con valor por defecto 10. |
| `options["cantidad"]` | Recoge dentro de `handle` el valor del parámetro. |
| `random.randint(a, b)` | Número entero aleatorio entre `a` y `b`, ambos incluidos. |
| `random.choice(lista)` | Elige un elemento al azar de la lista. |
| `random.sample(lista, k)` | Elige `k` elementos distintos de la lista. |
| `Modelo.objects.create(...)` | Crea y guarda un registro en una sola instrucción. |
| `.set([...])` | Sustituye todos los elementos de una relación ManyToMany por los indicados. |
| `.replace("\n", ", ")` | Cambia los saltos de línea de la dirección por comas. |
| `[g[0] for g in Artista.GENEROS]` | Lista por comprensión: extrae el valor guardado de cada par de `choices`. |

### Fixtures y backup

| Elemento | Explicación |
|---|---|
| fixture | Archivo con una copia de datos de la base de datos (aquí en JSON). |
| `dumpdata gestion` | Vuelca a texto los datos de la app `gestion`. |
| `--indent 2` | Formatea el JSON con sangría de 2 espacios para que sea legible. |
| `--output archivo` | Guarda el resultado en un archivo en vez de mostrarlo en pantalla. |
| `loaddata archivo` | Carga en la base de datos los datos de un fixture. Falla por claves duplicadas si ya existen. |
| `rm db.sqlite3` | Borra la base de datos local para recrearla desde cero (se puede porque no se sube a git). |

---

## 13. URLs y vistas

Todas las vistas están en `gestion/views.py`, las URLs en `gestion/urls.py` y las plantillas en `gestion/templates/gestion/`. Cada vista lleva un comentario que explica qué hace y, en cada QuerySet, el SQL equivalente comentado.

| # | URL | Vista | Plantilla |
|---|---|---|---|
| 1 | `/` | `index` | `index.html` |
| 2 | `/festivales/` | `lista_festivales` | `lista_festivales.html` |
| 3 | `/festival/<int:id>/` | `detalle_festival` | `detalle_festival.html` |
| 4 | `/artistas/<str:genero>/` | `artistas_por_genero` | `artistas_por_genero.html` |
| 5 | `/festival/<int:id>/entradas/<str:tipo>/` | `entradas_festival` | `entradas_festival.html` |
| 6 | `/festivales/anio/<año>/` | `festivales_por_anio` | `festivales_por_anio.html` |
| 7 | `/artistas/top/` | `top_artistas` | `top_artistas.html` |
| 8 | `/estadisticas/entradas/` | `estadisticas_entradas` | `estadisticas_entradas.html` |
| 9 | `/actuaciones/sin-escenario/` | `actuaciones_sin_escenario` | `actuaciones_sin_escenario.html` |
| 10 | `/asistentes/` | `lista_asistentes` | `lista_asistentes.html` |

Todas las plantillas heredan de `base.html` con `{% extends %}`. El index (`/`) enlaza las 10 URLs.

### URL 1: `/` (`index`)

Menú principal con enlaces a todas las URLs del proyecto, con ejemplos que siempre devuelven resultados.

### URL 2: `/festivales/` (`lista_festivales`)

Lista todos los festivales ordenados por fecha de inicio con todos sus datos relacionados.

- **OneToOne**: recinto (`select_related('recinto')`).
- **ManyToMany**: patrocinadores (`prefetch_related('patrocinadores')`).
- **Relación reversa**: escenarios (`prefetch_related('escenarios')`).
- **`order_by`**: `fecha_inicio`.
- **Optimización**: 3 consultas SQL fijas.

### URL 3: `/festival/<int:id>/` (`detalle_festival`)

Muestra un festival concreto con toda su información relacionada.

- **Parámetro entero**: `<int:id>`.
- **OneToOne**: recinto.
- **ManyToMany**: patrocinadores.
- **ManyToMany con tabla intermedia**: artistas a través de `Actuacion`, con fecha, duración, caché y si está cancelada.
- **ManyToOne**: escenarios y entradas, estas con su asistente.
- **Error 404** si el festival no existe (`get_object_or_404`).
- **Optimización**: 5 consultas SQL fijas.

### URL 4: `/artistas/<str:genero>/` (`artistas_por_genero`)

Lista los artistas de un género con popularidad de 40 o más, de más a menos populares.

- **Parámetro str**: `<str:genero>`.
- **Filtro con AND**: `filter(genero=genero, popularidad__gte=40)`.
- **OneToOne**: perfil (`select_related('perfil')`).
- **ManyToMany con tabla intermedia**: actuaciones con festival y escenario (`Prefetch` sobre `actuacion_set`).
- **ManyToMany reversa**: seguidores (`prefetch_related('seguidores')`).
- **`order_by`**: `-popularidad`.
- **Error 404** si el género no existe.
- **Optimización**: 3 consultas SQL fijas.

### URL 5: `/festival/<int:id>/entradas/<str:tipo>/` (`entradas_festival`)

Lista las entradas de un tipo (general, vip o abono) vendidas para un festival, de más a menos caras.

- **Dos parámetros**: `<int:id>` y `<str:tipo>`.
- **Filtro con AND**: `filter(festival=festival, tipo=tipo)`.
- **ManyToOne**: entrada con su asistente.
- **OneToOne reversa**: carnet (`select_related('asistente__carnet')`).
- **ManyToMany**: artistas favoritos (`prefetch_related('asistente__artistas_favoritos')`).
- **`order_by`**: `-precio`.
- **Error 404** si el festival o el tipo no existen.
- **Optimización**: 3 consultas SQL fijas.

### URL 6: `/festivales/anio/<año>/` (`festivales_por_anio`)

Lista los festivales que empiezan o terminan en el año indicado.

- **`re_path`**: `r'^festivales/anio/(?P<anio>[0-9]{4})/$'`, solo admite años de 4 dígitos.
- **Filtro con OR**: `filter(Q(fecha_inicio__year=anio) | Q(fecha_fin__year=anio))`.
- **OneToOne**: recinto.
- **ManyToMany**: patrocinadores.
- **ManyToOne reversa**: escenarios.
- **ManyToMany con tabla intermedia**: actuaciones con artista y escenario.
- **`order_by`**: `fecha_inicio`.
- **Optimización**: 4 consultas SQL fijas.

### URL 7: `/artistas/top/` (`top_artistas`)

Muestra los 5 artistas más populares.

- **`order_by`**: `order_by('-popularidad', 'nombre_artistico')`.
- **Límite**: `[:5]`, equivalente a `LIMIT 5`.
- **OneToOne**: perfil.
- **ManyToMany con tabla intermedia**: actuaciones con festival y escenario.
- **ManyToMany reversa**: seguidores.
- **Optimización**: 3 consultas SQL fijas.
- Está declarada antes que `artistas/<str:genero>/` para que `top` no se interprete como un género.

### URL 8: `/estadisticas/entradas/` (`estadisticas_entradas`)

Muestra estadísticas globales de las entradas vendidas y las 5 más caras.

- **`aggregate`**: `Count`, `Sum`, `Avg`, `Max` y `Min`, incluyendo un agregado condicional (`Count('id', filter=Q(usada=True))`).
- **ManyToOne**: entrada con su asistente y su festival.
- **OneToOne**: carnet (`asistente__carnet`) y recinto (`festival__recinto`).
- **`order_by`** y **límite**: `order_by('-precio')[:5]`.
- **Optimización**: 2 consultas SQL.

Investigación sobre `aggregate`: calcula un valor a partir de todas las filas de un QuerySet y devuelve un diccionario. Es una operación final: se ejecuta en el momento y no admite más filtros encadenados. Se diferencia de `annotate`, que añade el cálculo a cada objeto en lugar de devolver un único resultado.

### URL 9: `/actuaciones/sin-escenario/` (`actuaciones_sin_escenario`)

Lista las actuaciones que todavía no tienen escenario asignado.

- **Filtro con `None` en una tabla intermedia**: `filter(escenario__isnull=True)` sobre `Actuacion`.
- **OneToOne**: perfil del artista y recinto del festival.
- **ManyToOne**: festival de la actuación.
- **ManyToMany**: seguidores del artista (`artista__seguidores`).
- **Relación reversa**: escenarios disponibles del festival (`festival__escenarios`).
- **`order_by`**: `fecha_hora`.
- **Optimización**: 3 consultas SQL fijas.
- El fixture de pruebas incluye actuaciones sin escenario para que la URL muestre resultados.

### URL 10: `/asistentes/` (`lista_asistentes`)

Lista todos los asistentes con su carnet, sus artistas favoritos y sus entradas.

- **OneToOne**: carnet (`select_related('carnet')`).
- **ManyToMany**: artistas favoritos.
- **ManyToOne reversa**: entradas con su festival (`Prefetch` sobre `entradas`).
- **`order_by`**: `order_by('apellidos', 'nombre')`.
- **Optimización**: 3 consultas SQL fijas.

### Resumen de requisitos de la tarea

| Requisito | Dónde se cumple |
|---|---|
| 10 URLs con vistas, QuerySet y plantillas | Tabla de la sección 13 |
| Una rama por URL fusionada en `Vistas` | Ramas `url_*` (sección 2) |
| Datos entre tablas ManyToMany, OneToOne y ManyToOne | URL 2 a 10 |
| Comentario en cada vista | Todas |
| SQL equivalente comentado en cada QuerySet | Todas |
| 4 páginas de error personalizadas | Sección 14 |
| Muestra toda la información de los modelos relacionados | Todas las plantillas |
| Queries optimizadas | `select_related`, `prefetch_related` y `Prefetch` |
| `re_path` | URL 6 |
| Dos parámetros | URL 5 |
| Parámetro entero | URL 3 y 5 |
| Parámetro str | URL 4 y 5 |
| Filtro AND | URL 4 y 5 |
| Filtro OR | URL 6 |
| `aggregate` | URL 8 |
| Relación reversa | URL 2, 6, 9 y 10 |
| `order_by` | Todas |
| Límite | URL 7 y 8 |
| Filtro con `None` en tabla intermedia | URL 9 |
| Index con acceso a todas las URLs | URL 1 |
| Fixture de pruebas | `gestion/fixtures/datos_pruebas.json` |
| Modo producción | Sección 14 |

---

## 14. Páginas de error y modo producción

### Páginas de error personalizadas

| Error | Vista | Plantilla | Cuándo ocurre |
|---|---|---|---|
| 400 | `error_400` | `errores/400.html` | Petición incorrecta |
| 403 | `error_403` | `errores/403.html` | Acceso prohibido |
| 404 | `error_404` | `errores/404.html` | Página o recurso no encontrado |
| 500 | `error_500` | `errores/500.html` | Error interno del servidor |

Se registran en `festivales/urls.py` con `handler400`, `handler403`, `handler404` y `handler500`. La plantilla del error 500 es independiente de `base.html` para que no falle si el problema está en la plantilla base.

### Modo producción

En `festivales/settings.py`:

```python
DEBUG = False
ALLOWED_HOSTS = ['127.0.0.1', 'localhost']
```

Con `DEBUG = False` Django muestra las páginas de error personalizadas en lugar de las técnicas de depuración. El proyecto no depende de archivos estáticos (el CSS está dentro de `base.html`). Para ver el panel `/admin/` con estilos en pruebas:

```bash
python3 manage.py runserver --insecure
```

---

## 15. Cómo probar el proyecto

```bash
git clone <URL-del-repositorio>
cd festivales-django
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 manage.py migrate
python3 manage.py loaddata gestion/fixtures/datos_pruebas.json
python3 manage.py runserver
```

Abrir `http://127.0.0.1:8000/`. Ahora hay que iniciar sesión para ver las páginas: los usuarios de prueba están en la [sección 18.2](#182-usuarios-de-prueba). El index enlaza las 10 URLs.

El fixture `datos_pruebas.json` contiene los grupos de permisos con sus permisos, los usuarios de prueba, datos de todos los modelos y varias actuaciones sin escenario, para que la URL 9 muestre resultados. Debe cargarse en una base de datos vacía (recién migrada). Si ya hay datos, borrar `db.sqlite3` y repetir `migrate`.

---

## 16. Código no visto en clase (URLs y vistas)

| Elemento | Explicación |
|---|---|
| `include('gestion.urls')` | Incluye las URLs de la app dentro de las del proyecto. |
| `path('', vista, name='x')` | Asocia una URL a una vista. `name` permite usarla con `{% url 'x' %}`. |
| `{% extends %}` y `{% block %}` | Herencia de plantillas: `base.html` define la estructura y cada página rellena sus bloques. |
| `{% url 'nombre' valor %}` | Genera la URL a partir de su `name`, pasando los parámetros en orden. |
| `{% for %} ... {% empty %}` | Bucle de plantilla. El bloque `empty` se muestra si no hay elementos. |
| `forloop.counter` | Contador del bucle, empieza en 1. |
| `get_<campo>_display` | Método que Django crea para campos con `choices`: devuelve el texto legible. |
| `\|date:"d/m/Y"` | Filtro que da formato a una fecha. |
## 17. Plantillas, herencia y archivos estáticos

### 17.1 Estructura de plantillas

| Archivo | Función |
|---|---|
| `gestion/templates/gestion/base.html` | Plantilla base. Incluye el menú y el pie, carga el CSS y el JS y define los bloques `titulo`, `cabecera` y `contenido`. Todas las páginas heredan de ella. |
| `gestion/templates/gestion/includes/menu.html` | Menú de navegación superior con los enlaces de la web. |
| `gestion/templates/gestion/includes/pie.html` | Pie de página. |
| `gestion/templates/gestion/includes/tarjeta_*.html` | Cuerpo de cada bucle `for` de las páginas de lista (ver apartado 17.3). |
| `gestion/templates/gestion/*.html` | Páginas de la web. Cada una pone su título en el bloque `cabecera` y su contenido en el bloque `contenido`. |
| `gestion/templates/gestion/errores/*.html` | Páginas de error 400, 403, 404 y 500. También heredan de `base.html`. |
| `gestion/static/gestion/css/estilos.css` | Estilos de toda la web. |
| `gestion/static/gestion/js/main.js` | JavaScript: marca el enlace activo del menú y muestra el botón "Subir". |
| `gestion/static/gestion/img/logo.svg` | Logotipo del proyecto, que aparece en la cabecera de `base.html`. |

### 17.2 Template tags usados

Se usan 12 template tags diferentes (el requisito pedía al menos 5):

| Tag | Qué hace | Dónde se usa |
|---|---|---|
| `{% if %} ... {% else %} ... {% endif %}` | Condicional. | `includes/tarjeta_festival.html` (festival activo), `includes/tarjeta_actuacion.html`, `includes/tarjeta_entrada.html`, `detalle_festival.html` |
| `{% elif %}` | Segunda condición dentro de un `if`. | `includes/tarjeta_artista.html` y `includes/tarjeta_top_artista.html`: clasifican al artista como Estrella, Consolidado o Emergente según su popularidad. |
| `{% for %} ... {% empty %} ... {% endfor %}` | Bucle; `empty` se muestra si la lista está vacía. | Todas las páginas de lista (`lista_festivales.html`, `top_artistas.html`, `lista_asistentes.html`...) y dentro de las tarjetas (`includes/tarjeta_artista.html`, para las actuaciones y los seguidores). |
| `{% with %} ... {% endwith %}` | Guarda un valor en una variable para no repetir la consulta. | `includes/tarjeta_artista.html` y `includes/tarjeta_top_artista.html`: `{% with perfil=artista.perfil %}`. |
| `{% firstof %}` | Muestra el primer valor que no esté vacío. | `includes/tarjeta_artista.html` y `includes/tarjeta_top_artista.html` (Instagram, con "No indicado" si está vacío); `includes/tarjeta_asistente.html` (teléfono). |
| `{% cycle %}` | Alterna valores en cada vuelta del bucle. | `includes/tarjeta_artista.html`, `includes/tarjeta_top_artista.html` y `includes/tarjeta_asistente.html`: `{% cycle 'fila-par' 'fila-impar' %}` da color alterno a las filas de las tablas. |
| `{% include %}` | Inserta otra plantilla. | `base.html` (menú y pie) y cada página de lista (cuerpo del `for`). |
| `{% extends %}` | Hereda de otra plantilla. | Todas las páginas, incluidas las de error. |
| `{% block %}` | Define una zona que las plantillas hijas rellenan. | `base.html` (`titulo`, `cabecera`, `contenido`) y todas las páginas. |
| `{% url %}` | Genera la dirección de una URL a partir de su `name`. | `includes/menu.html`, `includes/pie.html` y la mayoría de páginas. |
| `{% load static %}` y `{% static %}` | Cargan y generan la dirección de archivos estáticos. | `base.html` (CSS, JS y logo). |
| `{% now %}` | Muestra la fecha actual con el formato indicado. | `includes/pie.html`: `{% now "Y" %}` muestra el año. |
| `{# ... #}` | Comentario de plantilla (no aparece en el HTML). | Todos los `includes/tarjeta_*.html`, para indicar qué variable reciben. |

### 17.3 Bucles `for` refactorizados con `include`

En cada página de lista, el cuerpo del bucle `for` está en una plantilla aparte dentro de `gestion/templates/gestion/includes/`, y el bucle solo la incluye con `{% include %}`. La plantilla incluida ve las mismas variables que la página (la variable del bucle y `forloop`).

| Página de lista | Plantilla incluida en el `for` | Variable que recibe |
|---|---|---|
| `lista_festivales.html` | `includes/tarjeta_festival.html` | `festival` |
| `festivales_por_anio.html` | `includes/tarjeta_festival_anio.html` | `festival` |
| `top_artistas.html` | `includes/tarjeta_top_artista.html` | `artista` y `forloop.counter` |
| `artistas_por_genero.html` | `includes/tarjeta_artista.html` | `artista` |
| `lista_asistentes.html` | `includes/tarjeta_asistente.html` | `asistente` |
| `entradas_festival.html` | `includes/tarjeta_entrada.html` | `entrada` |
| `actuaciones_sin_escenario.html` | `includes/tarjeta_actuacion.html` | `actuacion` |
| `estadisticas_entradas.html` | `includes/tarjeta_entrada_cara.html` | `entrada` y `forloop.counter` |

### 17.4 Operadores usados en los `if`

Se usan 10 operadores diferentes (el requisito pedía al menos 5):

| Operador | Qué hace | Dónde se usa |
|---|---|---|
| `>=` | Mayor o igual | `includes/tarjeta_artista.html` y `includes/tarjeta_top_artista.html`: `{% if artista.popularidad >= 80 %}Estrella{% elif artista.popularidad >= 50 %}...` |
| `>` | Mayor que | `includes/tarjeta_festival.html`: `{% if festival.aforo > 15000 %}` muestra "Gran festival". |
| `<` | Menor que | `includes/tarjeta_festival.html`: `{% elif festival.aforo < 1000 %}` muestra "Festival íntimo". `includes/tarjeta_asistente.html`: `asistente.carnet.puntos < 100`. |
| `==` | Igual a | `includes/tarjeta_entrada_cara.html`: `{% if entrada.tipo == 'vip' %}` añade "★ VIP". |
| `!=` | Distinto de | `includes/tarjeta_festival.html`: `{% if festival.aforo != festival.recinto.capacidad %}` indica la capacidad del recinto cuando no coincide con el aforo. |
| `and` | Se cumplen las dos condiciones | `includes/tarjeta_artista.html` y `includes/tarjeta_top_artista.html`: `{% if perfil.contrato_exclusivo and artista.popularidad >= 80 %}` muestra "Artista destacado". |
| `or` | Se cumple alguna de las dos | `includes/tarjeta_asistente.html`: `{% if asistente.carnet.puntos < 100 or not asistente.carnet.activo %}` muestra "carnet básico o inactivo". |
| `not` | Niega una condición | `includes/tarjeta_festival.html`: `{% if not festival.activo %}` muestra "(no activo)". `includes/tarjeta_asistente.html`: `not asistente.carnet.activo`. |
| `is` | Es exactamente el mismo valor | `includes/tarjeta_actuacion.html`: `{% if actuacion.escenario is None %}Sin asignar{% else %}...` |
| `is not` | No es exactamente el mismo valor | `includes/tarjeta_artista.html` y `includes/tarjeta_top_artista.html`: `{% if actuacion.escenario is not None %}` en la tabla de actuaciones. |

### 17.5 Formato de fechas y horas

En `festivales/settings.py` el idioma es `LANGUAGE_CODE = 'es-es'`, la zona horaria es `TIME_ZONE = 'Europe/Madrid'` y `USE_TZ = True`. Con esto, las fechas con hora se guardan en UTC en la base de datos y se muestran en hora de Madrid.

| Tipo de dato | Campos | Formato | Ejemplo | Dónde se usa |
|---|---|---|---|---|
| `DateField` | `fecha_inicio` y `fecha_fin` (Festival), `fecha_nacimiento` (Asistente), `fecha_formacion` (Artista) | `\|date:"d/m/Y"` | 26/11/2026 | `detalle_festival.html` y los `includes/tarjeta_*.html` de festival, asistente, entrada, artista y actuación |
| `DateTimeField` con hora | `fecha_hora` (Actuacion), `fecha_compra` (Entrada) | `\|date:"d/m/Y H:i"` | 26/11/2026 21:30 | `detalle_festival.html`, `includes/tarjeta_artista.html`, `includes/tarjeta_top_artista.html`, `includes/tarjeta_festival_anio.html`, `includes/tarjeta_actuacion.html`, `includes/tarjeta_asistente.html`, `includes/tarjeta_entrada.html`, `includes/tarjeta_entrada_cara.html` |
| `DateTimeField` solo la fecha | `fecha_alta` (PerfilArtista), `fecha_emision` (CarnetAsistente) | `\|date:"d/m/Y"` | 20/10/2026 | `includes/tarjeta_artista.html`, `includes/tarjeta_top_artista.html`, `includes/tarjeta_asistente.html`, `includes/tarjeta_entrada.html` |
| `DurationField` | `duracion` (Actuacion) | `\|duracion_hm` (filtro propio) | 1 h 30 min | `detalle_festival.html`, `includes/tarjeta_artista.html`, `includes/tarjeta_top_artista.html`, `includes/tarjeta_festival_anio.html`, `includes/tarjeta_actuacion.html` |
| Fecha actual | (no es un campo) | `{% now "Y" %}` | 2026 | `includes/pie.html` |

Django no tiene ningún filtro para mostrar una duración (`timedelta`) y la enseñaba como `1:30:00`. Por eso se creó un filtro propio.

#### Filtro propio `duracion_hm`

Está en `gestion/templatetags/formatos.py`. Para usarlo hay que escribir `{% load formatos %}` al principio de cada plantilla que lo utilice. Si se arranca el servidor antes de crear la carpeta `templatetags`, hay que reiniciarlo.

| Código | Qué hace |
|---|---|
| `gestion/templatetags/` con un `__init__.py` | Carpeta donde Django busca los filtros y tags propios. El archivo `__init__.py` la convierte en un paquete de Python. |
| `register = template.Library()` | Crea el registro donde se anotan los filtros propios. |
| `@register.filter` | Decorador que convierte la función en un filtro de plantilla. El nombre del filtro es el de la función. |
| `duracion.total_seconds()` | Método de `timedelta` que devuelve la duración completa en segundos. |
| `divmod(minutos_totales, 60)` | Devuelve a la vez el cociente y el resto de la división: aquí, las horas y los minutos sobrantes. |
| `f'{horas} h {minutos} min'` | f-string: inserta el valor de las variables dentro del texto. |
### 17.6 Template filters usados

Se usan 14 filtros diferentes (el requisito pedía al menos 10): 13 de Django y 1 propio.

| Filtro | Qué hace | Ejemplo | Dónde se usa |
|---|---|---|---|
| `date` | Da formato a una fecha. | `{{ festival.fecha_inicio\|date:"d/m/Y" }}` | Todas las fechas del proyecto (ver apartado 17.5). |
| `default` | Muestra un valor alternativo si el dato está vacío. | `{{ artista.biografia\|default:"Sin biografía" }}` | `includes/tarjeta_artista.html`, `includes/tarjeta_top_artista.html` y `estadisticas_entradas.html` (importes a 0 si no hay datos). |
| `floatformat` | Redondea un número a los decimales indicados. | `{{ estadisticas.precio_medio\|floatformat:2 }}` | `estadisticas_entradas.html` (precio medio). |
| `duracion_hm` | **Filtro propio.** Convierte una duración en horas y minutos. | `{{ actuacion.duracion\|duracion_hm }}` | `detalle_festival.html` y los includes de artista, top artista, festival por año y actuación. |
| `truncatechars` | Corta un texto largo a un máximo de caracteres y añade `…`. | `{{ festival.descripcion\|truncatechars:120 }}` | `includes/tarjeta_festival.html` (descripción en la lista de festivales). |
| `length` | Cuenta los elementos de una lista. | `{{ festival.patrocinadores.all\|length }}` | `includes/tarjeta_festival.html` (resumen de patrocinadores y escenarios). |
| `pluralize` | Añade la terminación del plural si el número no es 1. | `patrocinador{{ p\|pluralize:"es" }}` | `includes/tarjeta_festival.html`. |
| `urlize` | Convierte una dirección web en un enlace. | `{{ perfil.web\|urlize }}` | `includes/tarjeta_festival.html` (web de los patrocinadores), `includes/tarjeta_artista.html` y `includes/tarjeta_top_artista.html` (web del perfil). |
| `upper` | Pone el texto en mayúsculas. | `{{ asistente.apellidos\|upper }}` | `includes/tarjeta_asistente.html` (apellidos). |
| `title` | Pone la primera letra de cada palabra en mayúscula. | `{{ asistente.nombre\|title }}` | `includes/tarjeta_asistente.html` (nombre). |
| `lower` | Pone el texto en minúsculas. | `{{ asistente.email\|lower }}` | `includes/tarjeta_asistente.html` (email). |
| `timesince` | Indica el tiempo transcurrido desde una fecha. | `hace {{ asistente.carnet.fecha_emision\|timesince }}` | `includes/tarjeta_asistente.html` (antigüedad del carnet). |
| `yesno` | Convierte un booleano en texto. | `{{ asistente.carnet.activo\|yesno:"Sí,No" }}` | `includes/tarjeta_asistente.html` (carnet activo). |
| `linebreaksbr` | Convierte los saltos de línea de un texto en `<br>`. | `{{ artista.biografia\|linebreaksbr }}` | `includes/tarjeta_artista.html` y `includes/tarjeta_top_artista.html` (biografía). |

Se pueden encadenar varios filtros: `{{ artista.biografia\|default:"Sin biografía"\|linebreaksbr }}` aplica primero `default` y después `linebreaksbr`.

En la lista de festivales la descripción se corta a 120 caracteres con `truncatechars`; la descripción completa se ve en la página de detalle de cada festival.### 17.7 Código nuevo no visto en clase (archivos estáticos, rutas y JavaScript)

#### Archivos estáticos en las plantillas

| Código | Qué hace |
|---|---|
| `{% load static %}` | Activa el tag `{% static %}` en esa plantilla. Va en la primera línea de `base.html`. |
| `{% static 'gestion/css/estilos.css' %}` | Genera la dirección de un archivo estático (`/static/gestion/css/estilos.css`). Se usa para el CSS, el JS y el logo. |
| `gestion/static/gestion/...` | Carpeta de estáticos de la app. Se repite el nombre `gestion` para evitar choques con archivos de otras apps. |
| `<script src="..." defer>` | `defer` hace que el navegador cargue el JS sin bloquear la página y lo ejecute cuando el HTML ya está listo. |
| `<img src="..." alt="...">` | Muestra una imagen. `alt` es el texto que se lee si la imagen no carga y el que usan los lectores de pantalla. |

#### Servir los estáticos con `DEBUG = False` (`festivales/urls.py`)

Con `DEBUG = False`, `runserver` no sirve archivos estáticos. Para que la web se vea con estilos sin opciones especiales, se añadió una ruta propia:

```python
re_path(r'^static/(?P<path>.*)$', serve,
        {'document_root': settings.BASE_DIR / 'gestion' / 'static'}),
```

| Código | Qué hace |
|---|---|
| `from django.views.static import serve` | Vista de Django que devuelve un archivo desde una carpeta. |
| `re_path(r'^static/(?P<path>.*)$', ...)` | Ruta con expresión regular. `(?P<path>.*)` captura el resto de la dirección (`gestion/css/estilos.css`) y se la pasa a `serve` como `path`. |
| `document_root` | Carpeta de la que `serve` coge los archivos. |
| `settings.BASE_DIR / 'gestion' / 'static'` | Ruta a esa carpeta. La `/` une partes de una ruta (es de `pathlib`). |

Para producción real se usaría un servidor web (como Nginx) o la librería `whitenoise`; esta ruta es solo para poder probar el proyecto con `runserver`.

#### JavaScript (`gestion/static/gestion/js/main.js`)

| Código | Qué hace |
|---|---|
| `window.location.pathname` | Dirección de la página actual (por ejemplo `/festivales/`). |
| `document.querySelectorAll('.menu a')` | Devuelve todos los enlaces del menú. |
| `enlaces.forEach(function (enlace) {...})` | Recorre cada enlace. |
| `enlace.getAttribute('href')` | Lee el destino de un enlace. |
| `classList.add('activo')` | Añade la clase CSS `activo` al elemento. |
| `document.createElement('button')` | Crea un elemento nuevo (el botón "Subir"). |
| `document.body.appendChild(boton)` | Añade ese elemento al final de la página. |
| `addEventListener('click', ...)` | Ejecuta una función cuando se hace clic. Con `'scroll'` lo hace al desplazar la página. |
| `window.scrollTo({ top: 0, behavior: 'smooth' })` | Sube al principio de la página con una animación suave. |
| `window.scrollY` | Cuántos píxeles se ha bajado la página. |
| `condición ? valor1 : valor2` | Operador ternario: devuelve `valor1` si se cumple la condición y `valor2` si no. |

#### CSS destacado (`gestion/static/gestion/css/estilos.css`)

| Código | Qué hace |
|---|---|
| `display: flex` | Coloca los elementos hijos en una fila. En el menú y en la cabecera. |
| `.menu li:hover > ul { display: block; }` | Muestra el submenú al pasar el ratón por encima del elemento. |
| `position: absolute` y `position: fixed` | Colocan un elemento en un punto concreto: relativo a su elemento padre (submenús) o a la ventana (botón "Subir"). |
| `.fila-impar { ... }` | Color de las filas alternas de las tablas; la clase la reparte el tag `{% cycle %}`. |

---

## 18. Usuarios, login y permisos

La aplicación tiene **dos tipos de usuario** claramente diferenciados, además del administrador. Se usa el sistema que trae Django (usuarios, grupos y permisos), sin cambiar el modelo `User`. El tipo de usuario lo da el **grupo** al que pertenece: `Organizadores` o `Asistentes`.

### 18.1 Tipos de usuario y a qué puede acceder cada uno

| | Organizador | Asistente |
|---|---|---|
| Qué es | Quien gestiona festivales | Quien compra entradas |
| Datos al registrarse | Empresa, CIF y teléfono (modelo `Organizador`) | Nombre, apellidos, fecha de nacimiento y teléfono (modelo `Asistente`) |
| Grupo de permisos | `Organizadores` (22 permisos) | `Asistentes` (9 permisos) |
| Se ve en la cabecera como | El nombre de su empresa | Su nombre completo |

**Qué puede hacer cada uno con cada modelo:**

| Modelo | Organizador | Asistente |
|---|---|---|
| Festivales | Crear, ver, editar y eliminar **los suyos** | Solo ver (todos) |
| Escenarios | Crear, ver, editar y eliminar **los suyos**, solo en sus festivales | Solo ver |
| Artistas | Crear, ver, editar y eliminar **los suyos** | Solo ver |
| Patrocinadores | Crear, ver, editar y eliminar **los suyos** | Solo ver |
| Entradas | Crear, ver, editar y eliminar las **de sus festivales** | Comprar (crear) **solo a su nombre**, ver y cancelar (eliminar) **las suyas**. No puede editar |
| Asistentes | Crear y ver (los que ha creado y los que tienen entradas de sus festivales). No puede editar ni eliminar | Ver y editar **solo su propio perfil** |
| Páginas de consulta (URLs 2 a 10) | Puede verlas con sesión iniciada | Puede verlas con sesión iniciada |
| Panel de administración `/admin/` | Sin acceso | Sin acceso |

El **administrador** (superusuario) puede hacerlo todo, también en las vistas de la aplicación, y gestiona los datos desde `/admin/`.

Una persona **sin sesión iniciada** solo puede ver el inicio, el login, el registro y el reinicio de contraseña. Cualquier otra dirección la lleva al login (`/login/?next=...`) y, tras entrar, la devuelve a la página que quería ver.

Si un usuario con sesión intenta algo para lo que no tiene permiso (por ejemplo, un asistente que escribe en la barra de direcciones `/crud/festivales/nuevo/`, o un organizador que edita un festival de otro), ve la página de error **403**.

### 18.2 Usuarios de prueba

El fixture `datos_pruebas.json` los crea. La contraseña de todos es `Festivales2026*`.

| Usuario | Tipo | Detalle |
|---|---|---|
| `admin` | Administrador | Acceso a `/admin/` |
| `organizador1` | Organizador | Sonidos del Sur S.L. Tiene 6 festivales |
| `organizador2` | Organizador | Eventos Norte S.A. Tiene los otros 6 festivales |
| `asistente1` | Asistente | Tiene 4 entradas |
| `asistente2` | Asistente | Tiene 4 entradas |

**Importante:** el fixture carga también los **grupos de permisos y sus permisos**. Sin ellos los usuarios no tendrían permisos y la aplicación no funcionaría. Se carga en una base de datos recién migrada:

```bash
python3 manage.py migrate
python3 manage.py loaddata gestion/fixtures/datos_pruebas.json
```

Cargarlo dos veces no duplica grupos ni usuarios, porque se identifican por su nombre (claves naturales).

El comando `python3 manage.py crear_grupos` crea los mismos grupos con sus permisos. Solo hace falta si no se ha cargado el fixture; el registro de usuarios lo ejecuta solo si los grupos no existen.

### 18.3 Cómo se cumple cada requisito

| Requisito | Dónde está |
|---|---|
| Dos tipos de usuario | Grupos `Organizadores` y `Asistentes` (`gestion/management/commands/crear_grupos.py`) |
| Permisos y login en cada vista | Decoradores `@login_required` y `@permission_required` en `gestion/views.py`. El control de propietario, con `comprobar_propietario` (`gestion/permisos.py`) |
| Permisos y login en cada plantilla | `{% if user.is_authenticated %}` y `{% if perms.gestion.add_festival %}` en el menú, el inicio, las listas, las filas y los formularios. El filtro `puede_modificar` (`gestion/templatetags/permisos_tags.py`) |
| 4 variables en la sesión | `nombre_mostrar`, `rol`, `email` y `hora_login`. Se guardan en `guardar_datos_sesion` (`gestion/views_usuarios.py`), se ven siempre en la cabecera y `logout()` las borra |
| Registro de cada tipo con validaciones | `RegistroOrganizadorForm` y `RegistroAsistenteForm` (`gestion/forms.py`). Cada tipo recibe su grupo y su perfil |
| Login y logout | `/login/` y `/logout/` (`LoginForm` y `gestion/views_usuarios.py`) |
| Select que cambia según el usuario | Ver 18.5 |
| El usuario que crea queda guardado | Campo `creado_por` en 6 modelos. La función `guardar_con_creador` lo rellena con `request.user` en todas las vistas de crear |
| Búsqueda filtrada por el usuario | Ver 18.5 |
| Reinicio de contraseña | Ver 18.6 |

### 18.4 Registro: validaciones

Los dos formularios comparten estas validaciones (clase `RegistroBaseForm`):

| Campo | Validación |
|---|---|
| Nombre de usuario | Mínimo 4 caracteres; solo letras, números y `. _ -`; no repetido (sin distinguir mayúsculas) |
| Email | Se guarda en minúsculas; no puede estar ya registrado como usuario ni como asistente |
| Contraseña | Las dos coinciden y cumplen los validadores de Django (mínimo 8 caracteres, no común, no solo números, no parecida al usuario) |

Cada tipo añade las suyas:

| Tipo | Campo | Validación |
|---|---|---|
| Organizador | Empresa | Mínimo 3 caracteres |
| Organizador | CIF | Formato letra + 7 números + número o letra final; no repetido |
| Organizador | Teléfono | Opcional; de 9 a 14 números, con `+` opcional |
| Asistente | Nombre y apellidos | Mínimo 2 caracteres; solo letras, espacios y guiones |
| Asistente | Fecha de nacimiento | No puede ser futura; mínimo 16 años |
| Asistente | Teléfono | Opcional; de 9 a 14 números, con `+` opcional |

En el **login** se comprueba que el usuario no tenga espacios y que usuario y contraseña sean correctos. El mensaje de error es el mismo si falla uno u otro, para no revelar si el usuario existe.

### 18.5 Qué ve cada usuario: desplegables y búsquedas

Las funciones de `gestion/permisos.py` devuelven los datos ya filtrados según el usuario.

**Desplegables (ManyToOne y ManyToMany) que cambian según el usuario:**

| Formulario | Campo | Qué se ve |
|---|---|---|
| Entrada | Asistente (ManyToOne) | El asistente solo se ve a sí mismo, sin opción vacía. El organizador y el administrador ven todos |
| Entrada | Festival (ManyToOne) | El organizador solo ve sus festivales |
| Escenario | Festival (ManyToOne) | El organizador solo ve sus festivales |
| Festival | Patrocinadores (ManyToMany) | El organizador solo ve los patrocinadores que creó |

Los formularios reciben `usuario=request.user` y cambian el `queryset` del campo en su `__init__`. Aunque alguien manipule el formulario enviado, Django rechaza una opción que no está en el `queryset`.

**Búsquedas filtradas por el usuario:**

| Listado | Organizador ve | Asistente ve |
|---|---|---|
| Festivales, artistas, patrocinadores, escenarios | Solo los suyos | Todos |
| Entradas | Las de sus festivales | Solo las suyas |
| Asistentes | Los que creó y los que compraron entradas de sus festivales | Solo su perfil |

Los filtros del buscador (nombre, fecha, estado...) se aplican **encima** de este filtro, así que nunca devuelven datos de otro usuario. Lo mismo ocurre con las entradas y asistentes que muestran las URLs 3, 5, 8 y 10.

### 18.6 Reinicio de contraseña

| Dirección | Qué hace |
|---|---|
| `/password/reset/` | Pide el email |
| `/password/reset/enviado/` | Avisa de que se ha enviado el correo |
| `/password/reset/<uidb64>/<token>/` | Enlace del correo: formulario de la contraseña nueva |
| `/password/reset/completado/` | Confirma el cambio |

Como en local no se pueden enviar correos, en `festivales/settings.py` el ajuste `MAILERS` usa un backend que **escribe el correo en la terminal** donde funciona `runserver`. Ahí aparece el enlace de recuperación, que se copia y se abre en el navegador.

El backend de consola de Django escribe el correo codificado y **parte el enlace en dos líneas**, con un `=` al final, lo que lo rompe al copiarlo. Por eso el proyecto usa uno propio (`gestion/correo.py`) que imprime el correo tal cual.

Cómo probarlo:

1. Abrir `/login/` y pulsar "¿Has olvidado tu contraseña?".
2. Escribir el email de un usuario (por ejemplo `asistente1@festivales.local`).
3. Copiar el enlace que aparece en la terminal de `runserver` y abrirlo.
4. Escribir la contraseña nueva. Se validan las mismas reglas que en el registro.

El enlace solo sirve una vez. Si el email no existe, la respuesta es la misma pero no se envía nada, para no revelar qué emails existen.

---

## 19. Código no visto en clase (usuarios, login y permisos)

### Modelos, grupos y comandos

| Elemento | Explicación |
|---|---|
| `settings.AUTH_USER_MODEL` | Nombre del modelo de usuario del proyecto. Se usa en las relaciones para no escribir `User` a mano. |
| `editable=False` | El campo no sale en los formularios ni en el admin. `creado_por` se rellena solo desde la vista. |
| `on_delete=models.SET_NULL` | Si se borra el usuario, el registro se conserva y el campo queda vacío. Necesita `null=True`. |
| `related_name="+"` | No crea la relación inversa. |
| `Group` y `Permission` | Modelos de Django: un grupo reúne permisos y los usuarios del grupo los heredan. Cada modelo tiene 4 permisos: `add_`, `change_`, `delete_` y `view_`. |
| `BaseCommand` | Clase para crear comandos propios; el código va en `handle`. |
| `get_or_create` | Busca el grupo y lo crea si no existe, así el comando se puede repetir. |
| `grupo.permissions.set(lista)` | Sustituye los permisos del grupo por los indicados. |
| `content_type__app_label` | Filtro que atraviesa la relación con `ContentType` para buscar los permisos de la app `gestion`. |

### Registro

| Elemento | Explicación |
|---|---|
| `forms.Form` (frente a `ModelForm`) | Formulario sin modelo asociado. Aquí un solo formulario crea un `User` y su perfil. |
| Herencia entre formularios | `RegistroOrganizadorForm` y `RegistroAsistenteForm` heredan los campos y validaciones de `RegistroBaseForm`. |
| `field_order` | Lista que fija el orden de los campos cuando se hereda. |
| `PasswordInput` | Widget que oculta lo que se escribe. |
| `SelectDateWidget` | Widget que muestra la fecha como tres desplegables (día, mes y año). |
| `User.objects.create_user` | Crea el usuario cifrando la contraseña. |
| `validate_password` | Aplica los validadores de `AUTH_PASSWORD_VALIDATORS`. |
| `usuario.groups.add(grupo)` | Mete al usuario en un grupo. |
| `call_command('crear_grupos')` | Ejecuta un comando de Django desde el código. |
| `@transaction.atomic` | Si algo falla al guardar, no se guarda nada a medias. |
| `__iexact` | Compara sin distinguir mayúsculas de minúsculas. |
| `add_error` | Añade un error a un campo concreto desde `clean()`. |

### Login, logout y sesión

| Elemento | Explicación |
|---|---|
| `authenticate` | Comprueba usuario y contraseña; devuelve el usuario o `None`. |
| `login` y `logout` | Inician y cierran la sesión. `logout` borra la sesión entera, incluidas las variables guardadas. |
| `request.session['clave'] = valor` | Guarda un dato en la sesión del usuario. Vive en el servidor y la cookie solo guarda un identificador. |
| `request.user.is_authenticated` | `True` si el usuario ha iniciado sesión. |
| El parámetro `next` | Dirección a la que volver tras el login. |
| `url_has_allowed_host_and_scheme` | Comprueba que `next` apunta a este mismo sitio, para que nadie redirija a una web externa. |
| `timezone.localtime()` y `strftime` | Hora actual en la zona horaria del proyecto y su formato de texto. |
| `hasattr(usuario, 'organizador')` | Con una relación OneToOne, comprueba si el usuario tiene ese perfil. |
| `.groups.filter(name=...).exists()` | Comprueba si el usuario pertenece a un grupo. |

### Permisos en vistas y plantillas

| Elemento | Explicación |
|---|---|
| `@login_required` | La vista exige sesión iniciada; si no, redirige a `LOGIN_URL` con `?next=`. |
| `@permission_required('gestion.add_festival', raise_exception=True)` | La vista exige ese permiso; si falta, devuelve el error 403 en vez de redirigir. |
| `PermissionDenied` | Excepción que Django convierte en el error 403. |
| `formulario.save(commit=False)` | Devuelve el objeto sin guardarlo, para rellenar `creado_por` antes. |
| `formulario.save_m2m()` | Guarda las relaciones ManyToMany, que con `commit=False` quedan pendientes. |
| `isinstance(objeto, Entrada)` | Comprueba de qué clase es un objeto. |
| `creado_por_id` | Valor de la clave foránea sin hacer otra consulta. |
| `{% if user.is_authenticated %}` | En una plantilla, comprueba si hay sesión iniciada. |
| `{% if perms.gestion.add_festival %}` | En una plantilla, comprueba si el usuario tiene ese permiso. |
| `{% load permisos_tags %}` | Carga los filtros propios; hay que ponerlo en cada plantilla que los use. |
| `@register.filter` | Convierte una función en filtro de plantilla: `{% if user\|puede_modificar:festival %}`. |

### Desplegables y búsquedas por usuario

| Elemento | Explicación |
|---|---|
| `def __init__(self, *args, usuario=None, **kwargs)` | El formulario recibe un argumento extra con el usuario. |
| `self.fields['campo'].queryset = ...` | Cambia las opciones que muestra un desplegable. |
| `empty_label = None` | Quita la opción vacía del desplegable. |
| `Q(a) \| Q(b)` | Condición OR en un filtro. |
| `.values('asistente_id')` y `pk__in=` | Subconsulta: los asistentes cuyo id está en la lista que devuelve otra consulta. |
| `.none()` | QuerySet vacío. |
| `values_list('pk', flat=True)` | Lista de valores sueltos en vez de objetos. |

### Reinicio de contraseña y fixtures

| Elemento | Explicación |
|---|---|
| `PasswordResetView`, `PasswordResetDoneView`, `PasswordResetConfirmView`, `PasswordResetCompleteView` | Las 4 vistas de Django para reiniciar la contraseña. Con `.as_view(template_name=...)` se les indica nuestra plantilla. |
| `uid` y `token` | Datos del enlace del correo: el usuario codificado y un código de un solo uso que caduca. |
| `{{ protocol }}://{{ domain }}` | Variables del correo que forman el principio del enlace. |
| `MAILERS` | Ajuste de Django 6.1 que indica el backend de correo. |
| Backend de consola | En vez de enviar el correo, lo escribe en la terminal. |
| `--natural-foreign` y `--natural-primary` | Al volcar datos, usan el nombre (grupo, usuario, permiso) en vez de un número. Por eso cargar el fixture dos veces no duplica nada. |
| `dumpdata auth.group auth.user gestion` | Volcado de los grupos con sus permisos, los usuarios y los datos de la app. |


---

## 20. API REST

| URL | Autenticación | Filtro |
|---|---|---|
| `/api/festivales/` | OAuth 2 | |
| `/api/festivales/mejorado/` | OAuth 2 | `?nombre=` |
| `/api/artistas/` | OAuth 2 | `?popularidad=` (mínima) |
| `/api/patrocinadores/` | OAuth 2 | `?aportacion=` (mínima) |
| `/api/entradas/` | JWT | `?tipo=general\|vip\|abono` |

Cliente: https://github.com/diegomartinezmorenoal-del/festivales-cliente

### Usuarios (despliegue)

| Tipo | Usuario | Contraseña |
|---|---|---|
| Administrador | `admin` | `Sevilla1905` |
| Organizador | `organizador1` | `Sevilla1905` |
| Asistente | `asistente1` | `Sevilla1905` |

### Despliegue en PythonAnywhere
Crear la web app (Manual configuration, Python 3.13), ejecutar `bash desplegar.sh` y configurar en la pestaña Web el virtualenv y `/static/` como indica el script.

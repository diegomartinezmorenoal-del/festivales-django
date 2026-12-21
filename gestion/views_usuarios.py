from django.contrib import messages
from django.contrib.auth import login, logout
from django.shortcuts import render, redirect
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import RegistroOrganizadorForm, RegistroAsistenteForm, LoginForm
from .permisos import rol_de, nombre_para_mostrar


def elegir_registro(request):
    # Página de registro: ofrece elegir el tipo de cuenta (organizador o
    # asistente). Si el usuario ya ha iniciado sesión, lo manda al inicio.
    if request.user.is_authenticated:
        return redirect('index')
    return render(request, 'gestion/usuarios/elegir_registro.html')


def registro_organizador(request):
    # Registro de un usuario de tipo organizador. En GET muestra el
    # formulario vacío; en POST valida los datos, crea el usuario y su perfil,
    # y redirige al login con un mensaje. Si hay errores, vuelve a mostrar el
    # formulario con los errores de validación.
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == 'POST':
        formulario = RegistroOrganizadorForm(request.POST)
        if formulario.is_valid():
            usuario = formulario.save()
            messages.success(
                request,
                f'Cuenta de organizador "{usuario.username}" creada correctamente. Ya puedes iniciar sesión.',
            )
            return redirect('login')
    else:
        formulario = RegistroOrganizadorForm()
    contexto = {
        'formulario': formulario,
        'titulo': 'Registro de organizador',
        'tipo_cuenta': 'organizador',
    }
    return render(request, 'gestion/usuarios/registro.html', contexto)


def registro_asistente(request):
    # Registro de un usuario de tipo asistente. Funciona igual que el de
    # organizador, pero pide los datos personales (nombre, apellidos, fecha de
    # nacimiento y teléfono) y crea también su registro de asistente.
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == 'POST':
        formulario = RegistroAsistenteForm(request.POST)
        if formulario.is_valid():
            usuario = formulario.save()
            messages.success(
                request,
                f'Cuenta de asistente "{usuario.username}" creada correctamente. Ya puedes iniciar sesión.',
            )
            return redirect('login')
    else:
        formulario = RegistroAsistenteForm()
    contexto = {
        'formulario': formulario,
        'titulo': 'Registro de asistente',
        'tipo_cuenta': 'asistente',
    }
    return render(request, 'gestion/usuarios/registro.html', contexto)


def guardar_datos_sesion(request, usuario):
    # Guarda en la sesión cuatro datos del usuario. Se muestran siempre en la
    # cabecera de la página y se borran todos al cerrar sesión (logout()).
    request.session['nombre_mostrar'] = nombre_para_mostrar(usuario)
    request.session['rol'] = rol_de(usuario)
    request.session['email'] = usuario.email
    request.session['hora_login'] = timezone.localtime().strftime('%H:%M')


def login_usuario(request):
    # Inicio de sesión. En GET muestra el formulario; en POST comprueba el
    # usuario y la contraseña, inicia la sesión, guarda en ella los datos del
    # usuario y redirige a la página que se quería visitar (parámetro next) o
    # al inicio. Si el usuario ya ha iniciado sesión, lo manda al inicio.
    if request.user.is_authenticated:
        return redirect('index')
    siguiente = request.POST.get('next') or request.GET.get('next', '')
    if request.method == 'POST':
        formulario = LoginForm(request.POST)
        if formulario.is_valid():
            login(request, formulario.usuario)
            guardar_datos_sesion(request, formulario.usuario)
            messages.success(request, f'Bienvenido/a, {request.session["nombre_mostrar"]}.')
            # Solo se redirige a direcciones de este mismo sitio.
            if siguiente and url_has_allowed_host_and_scheme(
                siguiente, allowed_hosts={request.get_host()}
            ):
                return redirect(siguiente)
            return redirect('index')
    else:
        formulario = LoginForm()
    contexto = {
        'formulario': formulario,
        'titulo': 'Iniciar sesión',
        'siguiente': siguiente,
    }
    return render(request, 'gestion/usuarios/login.html', contexto)


def logout_usuario(request):
    # Cierre de sesión. Solo actúa con POST (desde el botón de la cabecera).
    # logout() borra la sesión entera, incluidas las variables guardadas, y
    # después se redirige al inicio.
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'Has cerrado sesión correctamente.')
    return redirect('index')
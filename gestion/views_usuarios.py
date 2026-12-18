from django.contrib import messages
from django.shortcuts import render, redirect

from .forms import RegistroOrganizadorForm, RegistroAsistenteForm


def elegir_registro(request):
    # Página de registro: ofrece elegir el tipo de cuenta (organizador o
    # asistente). Si el usuario ya ha iniciado sesión, lo manda al inicio.
    if request.user.is_authenticated:
        return redirect('index')
    return render(request, 'gestion/usuarios/elegir_registro.html')


def registro_organizador(request):
    # Registro de un usuario de tipo organizador. En GET muestra el
    # formulario vacío; en POST valida los datos, crea el usuario y su perfil,
    # y redirige al inicio con un mensaje. Si hay errores, vuelve a mostrar el
    # formulario con los errores de validación.
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == 'POST':
        formulario = RegistroOrganizadorForm(request.POST)
        if formulario.is_valid():
            usuario = formulario.save()
            messages.success(
                request, f'Cuenta de organizador "{usuario.username}" creada correctamente.'
            )
            return redirect('index')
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
                request, f'Cuenta de asistente "{usuario.username}" creada correctamente.'
            )
            return redirect('index')
    else:
        formulario = RegistroAsistenteForm()
    contexto = {
        'formulario': formulario,
        'titulo': 'Registro de asistente',
        'tipo_cuenta': 'asistente',
    }
    return render(request, 'gestion/usuarios/registro.html', contexto)
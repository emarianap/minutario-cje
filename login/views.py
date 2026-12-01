from django.shortcuts import render, redirect
from django.views.decorators.csrf import ensure_csrf_cookie
from django.contrib import messages
from usuarios.models import Usuario
from utils import get_user_areas


@ensure_csrf_cookie
def login_view(request):
    # Consumir avisos pendientes de operaciones; conservar solo autenticación.
    avisos_acceso = [
        aviso for aviso in messages.get_messages(request)
        if 'minutario_auth' in (aviso.extra_tags or '').split()
    ]
    if request.method == 'POST':
        username = (request.POST.get('username') or '').strip()
        password = request.POST.get('password', '')

        usuario = Usuario.objects.filter(username=username, is_active=True).first()

        if usuario and usuario.check_password(password):
            request.session['uid'] = usuario.id
            request.session['uname'] = usuario.username

            areas = list(get_user_areas(usuario.username))
            request.session['areas'] = areas
            request.session['area'] = areas[0] if areas else None

            request.session.set_expiry(3600)

            if (usuario.username or "").lower() == 'admin':
                return redirect('usuarios:listar')

            # Inicio personal de mpazos; conserva sus áreas y permisos.
            if (usuario.username or "").lower() == 'mpazos':
                return redirect('minutario')

            if 'da' in areas:
                return redirect('minutarioDA')

            if 'ut' in areas:
                return redirect('minutarioUT')

            if 'lab' in areas:
                return redirect('minutarioLAB')
            
            if 'cesdtys' in areas:
             return redirect('minutarioCESDTyS')

            return redirect('minutario')

        avisos_acceso.append(messages.storage.base.Message(messages.ERROR, 'Usuario o contraseña incorrectos.'))

    return render(request, 'login.html', {'messages': avisos_acceso})


def logout_view(request):
    # Vaciar también avisos almacenados en cookie antes de cerrar la sesión.
    list(messages.get_messages(request))
    request.session.flush()
    messages.success(request, 'Sesión cerrada correctamente.', extra_tags='minutario_auth')
    return redirect('login:login')
# MINUTARIO_INTERFAZ_IOS_V1
from minutario.interfaz import ui_render as render

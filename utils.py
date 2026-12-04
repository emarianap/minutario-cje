from functools import wraps
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.shortcuts import redirect
from usuarios.accesos import RUTAS, areas_usuario, inicio_usuario, es_administrador


def _norm(s: str) -> str:
    return (s or '').strip().lower()


def get_user_areas(username: str) -> set[str]:
    from usuarios.models import Usuario
    usuario = Usuario.objects.filter(username__iexact=(username or '').strip(), is_active=True).first()
    return areas_usuario(usuario) if usuario else set()


def usuario_sesion(request):
    """Consultar la cuenta vigente una vez por petición; la sesión no otorga permisos."""
    if hasattr(request, '_minutario_usuario'):
        return request._minutario_usuario
    from usuarios.models import Usuario
    uid = request.session.get('uid')
    usuario = Usuario.objects.filter(pk=uid, is_active=True).first() if uid else None
    request._minutario_usuario = usuario
    if not usuario:
        if uid:
            request.session.flush()
            messages.error(request, 'Tu sesión ha expirado. Inicia sesión nuevamente.', extra_tags='minutario_auth')
        return None
    areas = [key for key in RUTAS if key in areas_usuario(usuario)]
    for key, value in {'uname': usuario.username, 'areas': areas, 'area': inicio_usuario(usuario)}.items():
        if request.session.get(key) != value:
            request.session[key] = value
    return usuario


def _sin_acceso(request, usuario):
    inicio = inicio_usuario(usuario)
    if inicio:
        messages.error(request, 'No tienes acceso a ese minutario.')
        return redirect(RUTAS[inicio])
    return HttpResponseForbidden('Tu cuenta no tiene minutarios asignados. Contacta a administración.')


def require_login(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not usuario_sesion(request):
            return redirect('login:login')
        return view_func(request, *args, **kwargs)
    return _wrapped


def require_admin(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        usuario = usuario_sesion(request)
        if not usuario:
            return redirect('login:login')
        if not es_administrador(usuario):
            return HttpResponseForbidden('Solo administración puede gestionar usuarios.')
        return view_func(request, *args, **kwargs)
    return _wrapped


def require_area(*allowed_areas: str, allow_admin: bool = True):
    allowed = {_norm(a) for a in allowed_areas}
    def deco(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            usuario = usuario_sesion(request)
            if not usuario:
                return redirect('login:login')
            if allow_admin and _norm(usuario.username) == 'admin':
                return view_func(request, *args, **kwargs)
            if areas_usuario(usuario) & allowed:
                return view_func(request, *args, **kwargs)
            return _sin_acceso(request, usuario)
        return _wrapped
    return deco


def require_minuta_admin(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        usuario = usuario_sesion(request)
        if not usuario:
            return redirect('login:login')
        if not es_administrador(usuario):
            return HttpResponseForbidden('No tienes permiso para realizar esta acción.')
        return view_func(request, *args, **kwargs)
    return _wrapped

# puedes ponerlo en cualquier utils.py de tu proyecto o en el mismo views.py del módulo dep
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def require_login(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.session.get('uid'):
            return redirect('login:login')
        return view_func(request, *args, **kwargs)
    return _wrapped


def require_admin(view_func):
    def wrapper(request, *args, **kwargs):
        username = request.session.get('uname')
        if username != 'admin':
            messages.error(request, 'Acceso denegado: solo el usuario admin puede realizar esta acción.')
            return redirect('/usuarios')  # o donde quieras mandarlo
        return view_func(request, *args, **kwargs)
    return wrapper
# puedes ponerlo en cualquier utils.py de tu proyecto o en el mismo views.py del módulo dep
from functools import wraps
from django.shortcuts import redirect


def require_login(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.session.get('uid'):
            return redirect('login:login')
        return view_func(request, *args, **kwargs)
    return _wrapped

# puedes ponerlo en cualquier utils.py de tu proyecto o en el mismo views.py del módulo dep
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.conf import settings


def _norm(s: str) -> str:
    return (s or "").strip().lower()


def get_user_areas(username: str) -> set[str]:
    """Regresa todas las áreas a las que pertenece el usuario."""
    uname = _norm(username)
    result = set()
    acl = getattr(settings, "AREA_ACL", {})
    for area, users in acl.items():
        normalized = {_norm(u) for u in users}
        if uname in normalized:
            result.add(area.lower())
    return result


def require_login(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.session.get('uid'):
            return redirect('login:login')
        # Asegura 'areas' en sesión
        if not request.session.get('areas') and request.session.get('uname'):
            areas = list(get_user_areas(request.session['uname']))
            request.session['areas'] = areas
            request.session['area'] = areas[0] if areas else None
        return view_func(request, *args, **kwargs)
    return _wrapped


def require_admin(view_func):
    def wrapper(request, *args, **kwargs):
        username = request.session.get('uname')
        if username != 'admin':
            messages.error(request, 'Acceso denegado: solo el usuario admin puede realizar esta acción.')
            return redirect('/usuarios')
        return view_func(request, *args, **kwargs)
    return wrapper


def require_area(*allowed_areas: str, allow_admin: bool = True):
    """
    Restringe acceso a las áreas indicadas.
    Uso: @require_area('da')  o  @require_area('da','ut')
    """
    allowed = {a.lower() for a in allowed_areas}
    def deco(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            uname = request.session.get('uname') or ""
            if not uname:
                return redirect('login:login')

            if allow_admin and _norm(uname) == "admin":
                return view_func(request, *args, **kwargs)

            user_areas = set(request.session.get('areas') or [])
            if not user_areas:
                user_areas = get_user_areas(uname)
                request.session['areas'] = list(user_areas)
                request.session['area'] = next(iter(user_areas), None)

            if user_areas & allowed:
                return view_func(request, *args, **kwargs)

            messages.error(request, "Acceso denegado.")
            return redirect('minutario')  # o tu 403
        return _wrapped
    return deco

def require_minuta_admin(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        usuario = (request.session.get("uname") or "").lower()

        if usuario not in ("mpazos", "admin"):
            messages.error(request, "No tienes permiso para realizar esta acción.")

            referer = request.META.get("HTTP_REFERER")
            if referer:
                return redirect(referer)

            return redirect("minutario")

        return view_func(request, *args, **kwargs)

    return _wrapped
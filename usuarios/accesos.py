"""Catálogo de minutarios y compatibilidad con los accesos anteriores."""
from django.conf import settings

MINUTARIOS = (
    ('general', 'General'), ('da', 'DA'), ('lab', 'LAB'),
    ('ut', 'UT'), ('cesdtys', 'CESDTyS'),
)
RUTAS = {
    'general': 'minutario', 'da': 'minutarioDA', 'lab': 'minutarioLAB',
    'ut': 'minutarioUT', 'cesdtys': 'minutarioCESDTyS',
}
ADMINISTRADORES = frozenset(('admin', 'mpazos'))


def es_administrador(usuario):
    return (usuario.username or '').strip().lower() in ADMINISTRADORES


def accesos_anteriores(username):
    """General era común a todas las cuentas; admin tenía acceso global."""
    username = (username or '').strip().lower()
    if username == 'admin':
        return set(RUTAS)
    areas = {'general'}
    for area, users in getattr(settings, 'AREA_ACL', {}).items():
        key = str(area).strip().lower()
        if key in RUTAS and username in {str(u).strip().lower() for u in users}:
            areas.add(key)
    return areas


def areas_usuario(usuario):
    if (usuario.username or '').strip().lower() == 'admin':
        return set(RUTAS)
    stored = usuario.minutarios
    if stored is None:
        return accesos_anteriores(usuario.username)
    if not isinstance(stored, list):
        return set()
    return {key for key in stored if isinstance(key, str) and key in RUTAS}


def inicio_usuario(usuario):
    areas = areas_usuario(usuario)
    if usuario.minutario_inicio in areas:
        return usuario.minutario_inicio
    name = (usuario.username or '').strip().lower()
    if name == 'mpazos' and 'general' in areas:
        return 'general'
    for key in ('da', 'ut', 'lab', 'cesdtys', 'general'):
        if key in areas:
            return key
    return None

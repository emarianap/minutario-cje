"""Presentación compartida del Minutario; conserva sus reglas de negocio."""
from urllib.parse import urlsplit

from django.apps import apps
from django.db.models import Q
from django.shortcuts import render as django_render, redirect
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme

from utils import get_user_areas
from usuarios.accesos import RUTAS, ADMINISTRADORES


AREAS = {
    '': ('General', 'general'), 'DA': ('DA', 'da'), 'LAB': ('Laboral', 'lab'),
    'UT': ('UT', 'ut'), 'CESDTyS': ('CESDTyS', 'cesdtys'),
}


def suffix_for_template(name):
    for suffix in sorted(AREAS, key=len, reverse=True):
        if name in ('minutario' + suffix + '.html', 'nuevaminuta' + suffix + '.html', 'detalleminuta' + suffix + '.html'):
            return suffix
    return ''


def back_url(request, suffix):
    home = reverse('minutario' + suffix)
    value = request.POST.get('_return') or request.GET.get('volver') or ''
    if value and url_has_allowed_host_and_scheme(value, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        parsed = urlsplit(value)
        if parsed.path == home:
            return parsed.path + ('?' + parsed.query if parsed.query else '')
    return home


def redirect_back(request, suffix):
    return redirect(back_url(request, suffix))


def filter_queryset(request, qs):
    q = (request.GET.get('q') or '').strip()
    if q:
        condition = Q()
        for field in ('numero_oficio', 'enviado_a', 'dependencia', 'asunto', 'elaboro'):
            condition |= Q(**{field + '__icontains': q})
        qs = qs.filter(condition)
    year = (request.GET.get('year') or '').strip()
    if year.isdigit() and 1 <= int(year) <= 9999:
        qs = qs.filter(fecha__year=int(year))
    elaboro = (request.GET.get('elaboro') or '').strip()
    if elaboro:
        qs = qs.filter(elaboro=elaboro)
    state = request.GET.get('estado')
    if state in ('vigentes', 'cancelados'):
        qs = qs.filter(activa=(state == 'vigentes'))
    return qs


def ui_render(request, template_name, context=None, *args, **kwargs):
    context = dict(context or {})
    suffix = suffix_for_template(template_name)
    label, area_key = AREAS[suffix]
    username = request.session.get('uname') or ''
    areas = set(request.session.get('areas') or get_user_areas(username))
    nav = []
    for key, (title, permission) in AREAS.items():
        if permission in areas:
            nav.append({'label': title, 'url': reverse('minutario' + key), 'selected': key == suffix})
    is_edit = bool(context.get('editando') or context.get('editar'))
    ui = {
        'suffix': suffix, 'area': label, 'navigation': nav,
        'list_url': reverse('minutario' + suffix),
        'new_url': reverse('nuevaminuta' + suffix),
        'edit_route': 'editar_minuta' + suffix,
        'detail_route': 'detalle_minuta' + suffix,
        'cancel_route': 'cancelar_minuta' + suffix,
        'reactivate_route': 'reactivar_minuta' + suffix,
        'delete_route': 'eliminar_ultima_minuta' + suffix,
        # Conservar la visibilidad administrativa exclusiva de mpazos.
        'can_manage': username.lower() == 'mpazos',
        'users_admin': username.lower() in ADMINISTRADORES, 'is_edit': is_edit,
        'back_url': back_url(request, suffix),
        'can_edit_date': is_edit and bool(suffix),
        'types': ['Oficio', 'Tarjeta Informativa', 'Circular'],
        'username': username,
    }
    if template_name.startswith(('minutario', 'nuevaminuta', 'detalleminuta')):
        model = apps.get_model('minutario' + suffix, 'Minuta' + suffix)
        ui['years'] = sorted({str(d.year) for d in model.objects.dates('fecha', 'year')} | {str(timezone.localdate().year)}, reverse=True)
        ui['authors'] = list(model.objects.order_by('elaboro').values_list('elaboro', flat=True).distinct())
        ui['limits'] = {field: model._meta.get_field(field).max_length for field in ('tipo_oficio', 'enviado_a', 'dependencia', 'asunto')}
        minuta = context.get('minuta')
        date = getattr(minuta, 'fecha', None) or timezone.localdate()
        ui['date_value'] = request.POST.get('fecha') if request.method == 'POST' and 'fecha' in request.POST else (date.isoformat() if hasattr(date, 'isoformat') else str(date))
        if context.get('folio_ok'):
            ui['new_id'] = model.objects.filter(numero_oficio=context['folio_ok']).values_list('pk', flat=True).first()
    names = {'q': 'Búsqueda', 'oficio': 'Folio', 'enviado_a': 'Destinatario', 'dependencia': 'Dependencia', 'desde': 'Desde', 'hasta': 'Hasta', 'year': 'Año', 'elaboro': 'Elaboró', 'estado': 'Mostrar'}
    ui['filters'] = []
    for key, title in names.items():
        value = request.GET.get(key)
        if not value:
            continue
        remaining = request.GET.copy()
        remaining.pop(key, None)
        remaining.pop('page', None)
        remaining.pop('export', None)
        query = remaining.urlencode()
        ui['filters'].append({
            'label': title, 'value': value,
            'remove_url': ui['list_url'] + ('?' + query if query else ''),
        })
    ui['filter_count'] = len(ui['filters'])
    ui['filters_open'] = any(request.GET.get(k) for k in ('oficio', 'enviado_a', 'dependencia', 'desde', 'hasta', 'elaboro', 'estado'))
    if template_name not in ('minutario' + suffix + '.html', 'nuevaminuta' + suffix + '.html', 'detalleminuta' + suffix + '.html'):
        first = request.session.get('area')
        if first not in areas:
            first = next((key for key in RUTAS if key in areas), None)
        if first:
            ui['list_url'] = reverse(RUTAS[first])
    context['ui'] = ui
    context['editando'] = is_edit
    return django_render(request, template_name, context, *args, **kwargs)

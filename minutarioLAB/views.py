from datetime import datetime

from django.shortcuts import render, redirect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
from .models import MinutaLAB
from utils import require_login, require_area
from usuarios.models import Usuario
from .models import MinutaSerieLAB


@require_login
@require_area('lab')
def minutarioLAB(request):
    qs = MinutaLAB.objects.all().order_by('-fecha', '-id')

    # --- Parámetros de búsqueda ---
    oficio = (request.GET.get('oficio') or '').strip()
    enviado_a = (request.GET.get('enviado_a') or '').strip()
    dependencia = (request.GET.get('dependencia') or '').strip()
    desde_str = (request.GET.get('desde') or '').strip()
    hasta_str = (request.GET.get('hasta') or '').strip()

    # --- Filtros texto ---
    if oficio:
        qs = qs.filter(numero_oficio__icontains=oficio)
    if enviado_a:
        qs = qs.filter(enviado_a__icontains=enviado_a)
    if dependencia:
        qs = qs.filter(dependencia__icontains=dependencia)

    # --- Filtros por fecha ---
    try:
        desde = datetime.strptime(desde_str, "%Y-%m-%d").date() if desde_str else None
        hasta = datetime.strptime(hasta_str, "%Y-%m-%d").date() if hasta_str else None

        if desde and hasta and desde > hasta:
            desde, hasta = hasta, desde
            messages.info(request, "Se invirtió el rango de fechas para aplicarlo correctamente.")

        if desde:
            qs = qs.filter(fecha__gte=desde)
        if hasta:
            qs = qs.filter(fecha__lte=hasta)
    except ValueError:
        messages.error(request, "Formato de fecha inválido. Usa el selector de fecha.")

    total = qs.count()

    # --- Paginación: 15 por página ---
    page = request.GET.get('page', 1)
    paginator = Paginator(qs, 15)
    try:
        page_obj = paginator.page(page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    # --- Ventana de 3 páginas ---
    window = 3
    current = page_obj.number
    start = max(current - (window // 2), 1)
    end = min(start + window - 1, paginator.num_pages)
    start = max(end - window + 1, 1)
    page_window = range(start, end + 1)

    # --- Preservar filtros en links ---
    params = request.GET.copy()
    params.pop('page', None)
    params.pop('export', None)  # evita duplicar export
    qs_params = params.urlencode()

    # --- Exportar CSV de la página actual (15 registros) ---
    if request.GET.get('export') == 'csv':
        import csv
        from django.http import HttpResponse
        from django.utils.encoding import smart_str
        from datetime import datetime as dt

        filename = f"minutario_p{page_obj.number}_{dt.now().strftime('%Y%m%d_%H%M%S')}.csv"
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'

        # BOM para Excel (UTF-8 con acentos)
        response.write('\ufeff')

        writer = csv.writer(response)
        # Encabezados
        writer.writerow(['FECHA', 'TIPO', 'NO. DE OF', 'ENVIADO A', 'DEPENDENCIA', 'ASUNTO', 'ELABORÓ'])

        # Solo los 15 de la página actual
        for m in page_obj.object_list:
            writer.writerow([
                m.fecha.strftime('%d/%m/%Y') if m.fecha else '',
                smart_str(m.tipo_oficio or ''),
                smart_str(m.numero_oficio or ''),
                smart_str(m.enviado_a or ''),
                smart_str(m.dependencia or ''),
                smart_str(m.asunto or ''),
                smart_str(m.elaboro or ''),
            ])

        return response
    folio_ok = request.session.pop('folio_ok', None)
    context = {
        'minutas': page_obj,
        'page_obj': page_obj,
        'paginator': paginator,
        'page_window': page_window,
        'qs_params': qs_params,
        'total': total,
        'folio_ok': folio_ok,
    }
    return render(request, 'minutarioLAB.html', context)


PREFIX = "CJE"
MIN_DIGITS = 3  # mínimo 3 dígitos (655 → "655", 7 → "007", 1000 → "1000")


def generar_numero_oficio():
    hoy = timezone.localdate()
    year = hoy.year
    with transaction.atomic():
        serie, _ = MinutaSerieLAB.objects.select_for_update().get_or_create(year=year)
        serie.seq += 1
        serie.save(update_fields=["seq"])
        consecutivo = f"{serie.seq:0{MIN_DIGITS}d}"
    return f"{consecutivo}/{year}/{PREFIX}/LAB"


@require_login
@require_area('lab')
def nuevaminutaLAB(request):
    if request.method == 'POST':
        uid = request.session.get('uid')
        usuario = Usuario.objects.filter(id=uid).first()
        if not usuario:
            messages.error(request, 'Tu sesión ha expirado. Inicia sesión nuevamente.')
            return redirect('login:login')

        tipo = (request.POST.get('tipo_oficio') or '').strip()
        if not tipo:
            messages.error(request, 'Selecciona el tipo de oficio.')
            return render(request, 'nuevaminutaLAB.html')  # re-muestra el form

        try:
            m = MinutaLAB(
                fecha=timezone.localdate(),
                enviado_a=(request.POST.get('enviado_a') or '').strip(),
                dependencia=(request.POST.get('dependencia') or '').strip(),
                tipo_oficio=tipo,
                elaboro=usuario.username,
                asunto=(request.POST.get('asunto') or '').strip(),
                numero_oficio=generar_numero_oficio(),
            )
            m.save()
            request.session['folio_ok'] = m.numero_oficio
            return redirect('minutarioLAB')
        except Exception as e:
            messages.error(request, f'Error al guardar la minuta: {e}')
            return render(request, 'nuevaminutaLAB.html')

    return render(request, 'nuevaminutaLAB.html')


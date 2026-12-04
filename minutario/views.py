from datetime import datetime

from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
from .models import Minuta
from usuarios.models import Usuario
from .models import MinutaSerie
from utils import require_login, require_area, require_minuta_admin


@require_login
@require_area('general')
def minutario(request):
    qs = Minuta.objects.all().order_by('-fecha', '-id')
    qs = ui_filter_queryset(request, qs)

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

       # --- Exportar Excel de TODOS los registros filtrados ---
    if request.GET.get('export') == 'xlsx':
        from django.http import HttpResponse
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        from datetime import datetime as dt

        wb = Workbook()
        ws = wb.active
        ws.title = "Minutario"

        # ===== TÍTULO =====
        ws.merge_cells("A1:G1")
        ws["A1"] = "MINUTARIO CJE"
        ws["A1"].font = Font(
            bold=True,
            size=16,
            color="FFFFFF"
        )
        ws["A1"].alignment = Alignment(
            horizontal="center",
            vertical="center"
        )
        ws["A1"].fill = PatternFill(
            "solid",
            fgColor="1F4E78"
        )

        ws.row_dimensions[1].height = 28

        # ===== SUBTÍTULO =====
        ws.merge_cells("A2:G2")
        ws["A2"] = f"Reporte generado: {dt.now().strftime('%d/%m/%Y %H:%M')}"
        ws["A2"].font = Font(
            italic=True,
            color="666666"
        )
        ws["A2"].alignment = Alignment(horizontal="center")

        # ===== ENCABEZADOS =====
        headers = [
            "FECHA",
            "TIPO",
            "NO. DE OF",
            "ENVIADO A",
            "DEPENDENCIA",
            "ASUNTO",
            "ELABORÓ"
        ]

        ws.append([])
        ws.append(headers)

        header_row = 4

        header_fill = PatternFill(
            "solid",
            fgColor="F4B183"
        )

        header_font = Font(
            bold=True,
            color="000000"
        )

        thin = Side(
            style="thin",
            color="D9D9D9"
        )

        border = Border(
            left=thin,
            right=thin,
            top=thin,
            bottom=thin
        )

        for cell in ws[header_row]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(
                horizontal="center",
                vertical="center",
                wrap_text=True
            )
            cell.border = border

        # ===== DATOS =====
        # OJO:
        # usamos qs y NO page_obj.object_list
        # para exportar TODOS los registros filtrados
        for m in qs:
            ws.append([
                m.fecha.strftime("%d/%m/%Y") if m.fecha else "",
                m.tipo_oficio or "",
                m.numero_oficio or "",
                m.enviado_a or "",
                m.dependencia or "",
                m.asunto or "",
                m.elaboro or "",
            ])

        # ===== ESTILO FILAS =====
        for row in ws.iter_rows(min_row=5, max_row=ws.max_row):
            for cell in row:
                cell.border = border
                cell.alignment = Alignment(
                    vertical="top",
                    wrap_text=True
                )

        # ===== ANCHO COLUMNAS =====
        widths = {
            "A": 14,
            "B": 18,
            "C": 18,
            "D": 30,
            "E": 32,
            "F": 60,
            "G": 20,
        }

        for col, width in widths.items():
            ws.column_dimensions[col].width = width

        # ===== CONGELAR ENCABEZADOS =====
        ws.freeze_panes = "A5"

        # ===== FILTROS =====
        ws.auto_filter.ref = f"A4:G{ws.max_row}"

        filename = f"minutario_{dt.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        response["Content-Disposition"] = f'attachment; filename="{filename}"'

        wb.save(response)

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
    return render(request, 'minutario.html', context)


PREFIX = "CJE"
MIN_DIGITS = 3  # mínimo 3 dígitos (655 → "655", 7 → "007", 1000 → "1000")


def generar_numero_oficio():
    hoy = timezone.localdate()
    year = hoy.year
    with transaction.atomic():
        serie, _ = MinutaSerie.objects.select_for_update().get_or_create(year=year)
        serie.seq += 1
        serie.save(update_fields=["seq"])
        consecutivo = f"{serie.seq:0{MIN_DIGITS}d}"
    return f"{PREFIX}/{consecutivo}/{year}"


@require_login
@require_area('general')
def nuevaminuta(request):
    from django.core.exceptions import ValidationError
    m = Minuta(fecha=timezone.localdate())
    if request.method == 'POST':
        usuario = Usuario.objects.filter(id=request.session.get('uid'), is_active=True).first()
        if not usuario:
            messages.error(request, 'Tu sesión ha expirado. Inicia sesión nuevamente.')
            return redirect('login:login')
        for campo in ('tipo_oficio', 'enviado_a', 'dependencia', 'asunto'):
            setattr(m, campo, (request.POST.get(campo) or '').strip())
        m.elaboro = usuario.username
        try:
            if len(m.asunto) > Minuta._meta.get_field('asunto').max_length:
                raise ValidationError('El asunto no puede exceder 500 caracteres.')
            # Validar primero; después guardar contador y minuta en una sola transacción.
            m.full_clean(exclude=['numero_oficio'])
            with transaction.atomic():
                m.numero_oficio = generar_numero_oficio()
                m.full_clean()
                m.save(force_insert=True)
            request.session['folio_ok'] = m.numero_oficio
            return redirect('minutario')
        except ValidationError as exc:
            messages.error(request, ' '.join(exc.messages))
        except Exception:
            import logging
            logging.getLogger(__name__).exception('No se pudo guardar la minuta CJE')
            messages.error(request, 'No se pudo guardar la minuta. No se consumió un nuevo número. Si ya enviaste otra solicitud, revisa el listado antes de repetirla.')
    return render(request, 'nuevaminuta.html', {'minuta': m, 'editando': False})

@require_login
@require_area('general')
@require_minuta_admin
def editar_minuta(request, id):
    from django.core.exceptions import ValidationError
    from django.db.models import Q
    from .folio_admin import es_ultimo_liberable, archivar_operacion

    minuta = get_object_or_404(Minuta, id=id)
    if request.method == 'POST':
        try:
            with transaction.atomic():
                minuta = Minuta.objects.select_for_update().get(pk=id)
                anterior_elaboro = minuta.elaboro
                nuevo_elaboro = (request.POST.get('elaboro') or anterior_elaboro).strip()
                if nuevo_elaboro != anterior_elaboro and not Usuario.objects.filter(
                    username=nuevo_elaboro, is_active=True
                ).exists():
                    raise ValidationError('Selecciona un usuario activo para Elaboró.')
                if nuevo_elaboro != anterior_elaboro:
                    archivar_operacion(
                        'CAMBIAR_ELABORO', request.session.get('uname'),
                        'Corrección administrativa de Elaboró', [minuta],
                        elaboro_nuevo=nuevo_elaboro,
                    )
                for campo in ('enviado_a', 'dependencia', 'tipo_oficio', 'asunto'):
                    setattr(minuta, campo, (request.POST.get(campo) or '').strip())
                minuta.elaboro = nuevo_elaboro
                if len(minuta.asunto) > Minuta._meta.get_field('asunto').max_length:
                    raise ValidationError('El asunto no puede exceder 500 caracteres.')
                minuta.full_clean()
                minuta.save(update_fields=[
                    'enviado_a', 'dependencia', 'tipo_oficio', 'asunto', 'elaboro'
                ])
            messages.success(request, 'Minuta actualizada correctamente.')
            return ui_redirect_back(request, '')
        except ValidationError as exc:
            messages.error(request, ' '.join(exc.messages))
        except OSError:
            messages.error(request, 'No se pudo guardar la constancia. No se aplicaron cambios.')

    usuarios = Usuario.objects.filter(
        Q(is_active=True) | Q(username=minuta.elaboro)
    ).order_by('username')
    return render(request, 'nuevaminuta.html', {
        'minuta': minuta, 'editar': True, 'editando': True,
        'usuarios_elaboro': usuarios,
        'elaboro_sin_usuario': not usuarios.filter(username=minuta.elaboro).exists(),
        'puede_eliminar_ultimo': es_ultimo_liberable(minuta),
    })

@require_login
@require_area('general')
@require_minuta_admin
def cancelar_minuta(request, id):
    if request.method == 'POST':
        with transaction.atomic():
            minuta = get_object_or_404(Minuta.objects.select_for_update(), id=id)
            minuta.activa = False
            minuta.motivo_cancelacion = (request.POST.get('motivo_cancelacion') or '').strip()
            minuta.save(update_fields=['activa', 'motivo_cancelacion'])
        messages.success(request, 'Minuta cancelada correctamente.')
    return ui_redirect_back(request, '')

@require_login
@require_area('general')
@require_minuta_admin
def reactivar_minuta(request, id):
    if request.method == 'POST':
        with transaction.atomic():
            minuta = get_object_or_404(Minuta.objects.select_for_update(), id=id)
            minuta.activa = True
            minuta.motivo_cancelacion = ''
            minuta.save(update_fields=['activa', 'motivo_cancelacion'])
        messages.success(request, 'Minuta reactivada correctamente.')
    return ui_redirect_back(request, '')

# CJE_ADMIN_FOLIOS_V1
@require_login
@require_area('general')
@require_minuta_admin
def eliminar_ultima_minuta(request, id):
    from django.core.exceptions import ValidationError
    from django.db import DatabaseError
    from django.http import HttpResponseNotAllowed
    from .folio_admin import eliminar_y_liberar

    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])
    if request.POST.get('confirmar_no_utilizado') != 'si':
        messages.error(request, 'Confirma que el número no fue utilizado ni comunicado.')
        return redirect('editar_minuta', id=id)
    try:
        numero = eliminar_y_liberar(
            id, request.POST.get('folio_confirmado', ''),
            request.session.get('uname'), request.POST.get('motivo', ''),
        )
    except Minuta.DoesNotExist:
        messages.error(request, 'El registro ya no existe. No se modificó el contador.')
        return redirect('minutario')
    except (ValidationError, MinutaSerie.DoesNotExist) as exc:
        texto = ' '.join(exc.messages) if isinstance(exc, ValidationError) else 'No existe el contador de ese año.'
        messages.error(request, texto)
        return redirect('editar_minuta', id=id)
    except (OSError, DatabaseError):
        import logging
        logging.getLogger(__name__).exception('No se pudo eliminar y liberar la minuta %s', id)
        messages.error(request, 'No se completó la operación. Revisa el registro antes de intentar nuevamente.')
        return redirect('minutario')
    messages.success(request, f'Se eliminó {numero}. Su número quedó disponible para la siguiente minuta de ese año.')
    return redirect('minutario')


# MINUTARIO_INTERFAZ_IOS_V1
from minutario.interfaz import ui_render as render, filter_queryset as ui_filter_queryset, redirect_back as ui_redirect_back

@require_login
@require_area('general')
def detalle_minuta(request, id):
    minuta = get_object_or_404(Minuta, id=id)
    return render(request, 'detalleminuta.html', {'minuta': minuta})

from datetime import datetime

from django.shortcuts import render, redirect
from django.utils import timezone
from .models import Minuta
from utils import require_login
from usuarios.models import Usuario
from django.contrib import messages


@require_login
def minutario(request):
    qs = Minuta.objects.all().order_by('-fecha', '-id')

    # --- Parámetros de búsqueda ---
    oficio = (request.GET.get('oficio') or '').strip()
    enviado_a = (request.GET.get('enviado_a') or '').strip()
    dependencia = (request.GET.get('dependencia') or '').strip()
    desde_str = (request.GET.get('desde') or '').strip()
    hasta_str = (request.GET.get('hasta') or '').strip()

    # --- Filtros texto (case-insensitive) ---
    if oficio:
        qs = qs.filter(numero_oficio__icontains=oficio)
    if enviado_a:
        qs = qs.filter(enviado_a__icontains=enviado_a)
    if dependencia:
        qs = qs.filter(dependencia__icontains=dependencia)

    # --- Filtros por fecha ---
    # Acepta YYYY-MM-DD del <input type="date">
    try:
        if desde_str:
            desde = datetime.strptime(desde_str, "%Y-%m-%d").date()
        else:
            desde = None

        if hasta_str:
            hasta = datetime.strptime(hasta_str, "%Y-%m-%d").date()
        else:
            hasta = None

        # Si ambas existen y están invertidas, las acomodamos
        if desde and hasta and desde > hasta:
            desde, hasta = hasta, desde
            messages.info(request, "Se invirtió el rango de fechas para aplicarlo correctamente.")

        if desde:
            qs = qs.filter(fecha__gte=desde)
        if hasta:
            qs = qs.filter(fecha__lte=hasta)

    except ValueError:
        messages.error(request, "Formato de fecha inválido. Usa el selector de fecha.")
        # Si hay error de fecha, no aplicamos filtros de fecha.

    total = qs.count()

    context = {
        'minutas': qs,
        'total': total,
    }
    return render(request, 'minutario.html', context)


def generar_numero_oficio():
    hoy = timezone.localdate()
    consecutivo = Minuta.objects.filter(fecha__year=hoy.year).count() + 1
    return f"{hoy.year}-{consecutivo:06d}"


@require_login
def nuevaminuta(request):
    if request.method == 'POST':
        # Obtener usuario logueado desde la sesión
        uid = request.session.get('uid')
        usuario = Usuario.objects.filter(id=uid).first()

        # Si no hay usuario, redirigir a login
        if not usuario:
            messages.error(request, 'Tu sesión ha expirado. Inicia sesión nuevamente.')
            return redirect('login:login')

        # Crear la minuta
        m = Minuta(
            fecha=timezone.localdate(),
            enviado_a=request.POST.get('enviado_a', '').strip(),
            dependencia=request.POST.get('dependencia', '').strip(),
            elaboro=usuario.username,  # o usuario si es FK
            asunto=request.POST.get('asunto', '').strip(),
            numero_oficio=generar_numero_oficio(),
        )
        m.save()

        messages.success(request, 'Minuta creada correctamente.')
        return redirect('minutario')

    return render(request, 'nuevaminuta.html')

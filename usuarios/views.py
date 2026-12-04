from django.contrib import messages
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_http_methods

from .accesos import MINUTARIOS, areas_usuario, inicio_usuario, es_administrador
from .forms.UsuarioForm import UsuarioForm
from .models import Usuario
from utils import require_admin
from minutario.interfaz import ui_render as render


@require_admin
@require_http_methods(['GET', 'POST'])
def usuario_crear(request):
    form = UsuarioForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        try:
            with transaction.atomic():
                form.save()
            messages.success(request, 'Usuario creado con sus accesos y minutario de inicio.')
            return redirect('usuarios:listar')
        except IntegrityError:
            form.add_error('username', 'No se pudo guardar. Revisa si ya existe ese usuario.')
    return render(request, 'crearusuario.html', {'form': form, 'title': 'Crear usuario'})


@require_admin
@require_http_methods(['GET', 'POST'])
def usuario_editar(request, pk):
    if request.method == 'POST':
        with transaction.atomic():
            usuario = get_object_or_404(Usuario.objects.select_for_update(), pk=pk)
            form = UsuarioForm(request.POST, instance=usuario)
            if form.is_valid():
                try:
                    with transaction.atomic():
                        form.save()
                    messages.success(request, 'Usuario y accesos actualizados.')
                    return redirect('usuarios:listar')
                except IntegrityError:
                    form.add_error(None, 'No se pudo actualizar la cuenta. Intenta nuevamente.')
    else:
        usuario = get_object_or_404(Usuario, pk=pk)
        form = UsuarioForm(instance=usuario)
    return render(request, 'crearusuario.html', {'form': form, 'title': 'Editar usuario'})


@require_admin
@require_http_methods(['GET'])
def usuario_listar(request):
    q = request.GET.get('q', '').strip()
    usuarios = Usuario.objects.all().order_by('username', 'pk')
    if q:
        usuarios = usuarios.filter(username__icontains=q)
    labels = dict(MINUTARIOS)
    rows = []
    for usuario in usuarios:
        usuario.accesos_etiquetas = [label for key, label in MINUTARIOS if key in areas_usuario(usuario)]
        usuario.inicio_etiqueta = labels.get(inicio_usuario(usuario), 'Sin asignar')
        usuario.cuenta_protegida = es_administrador(usuario) or usuario.pk == request.session['uid']
        rows.append(usuario)
    return render(request, 'listausuarios.html', {'usuarios': rows, 'q': q})


@require_admin
@require_http_methods(['GET', 'POST'])
def usuario_eliminar(request, pk):
    with transaction.atomic():
        queryset = Usuario.objects.select_for_update() if request.method == 'POST' else Usuario.objects.all()
        usuario = get_object_or_404(queryset, pk=pk)
        protegida = es_administrador(usuario) or usuario.pk == request.session['uid']
        error = None
        if request.method == 'POST':
            if protegida:
                messages.error(request, 'Las cuentas de administración y tu propia cuenta no se pueden eliminar.')
                return redirect('usuarios:listar')
            if request.POST.get('confirmar_eliminacion') != 'si':
                error = 'Confirma que deseas eliminar esta cuenta.'
            else:
                username = usuario.username
                usuario.delete()
                messages.success(request, f'Cuenta {username} eliminada. Sus oficios se conservaron.')
                return redirect('usuarios:listar')
    return render(request, 'confirmareliminar.html', {'usuario': usuario, 'cuenta_protegida': protegida, 'error_eliminacion': error})

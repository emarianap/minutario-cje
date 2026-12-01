# usuarios/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from django.views.decorators.http import require_http_methods

from .models import Usuario
from .forms.UsuarioForm import UsuarioForm
from utils import require_login
from utils import require_admin
from django.db import IntegrityError, transaction

@require_admin
def usuario_crear(request):
    if request.method == 'POST':
        form = UsuarioForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    form.save()
                # messages.success(request, 'Usuario creado correctamente.')
                return redirect('usuarios:listar')
            except IntegrityError as e:
                # Si de todos modos algo truena en DB, muestra el error en el form
                form.add_error(None, 'No se pudo guardar en la base de datos.')
        # Si no es válido, caes a render con errores
    else:
        form = UsuarioForm()
    return render(request, 'crearusuario.html', {
        'form': form,
        'title': 'Crear usuario'
    })


@require_admin
def usuario_editar(request, pk):
    usuario = get_object_or_404(Usuario, pk=pk)
    if request.method == 'POST':
        form = UsuarioForm(request.POST, instance=usuario)
        if form.is_valid():
            try:
                with transaction.atomic():
                    form.save()
                # messages.success(request, 'Usuario actualizado correctamente.')
                return redirect('usuarios:listar')
            except IntegrityError:
                form.add_error(None, 'No se pudo actualizar en la base de datos.')
    else:
        form = UsuarioForm(instance=usuario)
    return render(request, 'crearusuario.html', {
        'form': form,
        'title': 'Editar usuario'
    })


@require_admin
def usuario_listar(request):
    q = request.GET.get('q', '').strip()
    usuarios = Usuario.objects.all()
    if q:
        usuarios = usuarios.filter(
            Q(username__icontains=q)
        )
    return render(request, 'listausuarios.html', {'usuarios': usuarios, 'q': q})


@require_admin
@require_http_methods(["GET", "POST"])
def usuario_eliminar(request, pk):
    if request.method == 'POST':
        # No uses get_object_or_404 aquí: sé tolerante si ya se borró
        usuario = Usuario.objects.filter(pk=pk).first()
        if usuario:
            usuario.delete()
        else:
            # Idempotente: si ya no existe, no es error, sólo informa
            messages.info(request, 'El usuario ya no existía.')
        return redirect('usuarios:listar')

    # Para el GET sí queremos 404 si no existe
    usuario = get_object_or_404(Usuario, pk=pk)
    return render(request, 'confirmareliminar.html', {'usuario': usuario})

# MINUTARIO_INTERFAZ_IOS_V1
from minutario.interfaz import ui_render as render

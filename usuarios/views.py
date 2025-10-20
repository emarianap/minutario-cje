# usuarios/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from .models import Usuario
from .forms.UsuarioForm import UsuarioForm
from utils import require_login
from utils import require_admin


@require_admin
def usuario_listar(request):
    q = request.GET.get('q', '').strip()
    usuarios = Usuario.objects.all()
    if q:
        usuarios = usuarios.filter(
            Q(username__icontains=q)
            # Q(dependencia__nombre__icontains=q)  # ❌ eliminado
        )
    return render(request, 'listausuarios.html', {'usuarios': usuarios, 'q': q})


@require_admin
def usuario_crear(request):
    if request.method == 'POST':
        form = UsuarioForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Usuario creado correctamente.')
            return redirect('usuarios:listar')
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
            form.save()
            messages.success(request, 'Usuario actualizado correctamente.')
            return redirect('usuarios:listar')
    else:
        form = UsuarioForm(instance=usuario)
    return render(request, 'crearusuario.html', {  # reutilizamos la misma vista
        'form': form,
        'title': 'Editar usuario'
    })



@require_admin
def usuario_eliminar(request, pk):
    usuario = get_object_or_404(Usuario, pk=pk)
    if request.method == 'POST':
        usuario.delete()
        messages.success(request, 'Usuario eliminado.')
        return redirect('usuarios:listar')
    return render(request, 'confirmareliminar.html', {'usuario': usuario})

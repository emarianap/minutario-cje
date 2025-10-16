# login/views.py
from django.shortcuts import render, redirect
from django.contrib import messages
from usuarios.models import Usuario


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        usuario = Usuario.objects.filter(username=username, is_active=True).first()
        if usuario and usuario.check_password(password):

            request.session['uid'] = usuario.id
            request.session['uname'] = usuario.username
            request.session.set_expiry(3600)  # 1hora
            return redirect('/dep/panel/')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos.')

    return render(request, 'login.html')


def logout_view(request):
    request.session.flush()
    messages.success(request, 'Sesión cerrada correctamente.')
    return redirect('login:login')

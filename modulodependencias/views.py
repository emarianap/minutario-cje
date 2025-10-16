from django.shortcuts import render
from sistemacje.utils import require_login


@require_login
def panel(request):
    return render(request, "panel.html")


@require_login
def nuevocaso(request):
    return render(request, "nuevocaso.html")


@require_login
def actualizarcaso(request):
    return render(request, "actualizarcaso.html")

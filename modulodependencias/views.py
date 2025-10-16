from django.shortcuts import render


def panel(request):
    return render(request, "panel.html")


def nuevocaso(request):
    return render(request, "nuevocaso.html")


def actualizarcaso(request):
    return render(request, "actualizarcaso.html")

from django.shortcuts import render


# Create your views here.
def dependencias_list(request):
    return render(request, "dependencias.html")

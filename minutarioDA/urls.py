from django.urls import path
from . import views

urlpatterns = [
    path('minutarioDA/', views.minutarioDA, name='minutarioDA'),
    path('nuevaminutaDA/', views.nuevaminutaDA, name='nuevaminutaDA'),
    path('editar/<int:id>/', views.editar_minutaDA, name='editar_minutaDA'),
    path('cancelar/<int:id>/', views.cancelar_minutaDA, name='cancelar_minutaDA'),
    path('reactivar/<int:id>/', views.reactivar_minutaDA, name='reactivar_minutaDA'),
]
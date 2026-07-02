from django.urls import path
from . import views

urlpatterns = [
    path('minutarioUT/', views.minutarioUT, name='minutarioUT'),
    path('nuevaminutaUT/', views.nuevaminutaUT, name='nuevaminutaUT'),

    path('editar/<int:id>/', views.editar_minutaUT, name='editar_minutaUT'),
    path('cancelar/<int:id>/', views.cancelar_minutaUT, name='cancelar_minutaUT'),
    path('reactivar/<int:id>/', views.reactivar_minutaUT, name='reactivar_minutaUT'),
]
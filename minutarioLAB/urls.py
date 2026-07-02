from django.urls import path
from . import views

urlpatterns = [
    path('minutarioLAB/', views.minutarioLAB, name='minutarioLAB'),
    path('nuevaminutaLAB/', views.nuevaminutaLAB, name='nuevaminutaLAB'),

    path('editar/<int:id>/', views.editar_minutaLAB, name='editar_minutaLAB'),
    path('cancelar/<int:id>/', views.cancelar_minutaLAB, name='cancelar_minutaLAB'),
    path('reactivar/<int:id>/', views.reactivar_minutaLAB, name='reactivar_minutaLAB'),
]
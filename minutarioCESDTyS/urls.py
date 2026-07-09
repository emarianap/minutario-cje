from django.urls import path
from . import views

urlpatterns = [
    path('minutarioCESDTyS/', views.minutarioCESDTyS, name='minutarioCESDTyS'),
    path('nuevaminutaCESDTyS/', views.nuevaminutaCESDTyS, name='nuevaminutaCESDTyS'),
    path('editar/<int:id>/', views.editar_minutaCESDTyS, name='editar_minutaCESDTyS'),
    path('cancelar/<int:id>/', views.cancelar_minutaCESDTyS, name='cancelar_minutaCESDTyS'),
    path('reactivar/<int:id>/', views.reactivar_minutaCESDTyS, name='reactivar_minutaCESDTyS'),
]
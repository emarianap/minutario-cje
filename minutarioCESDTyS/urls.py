from django.urls import path
from . import views

urlpatterns = [
    path('minutarioCESDTyS/', views.minutarioCESDTyS, name='minutarioCESDTyS'),
    path('nuevaminutaCESDTyS/', views.nuevaminutaCESDTyS, name='nuevaminutaCESDTyS'),
    path('editar/<int:id>/', views.editar_minutaCESDTyS, name='editar_minutaCESDTyS'),
    path('cancelar/<int:id>/', views.cancelar_minutaCESDTyS, name='cancelar_minutaCESDTyS'),
    path('reactivar/<int:id>/', views.reactivar_minutaCESDTyS, name='reactivar_minutaCESDTyS'),
]
# CJE_ADMIN_FOLIOS_TODAS_AREAS_V2
urlpatterns.append(path('eliminar-ultimo-CESDTyS/<int:id>/', views.eliminar_ultima_minutaCESDTyS, name='eliminar_ultima_minutaCESDTyS'))

# MINUTARIO_INTERFAZ_IOS_V1
urlpatterns.append(path('detalle-oficio-CESDTyS/<int:id>/', views.detalle_minutaCESDTyS, name='detalle_minutaCESDTyS'))

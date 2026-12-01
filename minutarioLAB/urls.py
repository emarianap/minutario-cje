from django.urls import path
from . import views

urlpatterns = [
    path('minutarioLAB/', views.minutarioLAB, name='minutarioLAB'),
    path('nuevaminutaLAB/', views.nuevaminutaLAB, name='nuevaminutaLAB'),

    path('editar/<int:id>/', views.editar_minutaLAB, name='editar_minutaLAB'),
    path('cancelar/<int:id>/', views.cancelar_minutaLAB, name='cancelar_minutaLAB'),
    path('reactivar/<int:id>/', views.reactivar_minutaLAB, name='reactivar_minutaLAB'),
]
# CJE_ADMIN_FOLIOS_TODAS_AREAS_V2
urlpatterns.append(path('eliminar-ultimo-LAB/<int:id>/', views.eliminar_ultima_minutaLAB, name='eliminar_ultima_minutaLAB'))

# MINUTARIO_INTERFAZ_IOS_V1
urlpatterns.append(path('detalle-oficio-LAB/<int:id>/', views.detalle_minutaLAB, name='detalle_minutaLAB'))

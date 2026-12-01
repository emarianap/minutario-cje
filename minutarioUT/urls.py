from django.urls import path
from . import views

urlpatterns = [
    path('minutarioUT/', views.minutarioUT, name='minutarioUT'),
    path('nuevaminutaUT/', views.nuevaminutaUT, name='nuevaminutaUT'),

    path('editar/<int:id>/', views.editar_minutaUT, name='editar_minutaUT'),
    path('cancelar/<int:id>/', views.cancelar_minutaUT, name='cancelar_minutaUT'),
    path('reactivar/<int:id>/', views.reactivar_minutaUT, name='reactivar_minutaUT'),
]
# CJE_ADMIN_FOLIOS_TODAS_AREAS_V2
urlpatterns.append(path('eliminar-ultimo-UT/<int:id>/', views.eliminar_ultima_minutaUT, name='eliminar_ultima_minutaUT'))

# MINUTARIO_INTERFAZ_IOS_V1
urlpatterns.append(path('detalle-oficio-UT/<int:id>/', views.detalle_minutaUT, name='detalle_minutaUT'))

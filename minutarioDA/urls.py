from django.urls import path
from . import views

urlpatterns = [
    path('minutarioDA/', views.minutarioDA, name='minutarioDA'),
    path('nuevaminutaDA/', views.nuevaminutaDA, name='nuevaminutaDA'),
    path('editar/<int:id>/', views.editar_minutaDA, name='editar_minutaDA'),
    path('cancelar/<int:id>/', views.cancelar_minutaDA, name='cancelar_minutaDA'),
    path('reactivar/<int:id>/', views.reactivar_minutaDA, name='reactivar_minutaDA'),
]
# CJE_ADMIN_FOLIOS_TODAS_AREAS_V2
urlpatterns.append(path('eliminar-ultimo-DA/<int:id>/', views.eliminar_ultima_minutaDA, name='eliminar_ultima_minutaDA'))

# MINUTARIO_INTERFAZ_IOS_V1
urlpatterns.append(path('detalle-oficio-DA/<int:id>/', views.detalle_minutaDA, name='detalle_minutaDA'))

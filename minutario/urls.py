from django.urls import path
from . import views

urlpatterns = [
    path('minutario/', views.minutario, name='minutario'),
    path('nuevaminuta/', views.nuevaminuta, name='nuevaminuta'),
    path('editar/<int:id>/', views.editar_minuta, name='editar_minuta'),
    path('cancelar/<int:id>/', views.cancelar_minuta, name='cancelar_minuta'),
    path('reactivar/<int:id>/', views.reactivar_minuta, name='reactivar_minuta'),
]

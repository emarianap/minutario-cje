from django.urls import path
from . import views

urlpatterns = [
    path('panel/', views.panel, name='panel'),
    path('nuevocaso/', views.nuevocaso, name='nuevocaso'),
    path('actualizarcaso/', views.actualizarcaso, name='actualizarcaso'),
]

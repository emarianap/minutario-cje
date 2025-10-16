from django.urls import path
from . import views

app_name = 'usuarios'
urlpatterns = [
    path('', views.usuario_listar, name='listar'),
    path('crear/', views.usuario_crear, name='crear'),
    path('<int:pk>/editar/', views.usuario_editar, name='editar'),
    path('<int:pk>/eliminar/', views.usuario_eliminar, name='eliminar'),
]

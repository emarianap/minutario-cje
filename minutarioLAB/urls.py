from django.urls import path
from . import views

urlpatterns = [
    path('minutarioLAB/', views.minutarioLAB, name='minutarioLAB'),
    path('nuevaminutaLAB/', views.nuevaminutaLAB, name='nuevaminutaLAB'),
]

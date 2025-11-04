from django.urls import path
from . import views

urlpatterns = [
    path('minutarioUT/', views.minutarioUT, name='minutarioUT'),
    path('nuevaminutaUT/', views.nuevaminutaUT, name='nuevaminutaUT'),
]

from django.urls import path
from . import views

urlpatterns = [
    path('minutarioDA/', views.minutarioDA, name='minutarioDA'),
    path('nuevaminutaDA/', views.nuevaminutaDA, name='nuevaminutaDA'),
]

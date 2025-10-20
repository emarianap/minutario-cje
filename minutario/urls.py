from django.urls import path
from . import views

urlpatterns = [
    path('minutario/', views.minutario, name='minutario'),
    path('nuevaminuta/', views.nuevaminuta, name='nuevaminuta'),
]

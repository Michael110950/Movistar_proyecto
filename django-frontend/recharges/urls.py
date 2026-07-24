from django.urls import path
from . import views

urlpatterns = [
    path('', views.hacer_recarga, name='hacer_recarga'),
    path('confirmacion/<str:numero>/', views.confirmacion_recarga, name='confirmacion_recarga'),
    path('pendiente/<str:numero>/', views.recarga_pendiente, name='recarga_pendiente'),
    path('confirmar/<str:numero>/', views.confirmar_recarga, name='confirmar_recarga'),
    path('mis-recargas/', views.mis_recargas, name='mis_recargas'),
]
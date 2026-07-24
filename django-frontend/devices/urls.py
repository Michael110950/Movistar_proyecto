from django.urls import path
from . import views

urlpatterns = [
    path('', views.catalogo_celulares, name='catalogo_celulares'),
    path('comprar/<int:device_id>/', views.comprar_celular, name='comprar_celular'),
    path('confirmacion/<str:numero>/', views.confirmacion_celular, name='confirmacion_celular'),
    path('mis-compras/', views.mis_compras, name='mis_compras'),
    path('pendiente/<str:numero>/', views.compra_celular_pendiente, name='compra_celular_pendiente'),
    path('confirmar/<str:numero>/', views.confirmar_compra_celular, name='confirmar_compra_celular'),
]
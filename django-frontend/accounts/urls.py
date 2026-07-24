from django.urls import path
from . import views

urlpatterns = [
    path('registro/', views.registro, name='registro'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('mi-cuenta/', views.mi_cuenta, name='mi_cuenta'),
    path('mis-facturas/', views.mis_facturas, name='mis_facturas'),
    path('mi-tarjeta/', views.mi_tarjeta, name='mi_tarjeta'),
]
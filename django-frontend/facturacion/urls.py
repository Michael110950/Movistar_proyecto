from django.urls import path
from . import views

urlpatterns = [
    path('comprar/<int:plan_id>/', views.comprar_plan, name='comprar_plan'),
    path('confirmacion/<str:numero>/', views.confirmacion, name='confirmacion_compra'),
    path('pagar/<str:numero>/', views.pagar_factura, name='pagar_factura'),
    path('pago-exitoso/<str:numero>/', views.pago_exitoso, name='pago_exitoso'),
    path('factura-pdf/<str:numero>/', views.descargar_factura_pdf, name='descargar_factura_pdf'),
    path('pago-pendiente/<str:numero>/', views.pago_pendiente, name='pago_pendiente'),
    path('confirmar-pago/<str:numero>/', views.confirmar_pago, name='confirmar_pago'),
]
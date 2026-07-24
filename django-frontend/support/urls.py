from django.urls import path
from . import views

urlpatterns = [
    path('nuevo/', views.crear_ticket, name='crear_ticket'),
    path('mis-tickets/', views.mis_tickets, name='mis_tickets'),
]
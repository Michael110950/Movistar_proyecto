from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('home.urls')),
    path('planes/', include('plans.urls')),
    path('accounts/', include('accounts.urls')),
    path('facturacion/', include('facturacion.urls')),
    path('support/', include('support.urls')),
    path('dashboard/', include('dashboard.urls')),
    path('celulares/', include('devices.urls')),
    path('recargas/', include('recharges.urls')),
]
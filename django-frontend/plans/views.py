from django.shortcuts import render
from movistar.odoo_client.client import get_odoo_client


def catalogo_planes(request):
    client = get_odoo_client()
    planes = client.search_read(
        'telecom.plan',
        [('estado', '=', 'activo')],
        ['nombre', 'precio', 'gb', 'minutos', 'sms', 'velocidad']
    )
    return render(request, 'plans/catalogo.html', {'planes': planes})

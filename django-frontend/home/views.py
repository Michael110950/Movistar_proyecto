from django.shortcuts import render
from movistar.odoo_client.client import get_odoo_client


def index(request):
    client = get_odoo_client()
    todos = client.search_read(
        'telecom.device',
        [('estado', '=', 'activo'), ('cantidad', '>', 0)],
        ['nombre', 'marca', 'precio', 'imagen']
    )
    celulares_destacados = todos[:8]
    return render(request, 'home/index.html', {'celulares_destacados': celulares_destacados})
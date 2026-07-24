from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from collections import Counter
from movistar.odoo_client.client import get_odoo_client


@staff_member_required
def panel(request):
    client = get_odoo_client()

    clientes = client.search_read('telecom.customer', [], ['estado'])
    total_clientes = len(clientes)
    clientes_activos = len([c for c in clientes if c['estado'] == 'activo'])

    facturas = client.search_read('telecom.invoice', [], ['total', 'estado', 'plan_id'])
    ingresos_totales = sum(f['total'] for f in facturas if f['estado'] == 'pagada')

    conteo_planes = Counter(f['plan_id'][1] for f in facturas if f['plan_id'])
    planes_labels = list(conteo_planes.keys())
    planes_data = list(conteo_planes.values())

    ESTADOS_TICKET = {
        'nuevo': 'Nuevo',
        'en_proceso': 'En proceso',
        'resuelto': 'Resuelto',
        'cerrado': 'Cerrado',
    }

    tickets = client.search_read('telecom.ticket', [], ['estado'])
    conteo_tickets = Counter(t['estado'] for t in tickets)
    tickets_labels = [ESTADOS_TICKET.get(k, k) for k in conteo_tickets.keys()]

    context = {
        'total_clientes': total_clientes,
        'clientes_activos': clientes_activos,
        'ingresos_totales': ingresos_totales,
        'total_facturas': len(facturas),
        'total_tickets': len(tickets),
        'planes_labels': planes_labels,
        'planes_data': planes_data,
        'tickets_labels': tickets_labels,
        'tickets_data': list(conteo_tickets.values()),
    }
    return render(request, 'dashboard/panel.html', context)
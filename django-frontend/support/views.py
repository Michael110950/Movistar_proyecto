from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from movistar.odoo_client.client import get_odoo_client


CATEGORIAS = [
    ('tecnico', 'Problema técnico'),
    ('facturacion', 'Facturación'),
    ('sim', 'SIM / Línea'),
    ('plan', 'Cambio de plan'),
    ('otro', 'Otro'),
]

PRIORIDADES = [
    ('baja', 'Baja'),
    ('media', 'Media'),
    ('alta', 'Alta'),
    ('urgente', 'Urgente'),
]

ESTADOS_TICKET = {
    'nuevo': 'Nuevo',
    'en_proceso': 'En proceso',
    'resuelto': 'Resuelto',
    'cerrado': 'Cerrado',
}


def _get_cliente(client, request):
    clientes = client.search_read('telecom.customer', [('correo', '=', request.user.email)], ['id'])
    return clientes[0] if clientes else None


@login_required
def crear_ticket(request):
    client = get_odoo_client()
    cliente = _get_cliente(client, request)
    if not cliente:
        messages.error(request, 'No se encontró tu perfil de cliente en el sistema.')
        return redirect('mi_cuenta')

    if request.method == 'POST':
        categoria = request.POST.get('categoria')
        prioridad = request.POST.get('prioridad', 'media')
        descripcion = request.POST.get('descripcion', '').strip()

        if categoria not in [c[0] for c in CATEGORIAS]:
            messages.error(request, 'Selecciona una categoría válida.')
            return render(request, 'support/crear_ticket.html', {'categorias': CATEGORIAS, 'prioridades': PRIORIDADES})

        if prioridad not in [p[0] for p in PRIORIDADES]:
            prioridad = 'media'

        if not descripcion:
            messages.error(request, 'Describe el problema antes de enviar el ticket.')
            return render(request, 'support/crear_ticket.html', {'categorias': CATEGORIAS, 'prioridades': PRIORIDADES})

        try:
            ticket_id = client.create('telecom.ticket', {
                'cliente_id': cliente['id'],
                'categoria': categoria,
                'prioridad': prioridad,
                'descripcion': descripcion,
            })
            ticket = client.search_read('telecom.ticket', [('id', '=', ticket_id)], ['numero'])
            messages.success(request, f"Ticket {ticket[0]['numero']} creado correctamente.")
            return redirect('mis_tickets')
        except Exception as e:
            messages.error(request, f'No se pudo crear el ticket: {e}')

    return render(request, 'support/crear_ticket.html', {'categorias': CATEGORIAS, 'prioridades': PRIORIDADES})


@login_required
def mis_tickets(request):
    client = get_odoo_client()
    cliente = _get_cliente(client, request)
    if not cliente:
        messages.error(request, 'No se encontró tu perfil de cliente en el sistema.')
        return redirect('mi_cuenta')

    tickets = client.search_read(
        'telecom.ticket',
        [('cliente_id', '=', cliente['id'])],
        ['numero', 'categoria', 'prioridad', 'estado', 'fecha', 'descripcion']
    )
    tickets.sort(key=lambda t: t['fecha'], reverse=True)

    categorias_dict = dict(CATEGORIAS)
    prioridades_dict = dict(PRIORIDADES)
    for t in tickets:
        t['categoria_label'] = categorias_dict.get(t['categoria'], t['categoria'])
        t['prioridad_label'] = prioridades_dict.get(t['prioridad'], t['prioridad'])
        t['estado_label'] = ESTADOS_TICKET.get(t['estado'], t['estado'])

    return render(request, 'support/mis_tickets.html', {'tickets': tickets})
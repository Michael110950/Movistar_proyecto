from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from movistar.odoo_client.client import get_odoo_client


def _get_cliente(client, request):
    clientes = client.search_read('telecom.customer', [('correo', '=', request.user.email)],
                                   ['id', 'tarjeta_ultimos4'])
    return clientes[0] if clientes else None


def catalogo_celulares(request):
    client = get_odoo_client()
    celulares = client.search_read(
        'telecom.device',
        [('estado', '=', 'activo'), ('cantidad', '>', 0)],
        ['nombre', 'marca', 'precio', 'cantidad', 'imagen']
    )
    return render(request, 'devices/catalogo.html', {'celulares': celulares})


@login_required
def comprar_celular(request, device_id):
    client = get_odoo_client()

    devices = client.search_read('telecom.device', [('id', '=', device_id)],
                                  ['nombre', 'marca', 'precio', 'cantidad', 'estado', 'imagen'])
    if not devices:
        messages.error(request, 'El celular seleccionado no existe.')
        return redirect('catalogo_celulares')
    device = devices[0]

    if device['estado'] != 'activo' or device['cantidad'] < 1:
        messages.error(request, 'Este celular ya no está disponible.')
        return redirect('catalogo_celulares')

    cliente = _get_cliente(client, request)
    if not cliente:
        messages.error(request, 'No se encontró tu perfil de cliente en el sistema.')
        return redirect('mi_cuenta')

    contexto = {'device': device, 'tiene_tarjeta': bool(cliente['tarjeta_ultimos4'])}

    if request.method == 'POST':
        metodo = request.POST.get('metodo')
        referencia = request.POST.get('referencia', '').strip()

        if metodo not in ('efectivo', 'tarjeta', 'transferencia'):
            messages.error(request, 'Selecciona un método de pago válido.')
            return render(request, 'devices/comprar.html', contexto)

        if metodo == 'tarjeta' and not cliente['tarjeta_ultimos4']:
            messages.error(request, 'No tienes una tarjeta guardada. Agrega una antes de pagar con este método.')
            return redirect('mi_tarjeta')

        if metodo == 'transferencia' and len(referencia) < 6:
            messages.error(request, 'Ingresa un número de comprobante de al menos 6 caracteres.')
            return render(request, 'devices/comprar.html', contexto)

        try:
            orden_vals = {'cliente_id': cliente['id'], 'device_id': device_id, 'metodo_pago': metodo}
            if metodo == 'transferencia':
                orden_vals['referencia_transferencia'] = referencia
            orden_id = client.create('telecom.device.order', orden_vals)
            orden = client.search_read('telecom.device.order', [('id', '=', orden_id)], ['numero', 'estado'])
            if orden[0]['estado'] == 'pagado':
                return redirect('confirmacion_celular', numero=orden[0]['numero'])
            return redirect('compra_celular_pendiente', numero=orden[0]['numero'])
        except Exception as e:
            messages.error(request, f'No se pudo procesar la compra: {e}')

    return render(request, 'devices/comprar.html', contexto)


@login_required
def compra_celular_pendiente(request, numero):
    client = get_odoo_client()
    ordenes = client.search_read('telecom.device.order', [('numero', '=', numero)], ['numero', 'total'])
    if not ordenes:
        return redirect('mis_compras')
    return render(request, 'devices/pendiente.html', {'orden': ordenes[0]})


@login_required
def confirmar_compra_celular(request, numero):
    client = get_odoo_client()
    ordenes = client.search_read('telecom.device.order', [('numero', '=', numero)], ['id', 'estado'])
    if not ordenes or ordenes[0]['estado'] != 'pendiente':
        messages.info(request, 'No hay una compra pendiente para confirmar.')
        return redirect('mis_compras')

    try:
        client.models.execute_kw(
            client.db, client.uid, client.password,
            'telecom.device.order', 'write',
            [[ordenes[0]['id']], {'estado': 'pagado'}]
        )
        messages.success(request, 'Compra confirmada correctamente.')
    except Exception as e:
        messages.error(request, f'No se pudo confirmar la compra: {e}')

    return redirect('confirmacion_celular', numero=numero)


@login_required
def confirmacion_celular(request, numero):
    client = get_odoo_client()
    ordenes = client.search_read('telecom.device.order', [('numero', '=', numero)],
                                  ['numero', 'device_id', 'subtotal', 'iva', 'total', 'metodo_pago', 'fecha'])
    if not ordenes:
        messages.error(request, 'Orden no encontrada.')
        return redirect('mi_cuenta')
    return render(request, 'devices/confirmacion.html', {'orden': ordenes[0]})


@login_required
def mis_compras(request):
    client = get_odoo_client()
    cliente = _get_cliente(client, request)
    if not cliente:
        messages.error(request, 'No se encontró tu perfil de cliente en el sistema.')
        return redirect('mi_cuenta')

    ordenes = client.search_read(
        'telecom.device.order',
        [('cliente_id', '=', cliente['id'])],
        ['numero', 'device_id', 'total', 'metodo_pago', 'estado', 'fecha']
    )
    ordenes.sort(key=lambda o: o['fecha'], reverse=True)
    return render(request, 'devices/mis_compras.html', {'ordenes': ordenes})
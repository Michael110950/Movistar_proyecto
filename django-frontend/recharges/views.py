from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from movistar.odoo_client.client import get_odoo_client


def _get_cliente(client, request):
    clientes = client.search_read('telecom.customer', [('correo', '=', request.user.email)],
                                   ['id', 'saldo', 'tarjeta_ultimos4'])
    return clientes[0] if clientes else None


@login_required
def hacer_recarga(request):
    client = get_odoo_client()
    cliente = _get_cliente(client, request)
    if not cliente:
        messages.error(request, 'No se encontró tu perfil de cliente en el sistema.')
        return redirect('mi_cuenta')

    contexto = {'saldo_actual': cliente['saldo'], 'tiene_tarjeta': bool(cliente['tarjeta_ultimos4'])}

    if request.method == 'POST':
        try:
            monto = float(request.POST.get('monto', 0))
        except (TypeError, ValueError):
            messages.error(request, 'Monto inválido.')
            return render(request, 'recharges/recargar.html', contexto)

        metodo = request.POST.get('metodo')
        referencia = request.POST.get('referencia', '').strip()

        if monto <= 0:
            messages.error(request, 'El monto debe ser mayor a 0.')
            return render(request, 'recharges/recargar.html', contexto)

        if metodo not in ('efectivo', 'tarjeta', 'transferencia'):
            messages.error(request, 'Selecciona un método de pago válido.')
            return render(request, 'recharges/recargar.html', contexto)

        if metodo == 'tarjeta' and not cliente['tarjeta_ultimos4']:
            messages.error(request, 'No tienes una tarjeta guardada. Agrega una antes de pagar con este método.')
            return redirect('mi_tarjeta')

        if metodo == 'transferencia' and len(referencia) < 6:
            messages.error(request, 'Ingresa un número de comprobante de al menos 6 caracteres.')
            return render(request, 'recharges/recargar.html', contexto)

        try:
            recarga_vals = {'cliente_id': cliente['id'], 'monto': monto, 'metodo_pago': metodo}
            if metodo == 'transferencia':
                recarga_vals['referencia_transferencia'] = referencia
            recarga_id = client.create('telecom.recharge', recarga_vals)
            recarga = client.search_read('telecom.recharge', [('id', '=', recarga_id)], ['numero', 'estado'])
            if recarga[0]['estado'] == 'confirmada':
                return redirect('confirmacion_recarga', numero=recarga[0]['numero'])
            return redirect('recarga_pendiente', numero=recarga[0]['numero'])
        except Exception as e:
            messages.error(request, f'No se pudo procesar la recarga: {e}')

    return render(request, 'recharges/recargar.html', contexto)


@login_required
def recarga_pendiente(request, numero):
    client = get_odoo_client()
    recargas = client.search_read('telecom.recharge', [('numero', '=', numero)], ['numero', 'monto'])
    if not recargas:
        return redirect('mis_recargas')
    return render(request, 'recharges/pendiente.html', {'recarga': recargas[0]})


@login_required
def confirmar_recarga(request, numero):
    client = get_odoo_client()
    recargas = client.search_read('telecom.recharge', [('numero', '=', numero)], ['id', 'estado'])
    if not recargas or recargas[0]['estado'] != 'pendiente':
        messages.info(request, 'No hay una recarga pendiente para confirmar.')
        return redirect('mis_recargas')

    try:
        client.models.execute_kw(
            client.db, client.uid, client.password,
            'telecom.recharge', 'write',
            [[recargas[0]['id']], {'estado': 'confirmada'}]
        )
        messages.success(request, 'Recarga confirmada correctamente.')
    except Exception as e:
        messages.error(request, f'No se pudo confirmar la recarga: {e}')

    return redirect('confirmacion_recarga', numero=numero)


@login_required
def mis_recargas(request):
    client = get_odoo_client()
    cliente = _get_cliente(client, request)
    if not cliente:
        messages.error(request, 'No se encontró tu perfil de cliente en el sistema.')
        return redirect('mi_cuenta')

    recargas = client.search_read(
        'telecom.recharge',
        [('cliente_id', '=', cliente['id'])],
        ['numero', 'monto', 'metodo_pago', 'estado', 'fecha']
    )
    recargas.sort(key=lambda r: r['fecha'], reverse=True)
    return render(request, 'recharges/mis_recargas.html', {
        'recargas': recargas,
        'saldo_actual': cliente['saldo'],
    })


@login_required
def confirmacion_recarga(request, numero):
    client = get_odoo_client()
    recargas = client.search_read('telecom.recharge', [('numero', '=', numero)],
                                   ['numero', 'monto', 'metodo_pago', 'fecha', 'cliente_id'])
    if not recargas:
        messages.error(request, 'Recarga no encontrada.')
        return redirect('mi_cuenta')
    recarga = recargas[0]

    clientes = client.search_read('telecom.customer', [('id', '=', recarga['cliente_id'][0])], ['saldo'])
    saldo_actual = clientes[0]['saldo'] if clientes else None
    return render(request, 'recharges/confirmacion.html', {'recarga': recarga, 'saldo_actual': saldo_actual})
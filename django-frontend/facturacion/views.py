from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from movistar.odoo_client.client import get_odoo_client
from django.http import HttpResponse
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet



@login_required
def comprar_plan(request, plan_id):
    client = get_odoo_client()

    planes = client.search_read('telecom.plan', [('id', '=', plan_id)],
                                 ['nombre', 'precio', 'gb', 'minutos', 'sms', 'velocidad'])
    if not planes:
        messages.error(request, 'El plan seleccionado no existe.')
        return redirect('catalogo_planes')
    plan = planes[0]

    clientes = client.search_read('telecom.customer', [('correo', '=', request.user.email)], ['id', 'plan_actual_id'])
    if not clientes:
        messages.error(request, 'No se encontró tu perfil de cliente en el sistema.')
        return redirect('mi_cuenta')
    cliente = clientes[0]

    if request.method == 'POST':
        try:
            # Actualiza el plan actual del cliente (reemplaza el anterior)
            client.models.execute_kw(
                client.db, client.uid, client.password,
                'telecom.customer', 'write',
                [[cliente['id']], {'plan_actual_id': plan_id}]
            )
            # Genera la factura
            factura_id = client.create('telecom.invoice', {
                'cliente_id': cliente['id'],
                'plan_id': plan_id,
                'estado': 'emitida',
            })
            factura = client.search_read('telecom.invoice', [('id', '=', factura_id)],
                                          ['numero', 'total'])
            return redirect('confirmacion_compra', numero=factura[0]['numero'])
        except Exception as e:
            messages.error(request, f'No se pudo procesar la compra: {e}')

    return render(request, 'facturacion/confirmar_compra.html', {'plan': plan})


@login_required
def confirmacion(request, numero):
    client = get_odoo_client()
    facturas = client.search_read('telecom.invoice', [('numero', '=', numero)],
                                   ['numero', 'plan_id', 'subtotal', 'iva', 'total', 'fecha'])
    if not facturas:
        messages.error(request, 'Factura no encontrada.')
        return redirect('mi_cuenta')
    return render(request, 'facturacion/confirmacion.html', {'factura': facturas[0]})

@login_required
def pagar_factura(request, numero):
    client = get_odoo_client()

    facturas = client.search_read('telecom.invoice', [('numero', '=', numero)],
                                   ['id', 'numero', 'total', 'estado', 'cliente_id'])
    if not facturas:
        messages.error(request, 'Factura no encontrada.')
        return redirect('mis_facturas')
    factura = facturas[0]

    clientes = client.search_read('telecom.customer', [('correo', '=', request.user.email)],
                                   ['id', 'tarjeta_ultimos4'])
    if not clientes or factura['cliente_id'][0] != clientes[0]['id']:
        messages.error(request, 'No tienes permiso para pagar esta factura.')
        return redirect('mis_facturas')
    cliente = clientes[0]

    if factura['estado'] == 'pagada':
        messages.info(request, 'Esta factura ya está pagada.')
        return redirect('mis_facturas')
    if factura['estado'] == 'anulada':
        messages.error(request, 'Esta factura está anulada y no se puede pagar.')
        return redirect('mis_facturas')

    contexto = {'factura': factura, 'tiene_tarjeta': bool(cliente['tarjeta_ultimos4'])}

    if request.method == 'POST':
        metodo = request.POST.get('metodo')
        referencia = request.POST.get('referencia', '').strip()

        if metodo not in ('efectivo', 'tarjeta', 'transferencia'):
            messages.error(request, 'Selecciona un método de pago válido.')
            return render(request, 'billing/pagar_factura.html', contexto)

        if metodo == 'tarjeta' and not cliente['tarjeta_ultimos4']:
            messages.error(request, 'No tienes una tarjeta guardada. Agrega una antes de pagar con este método.')
            return redirect('mi_tarjeta')

        if metodo == 'transferencia' and len(referencia) < 6:
            messages.error(request, 'Ingresa un número de comprobante de al menos 6 caracteres.')
            return render(request, 'billing/pagar_factura.html', contexto)

        try:
            pago_vals = {'factura_id': factura['id'], 'metodo': metodo, 'monto': factura['total']}
            if metodo == 'transferencia':
                pago_vals['referencia_transferencia'] = referencia
            client.create('telecom.payment', pago_vals)
        except Exception as e:
            messages.error(request, f'No se pudo procesar el pago: {e}')
            return render(request, 'billing/pagar_factura.html', contexto)

        if metodo == 'tarjeta':
            return redirect('pago_exitoso', numero=numero)
        return redirect('pago_pendiente', numero=numero)

    return render(request, 'billing/pagar_factura.html', contexto)


@login_required
def pago_pendiente(request, numero):
    client = get_odoo_client()
    facturas = client.search_read('telecom.invoice', [('numero', '=', numero)], ['numero', 'total'])
    if not facturas:
        return redirect('mis_facturas')
    return render(request, 'billing/pago_pendiente.html', {'factura': facturas[0]})


@login_required
def confirmar_pago(request, numero):
    client = get_odoo_client()
    facturas = client.search_read('telecom.invoice', [('numero', '=', numero)], ['id'])
    if not facturas:
        messages.error(request, 'Factura no encontrada.')
        return redirect('mis_facturas')

    pagos = client.search_read('telecom.payment',
                                [('factura_id', '=', facturas[0]['id']), ('estado', '=', 'pendiente')], ['id'])
    if not pagos:
        messages.info(request, 'No hay un pago pendiente para confirmar.')
        return redirect('mis_facturas')

    try:
        client.models.execute_kw(
            client.db, client.uid, client.password,
            'telecom.payment', 'write',
            [[p['id'] for p in pagos], {'estado': 'confirmado'}]
        )
        messages.success(request, 'Pago confirmado correctamente.')
    except Exception as e:
        messages.error(request, f'No se pudo confirmar el pago: {e}')

    return redirect('pago_exitoso', numero=numero)

@login_required
def pago_exitoso(request, numero):
    client = get_odoo_client()
    facturas = client.search_read('telecom.invoice', [('numero', '=', numero)],
                                   ['numero', 'total', 'estado'])
    if not facturas:
        return redirect('mis_facturas')
    return render(request, 'facturacion/pago_exitoso.html', {'factura': facturas[0]})


@login_required
def descargar_factura_pdf(request, numero):
    client = get_odoo_client()

    facturas = client.search_read(
        'telecom.invoice',
        [('numero', '=', numero)],
        ['numero', 'cliente_id', 'plan_id', 'fecha', 'subtotal', 'iva', 'total', 'estado']
    )
    if not facturas:
        messages.error(request, 'Factura no encontrada.')
        return redirect('mis_facturas')
    factura = facturas[0]

    # Verifica que la factura pertenezca al usuario logueado
    clientes = client.search_read('telecom.customer', [('correo', '=', request.user.email)], ['id'])
    if not clientes or factura['cliente_id'][0] != clientes[0]['id']:
        messages.error(request, 'No tienes permiso para descargar esta factura.')
        return redirect('mis_facturas')

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{factura["numero"]}.pdf"'

    doc = SimpleDocTemplate(response, pagesize=letter, topMargin=2*cm)
    styles = getSampleStyleSheet()
    elementos = []

    elementos.append(Paragraph('<b>Movistar</b> - Factura de Servicio Móvil', styles['Title']))
    elementos.append(Spacer(1, 0.5*cm))
    elementos.append(Paragraph(f"Factura N°: {factura['numero']}", styles['Normal']))
    elementos.append(Paragraph(f"Fecha: {factura['fecha']}", styles['Normal']))
    elementos.append(Paragraph(f"Cliente: {factura['cliente_id'][1]}", styles['Normal']))
    elementos.append(Paragraph(f"Plan: {factura['plan_id'][1]}", styles['Normal']))
    elementos.append(Paragraph(f"Estado: {factura['estado']}", styles['Normal']))
    elementos.append(Spacer(1, 1*cm))

    tabla_datos = [
        ['Concepto', 'Monto'],
        ['Subtotal', f"${factura['subtotal']:.2f}"],
        ['IVA (15%)', f"${factura['iva']:.2f}"],
        ['Total', f"${factura['total']:.2f}"],
    ]
    tabla = Table(tabla_datos, colWidths=[10*cm, 5*cm])
    tabla.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0d6efd')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
    ]))
    elementos.append(tabla)

    doc.build(elementos)
    return response
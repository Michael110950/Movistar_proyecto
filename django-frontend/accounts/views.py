import re
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from movistar.odoo_client.client import get_odoo_client


def registro(request):
    if request.method == 'POST':
        nombre = request.POST.get('nombre', '').strip()
        apellido = request.POST.get('apellido', '').strip()
        cedula = request.POST.get('cedula', '').strip()
        correo = request.POST.get('correo', '').strip().lower()
        telefono = request.POST.get('telefono', '').strip()
        password = request.POST.get('password', '')
        password_confirm = request.POST.get('password_confirm', '')

        contexto = {
            'nombre': nombre, 'apellido': apellido, 'cedula': cedula,
            'correo': correo, 'telefono': telefono,
        }

        if len(password) < 8:
            messages.error(request, 'La contraseña debe tener al menos 8 caracteres.')
            return render(request, 'accounts/registro.html', contexto)

        if not re.search(r'[A-Z]', password):
            messages.error(request, 'La contraseña debe tener al menos una letra mayúscula.')
            return render(request, 'accounts/registro.html', contexto)

        if not re.search(r'[a-z]', password):
            messages.error(request, 'La contraseña debe tener al menos una letra minúscula.')
            return render(request, 'accounts/registro.html', contexto)

        if not re.search(r'\d', password):
            messages.error(request, 'La contraseña debe tener al menos un número.')
            return render(request, 'accounts/registro.html', contexto)

        if not re.search(r'[!@#$%^&*(),.?":{}|<>_\-]', password):
            messages.error(request, 'La contraseña debe tener al menos un carácter especial (ej: ! @ # $ %).')
            return render(request, 'accounts/registro.html', contexto)

        if not re.match(r'^\d{10}$', cedula):
            messages.error(request, 'La cédula debe tener exactamente 10 dígitos numéricos.')
            return render(request, 'accounts/registro.html', contexto)

        if len(password) < 6:
            messages.error(request, 'La contraseña debe tener al menos 6 caracteres.')
            return render(request, 'accounts/registro.html', contexto)

        if password != password_confirm:
            messages.error(request, 'Las contraseñas no coinciden.')
            return render(request, 'accounts/registro.html', contexto)

        if User.objects.filter(username=correo).exists():
            messages.error(request, 'Ya existe una cuenta con ese correo.')
            return render(request, 'accounts/registro.html', contexto)

        # --- Verifica contra Odoo antes de crear nada ---
        try:
            client = get_odoo_client()
        except Exception:
            messages.error(request, 'No se pudo conectar con el sistema. Intenta más tarde.')
            return render(request, 'accounts/registro.html', contexto)

        existentes = client.search_read(
            'telecom.customer',
            ['|', ('correo', '=', correo), ('cedula', '=', cedula)],
            ['id']
        )
        if existentes:
            messages.error(request, 'Ya existe un cliente registrado con ese correo o cédula.')
            return render(request, 'accounts/registro.html', contexto)

        # --- Paso 1: crear en Odoo primero ---
        try:
            odoo_id = client.create('telecom.customer', {
                'nombre': nombre,
                'apellido': apellido,
                'cedula': cedula,
                'correo': correo,
                'telefono': telefono,
            })
        except Exception as e:
            messages.error(request, f'No se pudo registrar el cliente en el sistema: {e}')
            return render(request, 'accounts/registro.html', contexto)

        # --- Paso 2: solo si Odoo funcionó, crear en Django ---
        try:
            user = User.objects.create_user(
                username=correo, email=correo, password=password,
                first_name=nombre, last_name=apellido
            )
        except Exception as e:
            # Rollback: si Django falla, borramos lo creado en Odoo
            try:
                client.models.execute_kw(
                    client.db, client.uid, client.password,
                    'telecom.customer', 'unlink', [[odoo_id]]
                )
            except Exception:
                pass
            messages.error(request, f'No se pudo crear la cuenta: {e}')
            return render(request, 'accounts/registro.html', contexto)

        login(request, user)
        return redirect('mi_cuenta')

    return render(request, 'accounts/registro.html')


def login_view(request):
    next_url = request.POST.get('next') or request.GET.get('next') or 'mi_cuenta'

    if request.method == 'POST':
        correo = request.POST.get('correo', '').strip().lower()
        password = request.POST.get('password', '')
        user = authenticate(request, username=correo, password=password)
        if user is not None:
            login(request, user)
            return redirect(next_url)
        messages.error(request, 'Correo o contraseña incorrectos.')

    return render(request, 'accounts/login.html', {'next': next_url})


def logout_view(request):
    logout(request)
    return redirect('catalogo_planes')


@login_required
def mi_cuenta(request):
    try:
        client = get_odoo_client()
        clientes = client.search_read(
            'telecom.customer',
            [('correo', '=', request.user.email)],
            ['nombre', 'apellido', 'cedula', 'telefono', 'estado']
        )
        cliente = clientes[0] if clientes else None
    except Exception:
        cliente = None
        messages.warning(request, 'No se pudo conectar con el sistema en este momento.')

    return render(request, 'accounts/mi_cuenta.html', {'cliente': cliente})
    
    if not re.match(r'^\d{10}$', cedula):
        messages.error(request, 'La cédula debe tener exactamente 10 dígitos numéricos.')
        return render(request, 'accounts/registro.html', contexto)

    if telefono and not re.match(r'^\d{10}$', telefono):
        messages.error(request, 'El teléfono debe tener exactamente 10 dígitos numéricos.')
        return render(request, 'accounts/registro.html', contexto)
    
@login_required
def mis_facturas(request):
    client = get_odoo_client()

    clientes = client.search_read('telecom.customer', [('correo', '=', request.user.email)], ['id'])
    if not clientes:
        messages.error(request, 'No se encontró tu perfil de cliente en el sistema.')
        return redirect('mi_cuenta')

    facturas = client.search_read(
        'telecom.invoice',
        [('cliente_id', '=', clientes[0]['id'])],
        ['numero', 'plan_id', 'fecha', 'total', 'estado']
    )
    facturas.sort(key=lambda f: f['fecha'], reverse=True)

    return render(request, 'accounts/mis_facturas.html', {'facturas': facturas})

@login_required
def mi_tarjeta(request):
    client = get_odoo_client()
    clientes = client.search_read('telecom.customer', [('correo', '=', request.user.email)],
                                   ['id', 'tarjeta_ultimos4', 'tarjeta_titular', 'tarjeta_vencimiento'])
    if not clientes:
        messages.error(request, 'No se encontró tu perfil de cliente en el sistema.')
        return redirect('mi_cuenta')
    cliente = clientes[0]

    if request.method == 'POST':
        numero = request.POST.get('numero', '').replace(' ', '')
        titular = request.POST.get('titular', '').strip()
        vencimiento = request.POST.get('vencimiento', '').strip()

        if not re.match(r'^\d{16}$', numero):
            messages.error(request, 'El número de tarjeta debe tener 16 dígitos.')
            return render(request, 'accounts/mi_tarjeta.html', {'cliente': cliente})
        if not titular:
            messages.error(request, 'Ingresa el nombre del titular.')
            return render(request, 'accounts/mi_tarjeta.html', {'cliente': cliente})
        if not re.match(r'^(0[1-9]|1[0-2])/\d{2}$', vencimiento):
            messages.error(request, 'El vencimiento debe tener el formato MM/AA.')
            return render(request, 'accounts/mi_tarjeta.html', {'cliente': cliente})

        try:
            client.models.execute_kw(
                client.db, client.uid, client.password,
                'telecom.customer', 'write',
                [[cliente['id']], {
                    'tarjeta_ultimos4': numero[-4:],
                    'tarjeta_titular': titular,
                    'tarjeta_vencimiento': vencimiento,
                }]
            )
            messages.success(request, 'Tarjeta guardada correctamente.')
            return redirect('mi_cuenta')
        except Exception as e:
            messages.error(request, f'No se pudo guardar la tarjeta: {e}')

    return render(request, 'accounts/mi_tarjeta.html', {'cliente': cliente})
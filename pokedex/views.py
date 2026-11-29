import json
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.db import IntegrityError
from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.utils.text import slugify
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_http_methods

from . import consultas
from .entities import Pokemon


# --- Cosas que comparten la web y la api ---

def _a_decimal(valor):
    try:
        numero = Decimal(str(valor))
    except (InvalidOperation, TypeError):
        return None
    return numero if numero > 0 else None


# sirve igual para el formulario que para el json de java
def _armar_pokemon(datos):
    tipos_por_id = {str(tipos.id): tipos for tipos in consultas.listar_tipos()}
    zonas_por_id = {str(zonas.id): zonas for zonas in consultas.listar_zonas()}
    errores = []

    nombre = str(datos.get('nombre') or '').strip()
    descripcion = str(datos.get('descripcion') or '').strip()
    altura = _a_decimal(datos.get('altura'))
    peso = _a_decimal(datos.get('peso'))
    tipo1 = tipos_por_id.get(str(datos.get('tipo1') or ''))
    tipo2 = tipos_por_id.get(str(datos.get('tipo2') or ''))
    zona = zonas_por_id.get(str(datos.get('zona') or ''))

    try:
        numero = int(datos.get('numero') or 0)
    except (ValueError, TypeError):
        numero = 0

    if numero <= 0:
        errores.append('El número de pokédex tiene que ser mayor a 0.')
    elif consultas.numero_ocupado(numero):
        errores.append(f'Ya hay un pokémon con el número {numero}.')
    if not nombre:
        errores.append('Falta el nombre.')
    if not descripcion:
        errores.append('Falta la descripción.')
    if altura is None or peso is None:
        errores.append('La altura y el peso tienen que ser números mayores a 0.')
    if not zona:
        errores.append('Escoge una zona.')
    if not tipo1:
        errores.append('Escoge al menos un tipo.')
    if tipo2 and tipo1 and tipo2.id == tipo1.id:
        tipo2 = None

    if errores:
        return None, errores

    pokemon = Pokemon(
        numero_pokedex=numero,
        nombre=nombre,
        descripcion=descripcion,
        altura=altura,
        peso=peso,
        foto_url=consultas.URL_SPRITE.format(numero),
        zona=zona,
        tipos=[tipos for tipos in (tipo1, tipo2) if tipos],
    )
    return pokemon, []


def _datos_para_js(pokemons):
    # lo que necesita el js para pintar el cuadro de la derecha
    return {
        pokemon.id: {
            'nombre': pokemon.nombre,
            'numero': pokemon.numero_pokedex,
            'foto': pokemon.foto_url,
            'descripcion': pokemon.descripcion,
            # el slug es para la clase css del color (Eléctrico -> electrico)
            'tipos': [{'nombre': tipos.nombre, 'clase': slugify(tipos.nombre)} for tipos in pokemon.tipos],
        }
        for pokemon in pokemons
    }


def _pokemon_a_json(pokemon):
    return {
        'id': pokemon.id,
        'numero_pokedex': pokemon.numero_pokedex,
        'nombre': pokemon.nombre,
        'descripcion': pokemon.descripcion,
        'altura': float(pokemon.altura),
        'peso': float(pokemon.peso),
        'foto_url': pokemon.foto_url,
        'zona': {'id': pokemon.zona.id, 'nombre': pokemon.zona.nombre},
        'tipos': [{'id': tipos.id, 'nombre': tipos.nombre} for tipos in pokemon.tipos],
    }


# --- Paginas web ---

@require_GET
def index(request):
    pokemons = consultas.listar_pokemon()
    return render(request, 'pokedex/index.html', {
        'pokemons': pokemons,
        'datos': _datos_para_js(pokemons),
    })


@require_http_methods(['GET', 'POST'])
def guardar(request):
    errores = []
    form = request.POST if request.method == 'POST' else {}

    if request.method == 'POST':
        pokemon, errores = _armar_pokemon(form)
        if pokemon:
            try:
                consultas.guardar_pokemon(pokemon)
            except IntegrityError:
                errores.append('No se pudo guardar, revisa que el número no esté repetido.')
            else:
                messages.success(request, f'{pokemon.nombre} se guardó en la pokédex.')
                return redirect('index')

    return render(request, 'pokedex/guardar.html', {
        'tipos': consultas.listar_tipos(),
        'zonas': consultas.listar_zonas(),
        'errores': errores,
        'form': form,
        'url_sprite': consultas.URL_SPRITE,
    })


@require_http_methods(['GET', 'POST'])
def eliminar(request):
    if request.method == 'POST':
        pokemon = consultas.buscar_pokemon(request.POST.get('id') or 0)
        if pokemon and consultas.eliminar_pokemon(pokemon.id):
            messages.success(request, f'{pokemon.nombre} se eliminó de la pokédex.')
        else:
            messages.error(request, 'Ese pokémon ya no existe.')
        return redirect('eliminar')

    pokemons = consultas.listar_pokemon()
    return render(request, 'pokedex/eliminar.html', {
        'pokemons': pokemons,
        'datos': _datos_para_js(pokemons),
    })


@require_GET
def pokemon_detalle(request, id):
    return HttpResponse(f'Detalle de Pokémon #{id} (pendiente de implementar)')


# --- API para la app de escritorio (Java) ---

@require_GET
def api_pokemon_listar(request):
    pokemons = consultas.listar_pokemon()
    return JsonResponse({'status': 'ok', 'data': [_pokemon_a_json(pokemon) for pokemon in pokemons]})


@require_GET
def api_pokemon_detalle(request, id):
    pokemon = consultas.buscar_pokemon(id)
    if not pokemon:
        return JsonResponse({'status': 'error', 'mensaje': 'No existe ese pokémon.'}, status=404)
    return JsonResponse({'status': 'ok', 'data': _pokemon_a_json(pokemon)})


@csrf_exempt
@require_http_methods(['POST'])
def api_pokemon_crear(request):
    # espera algo como {"numero": 133, "nombre": "Eevee", "tipo1": 7, "tipo2": null, "zona": 4, ...}
    try:
        datos = json.loads(request.body or b'{}')
    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'mensaje': 'El json viene mal.'}, status=400)
    if not isinstance(datos, dict):
        return JsonResponse({'status': 'error', 'mensaje': 'Se esperaba un objeto json.'}, status=400)

    pokemon, errores = _armar_pokemon(datos)
    if errores:
        return JsonResponse({'status': 'error', 'errores': errores}, status=400)

    try:
        consultas.guardar_pokemon(pokemon)
    except IntegrityError:
        return JsonResponse({'status': 'error', 'errores': ['El número ya está repetido.']}, status=400)

    return JsonResponse({'status': 'ok', 'data': _pokemon_a_json(pokemon)}, status=201)


@csrf_exempt
@require_http_methods(['PUT', 'PATCH', 'POST'])
def api_pokemon_modificar(request, id):
    return JsonResponse({'status': 'pendiente', 'endpoint': 'api_pokemon_modificar', 'id': id})


@csrf_exempt
@require_http_methods(['DELETE', 'POST'])
def api_pokemon_eliminar(request, id):
    pokemon = consultas.buscar_pokemon(id)
    if not pokemon or not consultas.eliminar_pokemon(id):
        return JsonResponse({'status': 'error', 'mensaje': 'No existe ese pokémon.'}, status=404)
    return JsonResponse({'status': 'ok', 'mensaje': f'{pokemon.nombre} eliminado.', 'id': id})


@require_GET
def api_catalogos(request):
    # zonas y tipos para llenar los combos
    return JsonResponse({'status': 'pendiente', 'endpoint': 'api_catalogos', 'zonas': [], 'tipos': []})

import json

from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_http_methods

from . import consultas, servicios
from .entities import Pokemon


# 1. auxiliares

def _leer_json(request):
    """lee el cuerpo de la peticion y valida que sea un objeto json."""
    try:
        datos = json.loads(request.body or b'{}')
    except json.JSONDecodeError:
        return None, JsonResponse(
            {'status': 'error', 'mensaje': 'El json viene mal.'},
            status=400,
        )

    if not isinstance(datos, dict):
        return None, JsonResponse(
            {'status': 'error', 'mensaje': 'Se esperaba un objeto json.'},
            status=400,
        )

    return datos, None


# 2. vistas web (html)


@require_GET
def index(request):
    """muestra la lista principal de pokemon en la web."""
    pokemons = consultas.listar_pokemon()
    return render(request, 'pokedex/index.html', {
        'pokemons': pokemons,
        'datos': servicios.preparar_datos_vista(pokemons),
    })


@require_http_methods(['GET', 'POST'])
def guardar(request):
    """muestra el formulario para guardar un pokemon y procesa el envio."""
    errores = []
    form = request.POST if request.method == 'POST' else {}

    if request.method == 'POST':
        pokemon, errores = servicios.registrar_pokemon(form)
        if pokemon:
            messages.success(request, f'{pokemon.nombre} se guardó en la pokédex.')
            return redirect('index')

    return render(request, 'pokedex/guardar.html', {
        'tipos': consultas.listar_tipos(),
        'zonas': consultas.listar_zonas(),
        'errores': errores,
        'form': form,
        'url_sprite': Pokemon.URL_SPRITE,
    })


@require_http_methods(['GET', 'POST'])
def eliminar(request):
    """muestra la vista para eliminar un pokemon y procesa la eliminacion."""
    if request.method == 'POST':
        pokemon_id = servicios.convertir_a_entero_positivo(request.POST.get('id'))
        pokemon = consultas.buscar_pokemon(pokemon_id) if pokemon_id else None

        if pokemon and consultas.eliminar_pokemon(pokemon.id):
            messages.success(request, f'{pokemon.nombre} se eliminó de la pokédex.')
        else:
            messages.error(request, 'Ese pokémon ya no existe.')
        return redirect('eliminar')

    pokemons = consultas.listar_pokemon()
    return render(request, 'pokedex/eliminar.html', {
        'pokemons': pokemons,
        'datos': servicios.preparar_datos_vista(pokemons),
    })

@require_http_methods(['GET', 'POST'])
def editar(request, id):
    """muestra el formulario lleno con los datos del pokemon y guarda los cambios."""
    pokemon = consultas.buscar_pokemon(id)
    if not pokemon:
        messages.error(request, 'Ese pokémon ya no existe.')
        return redirect('index')

    errores = []

    if request.method == 'POST':
        form = request.POST
        editado, errores = servicios.editar_pokemon(pokemon.id, form)
        if editado:
            messages.success(request, f'{editado.nombre} se actualizó.')
            return redirect('index')
    else:
        form = servicios.pokemon_a_formulario(pokemon)

    return render(request, 'pokedex/editar.html', {
        'pokemon': pokemon,
        'tipos': consultas.listar_tipos(),
        'zonas': consultas.listar_zonas(),
        'errores': errores,
        'form': form,
        'url_sprite': Pokemon.URL_SPRITE,
    })

@require_GET
def pokemon_detalle(request, id):
    """vista web de detalle individual (pendiente de implementar)."""
    return HttpResponse(f'Detalle de Pokémon #{id} (pendiente de implementar)')



# 3. api para java (json)


@require_GET
def api_pokemon_listar(request):
    """devuelve todos los pokemon en json."""
    pokemons = consultas.listar_pokemon()
    return JsonResponse({
        'status': 'ok',
        'data': [pokemon.a_diccionario() for pokemon in pokemons],
    })


@require_GET
def api_pokemon_detalle(request, id):
    """devuelve un pokemon por su id en json, o 404 si no existe."""
    pokemon = consultas.buscar_pokemon(id)
    if not pokemon:
        return JsonResponse(
            {'status': 'error', 'mensaje': 'No existe ese pokémon.'},
            status=404,
        )
    return JsonResponse({'status': 'ok', 'data': pokemon.a_diccionario()})


@csrf_exempt
@require_http_methods(['POST'])
def api_pokemon_crear(request):
    """recibe un json de java y crea un nuevo pokemon."""
    datos, error_json = _leer_json(request)
    if error_json:
        return error_json

    pokemon, errores = servicios.registrar_pokemon(datos)
    if errores:
        return JsonResponse({'status': 'error', 'errores': errores}, status=400)

    return JsonResponse({'status': 'ok', 'data': pokemon.a_diccionario()}, status=201)


@csrf_exempt
@require_http_methods(['PUT', 'PATCH', 'POST'])
def api_pokemon_modificar(request, id):
    """recibe un json de java y actualiza un pokemon existente."""
    pokemon = consultas.buscar_pokemon(id)
    if not pokemon:
        return JsonResponse(
            {'status': 'error', 'mensaje': 'No existe ese pokémon.'},
            status=404,
        )

    datos, error_json = _leer_json(request)
    if error_json:
        return error_json

    # lo que java no mande se queda como estaba
    completos = servicios.pokemon_a_formulario(pokemon)
    completos.update(datos)

    editado, errores = servicios.editar_pokemon(pokemon.id, completos)
    if errores:
        return JsonResponse({'status': 'error', 'errores': errores}, status=400)

    return JsonResponse({'status': 'ok', 'data': editado.a_diccionario()})

@csrf_exempt
@require_http_methods(['DELETE', 'POST'])
def api_pokemon_eliminar(request, id):
    """elimina un pokemon por su id y responde en json."""
    pokemon = consultas.buscar_pokemon(id)
    if not pokemon or not consultas.eliminar_pokemon(id):
        return JsonResponse(
            {'status': 'error', 'mensaje': 'No existe ese pokémon.'},
            status=404,
        )
    return JsonResponse({
        'status': 'ok',
        'mensaje': f'{pokemon.nombre} eliminado.',
        'id': id,
    })


@require_GET
def api_catalogos(request):
    """endpoint reservado para devolver zonas y tipos."""
    return JsonResponse({'status': 'pendiente', 'endpoint': 'api_catalogos', 'zonas': [], 'tipos': []})

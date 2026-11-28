from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_http_methods


# --- Paginas web ---

@require_GET
def index(request):
    # falta traer los pokemon y los filtros
    return render(request, 'pokedex/index.html', {})


@require_GET
def pokemon_detalle(request, id):
    return HttpResponse(f'Detalle de Pokémon #{id} (pendiente de implementar)')


# --- API para la app de escritorio (Java) ---

@require_GET
def api_pokemon_listar(request):
    return JsonResponse({'status': 'pendiente', 'endpoint': 'api_pokemon_listar', 'data': []})


@require_GET
def api_pokemon_detalle(request, id):
    # si no existe hay que regresar 404
    return JsonResponse({'status': 'pendiente', 'endpoint': 'api_pokemon_detalle', 'id': id})


@csrf_exempt
@require_http_methods(['POST'])
def api_pokemon_crear(request):
    return JsonResponse({'status': 'pendiente', 'endpoint': 'api_pokemon_crear'})


@csrf_exempt
@require_http_methods(['PUT', 'PATCH', 'POST'])
def api_pokemon_modificar(request, id):
    return JsonResponse({'status': 'pendiente', 'endpoint': 'api_pokemon_modificar', 'id': id})


@csrf_exempt
@require_http_methods(['DELETE', 'POST'])
def api_pokemon_eliminar(request, id):
    return JsonResponse({'status': 'pendiente', 'endpoint': 'api_pokemon_eliminar', 'id': id})


@require_GET
def api_catalogos(request):
    # zonas y tipos para llenar los combos
    return JsonResponse({'status': 'pendiente', 'endpoint': 'api_catalogos', 'zonas': [], 'tipos': []})

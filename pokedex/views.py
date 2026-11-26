from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_http_methods


# ===========================================================================
# 1. VISTAS WEB (HTML)
# ===========================================================================

@require_GET
def index(request: HttpRequest) -> HttpResponse:
    """Vista principal de la Pokédex (listado web)."""
    # TODO: Implementar lógica para consultar pokémones y catálogos de filtros.
    return render(request, 'pokedex/index.html', {})


@require_GET
def pokemon_detalle(request: HttpRequest, id: int) -> HttpResponse:
    """Vista web de detalle de un Pokémon específico."""
    # TODO: Implementar lógica para obtener el Pokémon por ID y renderizar su template.
    return HttpResponse(f'Detalle de Pokémon #{id} (pendiente de implementar)')


# ===========================================================================
# 2. ENDPOINTS API (JSON - Cliente de escritorio en Java)
# ===========================================================================

@require_GET
def api_pokemon_listar(request: HttpRequest) -> JsonResponse:
    """GET /api/pokemon/ - Lista los Pokémones registrados."""
    # TODO: Implementar lógica de consulta y serialización a JSON.
    return JsonResponse({'status': 'pendiente', 'endpoint': 'api_pokemon_listar', 'data': []})


@require_GET
def api_pokemon_detalle(request: HttpRequest, id: int) -> JsonResponse:
    """GET /api/pokemon/<id>/ - Obtiene el detalle de un Pokémon por ID."""
    # TODO: Implementar lógica de búsqueda por ID y manejo de 404.
    return JsonResponse({'status': 'pendiente', 'endpoint': 'api_pokemon_detalle', 'id': id})


@csrf_exempt
@require_http_methods(['POST'])
def api_pokemon_crear(request: HttpRequest) -> JsonResponse:
    """POST /api/pokemon/crear/ - Crea un nuevo registro de Pokémon."""
    # TODO: Implementar lógica de parseo JSON, validación y guardado en BD.
    return JsonResponse({'status': 'pendiente', 'endpoint': 'api_pokemon_crear'})


@csrf_exempt
@require_http_methods(['PUT', 'PATCH', 'POST'])
def api_pokemon_modificar(request: HttpRequest, id: int) -> JsonResponse:
    """PUT/PATCH/POST /api/pokemon/modificar/<id>/ - Actualiza un Pokémon existente."""
    # TODO: Implementar lógica de validación y actualización en BD.
    return JsonResponse({'status': 'pendiente', 'endpoint': 'api_pokemon_modificar', 'id': id})


@csrf_exempt
@require_http_methods(['DELETE', 'POST'])
def api_pokemon_eliminar(request: HttpRequest, id: int) -> JsonResponse:
    """DELETE/POST /api/pokemon/eliminar/<id>/ - Elimina un Pokémon existente."""
    # TODO: Implementar lógica de eliminación en BD.
    return JsonResponse({'status': 'pendiente', 'endpoint': 'api_pokemon_eliminar', 'id': id})


@require_GET
def api_catalogos(request: HttpRequest) -> JsonResponse:
    """GET /api/catalogos/ - Retorna los catálogos de zonas y tipos."""
    # TODO: Implementar lógica para consultar tablas zonas y tipos.
    return JsonResponse({'status': 'pendiente', 'endpoint': 'api_catalogos', 'zonas': [], 'tipos': []})
